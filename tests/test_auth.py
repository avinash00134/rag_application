import os, tempfile
d = tempfile.mkdtemp()
os.environ.update(SECRET_KEY="t" * 40, DATABASE_URL=os.getenv("TEST_DATABASE_URL", f"sqlite+aiosqlite:///{d}/t.db"), LOG_DIR=d, ENVIRONMENT="development")
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
command.upgrade(Config("alembic.ini"), "head")
from app.main import app

c = TestClient(app); A = "/api/v1/auth"; PW = "correct-horse-battery"
def user(email):
    assert c.post(f"{A}/register", json={"email": email, "password": PW, "full_name": "T"}).status_code == 201
    return c.post(f"{A}/login", json={"email": email, "password": PW}).json()
def head(t): return {"Authorization": f"Bearer {t['access_token']}"}

def test_isolation_and_logout():
    a, b = user("a@example.com"), user("b@example.com")
    assert c.get(f"{A}/me", headers=head(a)).json()["email"] == "a@example.com"
    assert c.post(f"{A}/logout", headers=head(a)).status_code == 204
    assert c.get(f"{A}/me", headers=head(a)).status_code == 401
    assert c.get(f"{A}/me", headers=head(b)).status_code == 200

def test_refresh_reuse_revokes_all():
    t = user("r@example.com"); body = {"refresh_token": t["refresh_token"]}
    new = c.post(f"{A}/refresh", json=body).json()
    assert c.post(f"{A}/refresh", json=body).status_code == 401
    assert c.get(f"{A}/me", headers=head(new)).status_code == 401

def test_reset_is_single_use_and_delete():
    user("p@example.com")
    token = c.post(f"{A}/forgot-password", json={"email": "p@example.com"}).json()["reset_token"]
    body = {"token": token, "new_password": PW + "2"}
    assert c.post(f"{A}/reset-password", json=body).status_code == 204
    assert c.post(f"{A}/reset-password", json=body).status_code == 401
    t = c.post(f"{A}/login", json={"email": "p@example.com", "password": PW + "2"}).json()
    assert c.request("DELETE", f"{A}/me", headers=head(t), json={"password": PW + "2"}).status_code == 204
