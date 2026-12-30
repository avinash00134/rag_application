from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import Session, User

class UserRepository:
    def __init__(self, db: AsyncSession): self.db = db
    async def by_email(self, email: str) -> User | None:
        return await self.db.scalar(select(User).where(User.email == email.lower()))
    async def get(self, user_id: str) -> User | None:
        return await self.db.get(User, user_id)
    async def revoke(self, session_id: str) -> bool:
        r = await self.db.execute(update(Session).where(Session.id == session_id, Session.revoked.is_(False)).values(revoked=True))
        return r.rowcount == 1
    async def revoke_all(self, user_id: str) -> None:
        await self.db.execute(update(Session).where(Session.user_id == user_id).values(revoked=True))
