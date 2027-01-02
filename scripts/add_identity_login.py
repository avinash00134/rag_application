import re, shutil, sys
from pathlib import Path

edits: dict[str, str] = {}

def change(name: str, marker: str, old: str, new: str):
    text = edits.get(name) or Path(name).read_text(encoding="utf-8")
    if marker in text: return
    if old not in text: sys.exit(f"Nothing changed. {name} differs from what is expected near: {old.strip()[:70]}")
    edits[name] = text.replace(old, new, 1)

f = "app/services/auth_service.py"
change(f, "otp: str | None = None", "async def login(self, email: str, password: str)", "async def login(self, email: str, password: str, otp: str | None = None)")
change(f, "mfa_service.check", "        user.failed_logins = 0\n", "        await mfa_service.check(self.db, user, otp)\n        user.failed_logins = 0\n")
change(f, "import mfa_service", "from app.repositories.users import UserRepository\n", "from app.repositories.users import UserRepository\nfrom app.services import mfa_service\n")
change("app/schemas/auth.py", "otp:", "class Login(BaseModel):\n", "class Login(BaseModel):\n    otp: str | None = Field(None, max_length=6)\n")
change("app/api/v1/auth.py", "body.otp", "s.login(body.email, body.password)", "s.login(body.email, body.password, body.otp)")
change("app/core/config.py", "oidc_issuer", "    log_dir:", '''    oidc_issuer: str = ""          # empty = single sign-on off
    oidc_client_id: str = ""
    oidc_client_secret: str | None = None
    oidc_redirect_uri: str = "http://localhost:3000/api/v1/auth/sso/callback"
    oidc_success_url: str = "/dashboard"
    oidc_allowed_domains: str = ""  # e.g. company.com
    oidc_trust_email: bool = False  # only for a single-organisation provider that sends no email_verified
    log_dir:''')

name = "app/main.py"
text = Path(name).read_text(encoding="utf-8")
if "CookieAuth" not in text:
    edits[name] = text + "\nfrom app.api.v1 import session, sso\nfrom app.core.cookies import CookieAuth\napp.include_router(session.router)\napp.include_router(sso.router)\napp.add_middleware(CookieAuth)\n"

change("frontend/app/login/page.tsx", "session/login", 'tokens.set(await api("/auth/login", send("POST", { email: f.email, password: f.password })));',
       'await api("/auth/session/login", send("POST", { email: f.email, password: f.password, otp: f.otp || null }));')
f = "frontend/app/login/page.tsx"
change(f, 'import { api, send } from', 'import { api, send, tokens } from', 'import { api, send } from')
change(f, 'name="otp"', '    <button>{labels[mode]}</button>\n', '''    {mode === "login" && <input name="otp" inputMode="numeric" maxLength={6} placeholder="Authenticator code, if turned on" />}
    <button>{labels[mode]}</button>
    {mode === "login" && <a className="text-center underline" href="/api/v1/auth/sso/login">Sign in with your company account</a>}
''')
change("frontend/app/documents/page.tsx", '"X-Requested-With"', 'x.setRequestHeader("Authorization", `Bearer ${tokens.get("access_token")}`);', 'x.setRequestHeader("X-Requested-With", "fetch");')
change("frontend/app/documents/page.tsx", "send, useData }", "send, tokens, useData }", "send, useData }")
f = "frontend/app/settings/page.tsx"
change(f, 'import Mfa', 'import { useState } from "react";\n', 'import { useState } from "react";\nimport Mfa from "./mfa";\n')
change(f, "<Mfa />", '<p role="status">{note}</p>', '<p role="status">{note}</p>\n    <Mfa />')
change("requirements.txt", "PyJWT[crypto]", "PyJWT>=", "PyJWT[crypto]>=")

for name, text in edits.items():
    shutil.copy(name, name + ".bak")
    Path(name).write_text(text, encoding="utf-8")
print("Updated:", ", ".join(edits) or "nothing (already applied)")
