from langsmith import traceable
import asyncio, json, logging, re, time
from app.services.retrieval_service import rewrite
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker
from app.api.v1.retrieval import SearchOptions
from app.core.config import get_settings
from app.core.exceptions import Conflict
from app.services import moderation_service
from app.services.security_service import Blocked
from app.database import get_engine
from app.models.conversation import Message
from app.services import answer_service, llm_service, memory_service, rag_graph
from app.services.pii_service import mask
from app.services.audit_service import record as audit
from app.services.security_service import check_input, clean_untrusted, guard_output

log = logging.getLogger("rag.llm")
active: dict[str, asyncio.Event] = {}  # thread_id -> cancel flag (single process)
_tasks: set = set()

def elapsed(start: float) -> int: return round((time.perf_counter() - start) * 1000)

def sse(event: str, data: dict) -> str: return f"event: {event}\ndata: {json.dumps(data)}\n\n"

async def _existing(db, thread_id, request_id):
    q = select(Message).where(Message.thread_id == thread_id, Message.request_id == request_id)
    return {m.role: m for m in (await db.scalars(q)).all()} if request_id else {}

@traceable(name="chat", process_inputs=lambda i: {"question": i["question"], "thread_id": i["thread"].id, "user_id": i["user_id"]})
async def _produce(user_id, conversation, thread, body, question, out: asyncio.Queue, stop: asyncio.Event):
    text, pending, sources, usage, status = "", "", [], {}, "completed"
    warnings: list[str] = []
    started, timing = time.perf_counter(), {}
    try:
        async with async_sessionmaker(get_engine(), expire_on_commit=False)() as db:
            thread = await db.merge(thread)
            prior = await _existing(db, thread.id, body.request_id)
            if reply := prior.get("assistant"):  # retried request: replay, don't duplicate
                out.put_nowait(sse("token", {"content": reply.content}))
                return out.put_nowait(sse("done", {"status": "completed", "message_id": reply.id}))
            out.put_nowait(sse("status", {"stage": "retrieval"}))
            q = (select(Message.content).where(Message.thread_id == thread.id, Message.role == "user")
                 .order_by(Message.id.desc()).limit(3))
            if user_msg := prior.get("user"): q = q.where(Message.id != user_msg.id)
            history = list(reversed((await db.scalars(q)).all()))
            standalone = history and rewrite(question, history) != question and await llm_service.complete(
                "Rewrite the last question so it stands alone. Return only the question.",
                clean_untrusted("\n".join([*history, question])))
            options = SearchOptions(query=(standalone or question)[:2000], document_ids=body.document_ids,
                                    history=[] if standalone else history)
            chunks = await rag_graph.gather(db, user_id, options, question)
            messages = await memory_service.build_context(db, user_id, conversation, thread, question, chunks) \
                if not prior.get("user") else None
            if messages is None:  # retry after a failure: question already stored, keep it out of history
                messages = await memory_service.build_context(db, user_id, conversation, thread, question, chunks,
                                                              exclude=prior["user"].id)
            else:
                db.add(Message(thread_id=thread.id, role="user", content=question, tokens=len(question) // 4 + 1,
                               request_id=body.request_id))
                await db.commit()
            if chunks:
                await audit(db, user_id, "documents_read", ",".join(sorted({c["document_id"] for c in chunks})))
            for n, c in enumerate(chunks, 1):
                source = {"ref": f"S{n}", **{k: c[k] for k in ("document_id", "file_name", "page", "chunk_id")}}
                sources.append(source); out.put_nowait(sse("citation", source))
            timing["retrieval_ms"] = elapsed(started)
            out.put_nowait(sse("status", {"stage": "generating"}))

            def release(piece):
                nonlocal text
                safe = guard_output(piece, messages[0]["content"])
                text += safe; out.put_nowait(sse("token", {"content": safe}))
            reason = None if chunks else await rag_graph.explain_empty(db, user_id)
            gen = answer_service.generate(messages, chunks, user_id, usage, reason)
            try:
                async for token in gen:
                    if stop.is_set(): status = "cancelled"; break
                    timing.setdefault("first_token_ms", elapsed(started))
                    pending += token
                    # release whole sentences only, so PII split across tokens is still masked
                    if not get_settings().moderation_enabled and (cut := [m.end() for m in re.finditer(r"[.!?]\s|\n", pending)]):
                        release(pending[:cut[-1]]); pending = pending[cut[-1]:]
            finally: await gen.aclose()
            if pending and get_settings().moderation_enabled:  # whole answer is checked before it is shown
                try: await moderation_service.moderate(pending, user_input=False)
                except Blocked: pending = "I can't share that answer."
            if pending: release(pending)
            if not text and status == "completed": raise ValueError("Empty model response")
            if status == "completed":
                warnings = await answer_service.finish(messages, chunks, user_id, usage, text)
    except Exception as e:
        status = "failed"
        log.error("generation_failed", exc_info=True, extra={"ctx": {"thread_id": thread.id, "error": type(e).__name__}})
        out.put_nowait(sse("error", {"message": "The answer could not be generated. Please retry."}))
    finally:
        message_id = None
        if text and status != "failed":
            async with async_sessionmaker(get_engine(), expire_on_commit=False)() as db:
                m = await memory_service.add_message(db, thread.id, "assistant", text, sources,
                    request_id=body.request_id, prompt_tokens=usage.get("prompt"), completion_tokens=usage.get("completion"))
                message_id = m.id
        active.pop(thread.id, None)
        out.put_nowait(sse("done", {"status": status, "message_id": message_id, "warnings": warnings}))
        log.info("chat_timing", extra={"ctx": {**timing, "total_ms": elapsed(started)}})
        try:
            if status == "completed" and sources and (ideas := await answer_service.follow_ups(question, text)):
                out.put_nowait(sse("suggestions", {"questions": ideas}))
        finally: out.put_nowait(None)

def start(user_id, conversation, thread, body):
    """Validates up front, then generates in a task so a disconnect still saves the partial answer."""
    question = mask(check_input(body.message))
    if thread.id in active: raise Conflict("A response is already being generated for this thread")
    stop, out = asyncio.Event(), asyncio.Queue()
    active[thread.id] = stop
    task = asyncio.create_task(_produce(user_id, conversation, thread, body, question, out, stop))
    _tasks.add(task); task.add_done_callback(_tasks.discard)

    async def events():
        try:
            while (item := await out.get()) is not None: yield item
        finally: stop.set()  # client gone or stream finished
    return events()
