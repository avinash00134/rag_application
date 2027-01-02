import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from app.api.v1.conversations import Missing
from app.api.v1.deps import current_auth
from app.core.exceptions import AppError
from app.database import get_db
from app.models.conversation import Conversation, Thread
from app.services import streaming_service
from app.services.moderation_service import moderate

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])

class ChatBody(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    document_ids: list[str] = Field(default=[], max_length=50)
    request_id: str | None = Field(None, max_length=64)
class NewChat(ChatBody): thread_id: str
class Upstream(AppError): status, message = 502, "The answer could not be generated"

async def owned_thread(db, user_id: str, thread_id: str):
    thread = await db.get(Thread, thread_id)
    conversation = thread and await db.get(Conversation, thread.conversation_id)
    if not conversation or conversation.user_id != user_id: raise Missing()
    return conversation, thread

async def open_stream(db, user, thread_id, body):
    await moderate(body.message)
    return streaming_service.start(user.id, *await owned_thread(db, user.id, thread_id), body)

@router.post("")
async def chat(body: NewChat, auth=Depends(current_auth), db=Depends(get_db)):
    answer, sources, done, failed = "", [], {}, False
    async for raw in await open_stream(db, auth[0], body.thread_id, body):
        event, data = raw.strip().split("\n", 1)
        data = json.loads(data[6:])
        if event == "event: token": answer += data["content"]
        elif event == "event: citation": sources.append(data)
        elif event == "event: error": failed = True
        elif event == "event: done": done = data
    if failed: raise Upstream()
    return {"answer": answer, "sources": sources, **done}

@router.post("/stream")
async def stream(body: NewChat, auth=Depends(current_auth), db=Depends(get_db)):
    return StreamingResponse(await open_stream(db, auth[0], body.thread_id, body), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

@router.post("/{thread_id}/continue")
async def resume(thread_id: str, body: ChatBody, auth=Depends(current_auth), db=Depends(get_db)):
    return StreamingResponse(await open_stream(db, auth[0], thread_id, body), media_type="text/event-stream")

@router.post("/{thread_id}/cancel")
async def cancel(thread_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    await owned_thread(db, auth[0].id, thread_id)
    stop = streaming_service.active.get(thread_id)
    if stop: stop.set()
    return {"cancelled": bool(stop)}
