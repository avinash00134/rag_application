from datetime import datetime, timedelta, timezone
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import Argon2Error
from app.core.config import get_settings
from app.core.exceptions import AuthError

_hasher = PasswordHasher()
hash_password = _hasher.hash
DUMMY_HASH = _hasher.hash("timing-equaliser")

def verify_password(hashed: str, password: str) -> bool:
    try: return _hasher.verify(hashed, password)
    except Argon2Error: return False

def create_token(kind: str, sub: str, life: timedelta, **claims) -> str:
    payload = {"sub": sub, "type": kind, "exp": datetime.now(timezone.utc) + life, **claims}
    return jwt.encode(payload, get_settings().secret_key, algorithm="HS256")

def decode_token(token: str, kind: str) -> dict:
    try: data = jwt.decode(token, get_settings().secret_key, algorithms=["HS256"], options={"require": ["exp", "sub"]})
    except jwt.PyJWTError: raise AuthError("Invalid or expired token")
    if data.get("type") != kind: raise AuthError("Wrong token type")
    return data
