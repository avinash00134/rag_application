import base64, hashlib, hmac, secrets, struct, time
from app.core.config import get_settings
from app.core.exceptions import AppError, AuthError
from app.models.identity import Mfa

class MfaRequired(AppError): status, message = 401, "Enter the code from your authenticator app"

def new_secret() -> str: return base64.b32encode(secrets.token_bytes(20)).decode()

def code(secret: str, step: int) -> str:
    digest = hmac.new(base64.b32decode(secret), struct.pack(">Q", step), hashlib.sha1).digest()
    offset = digest[-1] & 15
    return f"{(struct.unpack('>I', digest[offset:offset + 4])[0] & 0x7fffffff) % 1_000_000:06d}"

def use(mfa: Mfa, otp: str) -> bool:
    now = int(time.time() // 30)
    for step in (now - 1, now, now + 1):
        if step > mfa.last_step and hmac.compare_digest(code(mfa.secret, step).encode(), otp.encode()):
            mfa.last_step = step
            return True
    return False

async def check(db, user, otp: str | None) -> None:
    """Called after the password is verified. Wrong codes count towards lockout."""
    mfa = await db.get(Mfa, user.id)
    if not mfa or not mfa.enabled: return
    if not otp: raise MfaRequired()
    if not use(mfa, otp):
        s = get_settings()
        user.failed_logins += 1
        if user.failed_logins >= s.max_failed_logins:
            user.failed_logins, user.locked_until = 0, time.time() + s.lockout_minutes * 60
        await db.commit()
        raise AuthError("Wrong code")
