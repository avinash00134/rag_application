from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.core.exceptions import AuthError, Forbidden
from app.core.security import decode_token
from app.database import get_db
from app.models.user import Session, User

bearer = HTTPBearer(auto_error=False)

async def current_auth(cred: HTTPAuthorizationCredentials | None = Depends(bearer), db=Depends(get_db)):
    if not cred: raise AuthError("Authentication required")
    data = decode_token(cred.credentials, "access")
    session = await db.get(Session, data.get("sid"))
    user = await db.get(User, data["sub"])
    if not user or not session or session.revoked: raise AuthError("Session revoked")
    return user, session.id

def require_role(role: str):
    async def check(auth=Depends(current_auth)):
        if auth[0].role != role: raise Forbidden()
        return auth[0]
    return check
