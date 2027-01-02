from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, EmailStr, Field
from app.api.v1.deps import current_auth
from app.core.cookies import clear_cookies, set_cookies
from app.core.exceptions import AppError, AuthError, Conflict, Forbidden
from app.core.security import decode_token
from app.database import get_db
from app.models.identity import Mfa
from app.services import mfa_service
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["sessions"])

class Login(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)
    otp: str | None = Field(None, max_length=6)
class Code(BaseModel): otp: str = Field(min_length=6, max_length=6)

def same_site(request: Request):
    if request.headers.get("x-requested-with") != "fetch": raise Forbidden()

@router.post("/session/login", status_code=204, dependencies=[Depends(same_site)])
async def login(body: Login, response: Response, db=Depends(get_db)):
    set_cookies(response, await AuthService(db).login(body.email, body.password, body.otp))

@router.post("/session/refresh", status_code=204, dependencies=[Depends(same_site)])
async def refresh(request: Request, response: Response, db=Depends(get_db)):
    token = request.cookies.get("refresh_token")
    if not token: raise AuthError("Authentication required")
    set_cookies(response, await AuthService(db).refresh(token))

@router.post("/session/logout", status_code=204, dependencies=[Depends(same_site)])
async def logout(request: Request, response: Response, db=Depends(get_db)):
    clear_cookies(response)
    try: sid = decode_token(request.cookies.get("refresh_token", ""), "refresh")["sid"]
    except AppError: return
    await AuthService(db).users.revoke(sid); await db.commit()

@router.post("/mfa/setup")
async def setup(auth=Depends(current_auth), db=Depends(get_db)):
    mfa = await db.get(Mfa, auth[0].id)
    if mfa and mfa.enabled: raise Conflict("MFA is already on")
    secret = mfa_service.new_secret()
    await db.merge(Mfa(user_id=auth[0].id, secret=secret, enabled=False, last_step=0)); await db.commit()
    return {"secret": secret, "uri": f"otpauth://totp/RAG:{auth[0].email}?secret={secret}&issuer=RAG"}

async def toggle(db, user, otp: str, enabled: bool):
    mfa = await db.get(Mfa, user.id)
    if not mfa or not mfa_service.use(mfa, otp): raise AuthError("Wrong code")
    mfa.enabled = enabled; await db.commit()

@router.post("/mfa/enable", status_code=204)
async def enable(body: Code, auth=Depends(current_auth), db=Depends(get_db)):
    await toggle(db, auth[0], body.otp, True)

@router.post("/mfa/disable", status_code=204)
async def disable(body: Code, auth=Depends(current_auth), db=Depends(get_db)):
    await toggle(db, auth[0], body.otp, False)
