from test_auth import c, head, user

S = "/api/v1/retrieval/search"

def test_search_is_isolated():
    a, b = user("s1@example.com"), user("s2@example.com")
    doc = c.post("/api/v1/documents/upload", headers=head(a),
                 files={"file": ("p.txt", b"The refund window is thirty days.")}).json()
    body = {"query": "refund window", "mmr": True, "expand": True, "compress": True}
    for mode in ("hybrid", "dense", "bm25"):
        r = c.post(S, headers=head(a), json={**body, "mode": mode, "threshold": -1}).json()["results"]
        assert r[0]["document_id"] == doc["id"]
        assert c.post(S, headers=head(b), json={**body, "mode": mode}).json()["results"] == []
    assert c.post(S, headers=head(b), json={**body, "document_ids": [doc["id"]]}).status_code == 404
