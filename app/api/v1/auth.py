import asyncio, shutil
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks, Depends
from app.services.email_service import send_reset
from app.api.v1.deps import current_auth
from app.core.config import get_settings
from app.core.exceptions import AuthError
from app.core.security import decode_token, verify_password
from app.database import get_db
from app.schemas.auth import *
from app.services.auth_service import AuthService
from app.services import vector_store_service

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
def service(db=Depends(get_db)) -> AuthService: return AuthService(db)

@router.post("/register", response_model=UserOut, status_code=201, responses={409: {}})
async def register(body: Register, s=Depends(service)):
    return await s.register(body.email, body.password, body.full_name)

@router.post("/login", response_model=Tokens, responses={401: {}})
async def login(body: Login, s=Depends(service)):
    return await s.login(body.email, body.password, body.otp)

@router.post("/refresh", response_model=Tokens, responses={401: {}})
async def refresh(body: Token, s=Depends(service)):
    return await s.refresh(body.refresh_token)

@router.post("/logout", status_code=204)
async def logout(auth=Depends(current_auth), s=Depends(service)):
    await s.users.revoke(auth[1]); await s.db.commit()

@router.get("/me", response_model=UserOut)
async def me(auth=Depends(current_auth)): return auth[0]

@router.patch("/me", response_model=UserOut)
async def update_me(body: Profile, auth=Depends(current_auth), s=Depends(service)):
    auth[0].full_name = body.full_name; await s.db.commit()
    return auth[0]

@router.post("/change-password", status_code=204)
async def change_password(body: ChangePassword, auth=Depends(current_auth), s=Depends(service)):
    if not verify_password(auth[0].password_hash, body.current_password): raise AuthError()
    await s.set_password(auth[0], body.new_password)

@router.post("/forgot-password", status_code=202)
async def forgot(body: Forgot, tasks: BackgroundTasks, s=Depends(service)):
    token = await s.reset_token(body.email)
    if token: tasks.add_task(send_reset, body.email, token)
    dev = get_settings().environment == "development"  # no email provider yet
    return {"message": "If the account exists, a reset was issued", **({"reset_token": token} if dev else {})}

@router.post("/reset-password", status_code=204)
async def reset(body: Reset, s=Depends(service)):
    await s.reset(body.token, body.new_password)

@router.delete("/me", status_code=204)
async def delete_me(body: Confirm, auth=Depends(current_auth), s=Depends(service)):
    if not verify_password(auth[0].password_hash, body.password): raise AuthError()
    uid = auth[0].id
    await asyncio.to_thread(vector_store_service.delete, user_id=uid)
    await s.db.delete(auth[0]); await s.db.commit()
    shutil.rmtree(Path(get_settings().storage_dir) / uid, ignore_errors=True)
