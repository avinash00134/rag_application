"""Single sign-on with OpenID Connect (authorization code flow with PKCE)."""
import asyncio, base64, hashlib, secrets
from datetime import timedelta
from functools import lru_cache
from urllib.parse import urlencode
import httpx, jwt
from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from app.core.config import get_settings
from app.core.cookies import set_cookies
from app.core.exceptions import AppError, AuthError
from app.core.security import create_token, decode_token, hash_password
from app.database import get_db
from app.models.identity import Identity
from app.models.user import User
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/v1/auth/sso", tags=["sso"])

class Off(AppError): status, message = 404, "Single sign-on is not set up"

async def provider() -> dict:
    s = get_settings()
    if not (s.oidc_issuer and s.oidc_client_id): raise Off()
    async with httpx.AsyncClient(timeout=10) as h:
        r = await h.get(f"{s.oidc_issuer.rstrip('/')}/.well-known/openid-configuration")
        return r.raise_for_status().json()

@lru_cache
def keys(url: str): return jwt.PyJWKClient(url)

async def exchange(code: str, verifier: str) -> dict:
    """Swaps the code for an ID token and verifies its signature, issuer and audience."""
    s, p = get_settings(), await provider()
    async with httpx.AsyncClient(timeout=10) as h:
        r = await h.post(p["token_endpoint"], data={"grant_type": "authorization_code", "code": code,
            "redirect_uri": s.oidc_redirect_uri, "client_id": s.oidc_client_id,
            "client_secret": s.oidc_client_secret or "", "code_verifier": verifier})
    if r.status_code != 200: raise AuthError("Sign-in failed")
    token = r.json()["id_token"]
    key = await asyncio.to_thread(keys(p["jwks_uri"]).get_signing_key_from_jwt, token)
    return jwt.decode(token, key.key, algorithms=["RS256"], audience=s.oidc_client_id, issuer=p["issuer"])

@router.get("/login")
async def start():
    s, p = get_settings(), await provider()
    state, nonce, verifier = (secrets.token_urlsafe(32) for _ in range(3))
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    query = urlencode({"response_type": "code", "client_id": s.oidc_client_id, "redirect_uri": s.oidc_redirect_uri,
                       "scope": "openid email profile", "state": state, "nonce": nonce,
                       "code_challenge": challenge, "code_challenge_method": "S256"})
    response = RedirectResponse(f"{p['authorization_endpoint']}?{query}")
    flow = create_token("sso", "flow", timedelta(minutes=10), state=state, nonce=nonce, verifier=verifier)
    response.set_cookie("sso_flow", flow, max_age=600, path="/api/v1/auth/sso", httponly=True, samesite="lax",
                        secure=s.environment != "development")
    return response

async def user_for(db, claims: dict) -> str:
    s, service = get_settings(), None
    known = await db.get(Identity, (claims["iss"], claims["sub"]))
    if known: return known.user_id
    email = (claims.get("email") or "").lower()
    # an unverified email must never take over an existing account
    if not email or not (claims.get("email_verified") is True or s.oidc_trust_email): raise AuthError("Your provider did not verify your email")
    allowed = [d.strip().lower() for d in s.oidc_allowed_domains.split(",") if d.strip()]
    if allowed and email.rsplit("@", 1)[-1] not in allowed: raise AuthError("This email domain is not allowed")
    service = AuthService(db)
    user = await service.users.by_email(email)
    if not user:
        user = User(email=email, full_name=(claims.get("name") or email)[:100], password_hash=hash_password(secrets.token_urlsafe(32)))
        db.add(user); await db.flush()
    db.add(Identity(issuer=claims["iss"], subject=claims["sub"], user_id=user.id)); await db.commit()
    return user.id

@router.get("/callback")
async def callback(request: Request, code: str, state: str, db=Depends(get_db)):
    flow = decode_token(request.cookies.get("sso_flow", ""), "sso")
    if not secrets.compare_digest(flow["state"].encode(), state.encode()): raise AuthError("Sign-in expired, try again")
    claims = await exchange(code, flow["verifier"])
    if claims.get("nonce") != flow["nonce"]: raise AuthError("Sign-in failed")
    response = RedirectResponse(get_settings().oidc_success_url, status_code=303)
    set_cookies(response, await AuthService(db)._issue(await user_for(db, claims)))
    response.delete_cookie("sso_flow", path="/api/v1/auth/sso")
    return response

@router.get("/enabled")
async def enabled():
    s = get_settings()
    return {"enabled": bool(s.oidc_issuer and s.oidc_client_id)}
