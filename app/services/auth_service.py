import logging
from datetime import timedelta
from sqlalchemy.exc import IntegrityError
from app.core.config import get_settings
from app.core.exceptions import AuthError, Conflict
from app.core.security import DUMMY_HASH, create_token, decode_token, hash_password, verify_password
from app.models.user import Session, User, new_id
from app.repositories.users import UserRepository

log = logging.getLogger("rag.auth")

class AuthService:
    def __init__(self, db):
        self.db, self.users = db, UserRepository(db)

    async def register(self, email: str, password: str, full_name: str) -> User:
        user = User(email=email.lower(), full_name=full_name, password_hash=hash_password(password))
        self.db.add(user)
        try: await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            raise Conflict("Email already registered")
        log.info("registered", extra={"ctx": {"user_id": user.id}})
        return user

    async def _issue(self, user_id: str) -> dict:
        s = get_settings()
        session = Session(id=new_id(), user_id=user_id)
        self.db.add(session); await self.db.commit()
        return {"access_token": create_token("access", user_id, timedelta(minutes=s.access_minutes), sid=session.id),
                "refresh_token": create_token("refresh", user_id, timedelta(days=s.refresh_days), sid=session.id)}

    async def login(self, email: str, password: str) -> dict:
        user = await self.users.by_email(email)
        if not verify_password(user.password_hash if user else DUMMY_HASH, password) or not user:
            logging.getLogger("rag.security").warning("login_failed")
            raise AuthError()
        return await self._issue(user.id)

    async def refresh(self, token: str) -> dict:
        data = decode_token(token, "refresh")
        if not await self.users.revoke(data["sid"]):  # reuse of a rotated token
            await self.users.revoke_all(data["sub"]); await self.db.commit()
            logging.getLogger("rag.security").warning("refresh_reuse", extra={"ctx": {"user_id": data["sub"]}})
            raise AuthError("Session revoked")
        return await self._issue(data["sub"])

    async def set_password(self, user: User, new: str) -> None:
        user.password_hash = hash_password(new)
        await self.users.revoke_all(user.id); await self.db.commit()

    async def reset_token(self, email: str) -> str | None:
        user = await self.users.by_email(email)
        return create_token("reset", user.id, timedelta(minutes=15), ph=user.password_hash[-16:]) if user else None

    async def reset(self, token: str, new: str) -> None:
        data = decode_token(token, "reset")
        user = await self.users.get(data["sub"])
        if not user or user.password_hash[-16:] != data.get("ph"): raise AuthError("Reset token already used")
        await self.set_password(user, new)
