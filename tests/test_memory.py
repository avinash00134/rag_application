import asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker
from test_auth import c, head, user
from app.database import get_engine
from app.models.conversation import Conversation, Thread
from app.services.memory_service import build_context

C = "/api/v1/conversations"

def test_threads_are_isolated_and_history_is_bounded():
    a, b = user("m1@example.com"), user("m2@example.com")
    conv = c.post(C, headers=head(a), json={"domain": "legal"}).json()
    cid, t1 = conv["id"], conv["thread_id"]
    t2 = c.post(f"{C}/{cid}/threads", headers=head(a)).json()["thread_id"]
    for i in range(14):
        c.post(f"{C}/{cid}/messages", headers=head(a), json={"thread_id": t1, "content": f"question {i}"})
    assert c.get(f"{C}/{cid}/messages?thread_id={t2}", headers=head(a)).json() == []
    assert c.get(f"{C}/{cid}/messages?thread_id={t1}", headers=head(b)).status_code == 404

    async def context():
        async with async_sessionmaker(get_engine(), expire_on_commit=False)() as db:
            conversation, thread = await db.get(Conversation, cid), await db.get(Thread, t1)
            return await build_context(db, conversation.user_id, conversation, thread, "q?", []), thread.summary
    messages, summary = asyncio.run(context())
    assert len(messages) == 12 and "legal" in messages[0]["content"] and "question 0" in summary

def test_global_prompts_need_admin():
    a = user("m3@example.com")
    body = {"domain": "legal", "template": "Answer as a paralegal."}
    assert c.post("/api/v1/prompts", headers=head(a), json={**body, "is_global": True}).status_code == 403
    assert c.post("/api/v1/prompts", headers=head(a), json=body).status_code == 201
