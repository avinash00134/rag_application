from test_auth import A, PW, c, user

def test_lockout():
    user("lock@example.com")
    bad = {"email": "lock@example.com", "password": "wrong-password"}
    for _ in range(5): assert c.post(f"{A}/login", json=bad).status_code == 401
    assert c.post(f"{A}/login", json={**bad, "password": PW}).status_code == 401
