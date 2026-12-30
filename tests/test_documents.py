from test_auth import c, head, user
D = "/api/v1/documents"

def test_upload_extract_isolate():
    a, b = user("d1@example.com"), user("d2@example.com")
    def up(name, data): return c.post(f"{D}/upload", headers=head(a), files={"file": (name, data)})
    doc = up("n.json", b'{"city": "Ahmedabad"}').json()
    r = c.get(f"{D}/{doc['id']}/extracted-text", headers=head(a)).json()
    assert r["status"] == "indexed" and r["segments"][0]["text"] == "city: Ahmedabad"
    assert c.get(f"{D}/{doc['id']}/chunks", headers=head(a)).json()[0]["text"] == "city: Ahmedabad"
    assert c.get(f"{D}/{doc['id']}/chunks", headers=head(b)).status_code == 404
    assert c.get(f"{D}/stats", headers=head(a)).json()["vectors"] == 1
    assert c.get(f"{D}/stats", headers=head(b)).json()["vectors"] == 0
    assert up("copy.json", b'{"city": "Ahmedabad"}').status_code == 409
    assert up("x.exe", b"MZ").status_code == 400
    assert up("fake.pdf", b"hello").status_code == 400
    assert c.get(f"{D}/{doc['id']}", headers=head(b)).status_code == 404
    assert c.delete(f"{D}/{doc['id']}", headers=head(a)).status_code == 204
