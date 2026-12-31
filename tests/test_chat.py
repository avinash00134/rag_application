from test_auth import c, head, user

def test_stream_persists_once_and_is_private():
    a, b = user("c1@example.com"), user("c2@example.com")
    conv = c.post("/api/v1/conversations", headers=head(a), json={}).json()
    c.post("/api/v1/documents/upload", headers=head(a), files={"file": ("h.txt", b"Hello, the refund window is thirty days.")})
    body = {"thread_id": conv["thread_id"], "message": "Hello refund window", "request_id": "r1"}
    with c:  # one event loop across requests
        text = c.post("/api/v1/chat/stream", headers=head(a), json=body).text
        assert "event: token" in text and "[EMAIL_REDACTED]" in text and '"completed"' in text
        again = c.post("/api/v1/chat", headers=head(a), json=body).json()
        assert again["status"] == "completed"
        assert c.post("/api/v1/chat", headers=head(b), json=body).status_code == 404
        assert c.post(f"/api/v1/chat/{conv['thread_id']}/cancel", headers=head(b)).status_code == 404
    history = c.get(f"/api/v1/conversations/{conv['id']}/messages?thread_id={conv['thread_id']}", headers=head(a)).json()
    assert [m["role"] for m in history] == ["user", "assistant"]
