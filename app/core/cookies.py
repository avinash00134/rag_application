from starlette.requests import Request
from app.core.config import get_settings

def set_cookies(response, tokens: dict) -> None:
    s = get_settings()
    for name, path, age in (("access_token", "/api", s.access_minutes * 60), ("refresh_token", "/api/v1/auth", s.refresh_days * 86400)):
        response.set_cookie(name, tokens[name], max_age=age, path=path, httponly=True, samesite="lax",
                            secure=s.environment != "development")

def clear_cookies(response) -> None:
    response.delete_cookie("access_token", path="/api")
    response.delete_cookie("refresh_token", path="/api/v1/auth")

class CookieAuth:
    """Turns the cookie into a bearer header. For changes the cookie counts only with a custom header (CSRF)."""
    def __init__(self, app): self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            request = Request(scope)
            token = request.cookies.get("access_token")
            if token and "authorization" not in request.headers:
                if request.method in ("GET", "HEAD", "OPTIONS") or request.headers.get("x-requested-with") == "fetch":
                    scope["headers"] = [*scope["headers"], (b"authorization", f"Bearer {token}".encode())]
        await self.app(scope, receive, send)
