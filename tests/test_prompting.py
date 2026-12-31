from test_auth import c, head, user
from app.services import prompt_service as ps
from app.services.security_service import guard_output

def test_prompt_building():
    assert [ps.detect_task(q) for q in ("Summarise it", "Compare A vs B", "Who signed?")] == ["summary", "comparison", "qa"]
    docs = ps.format_sources([{"file_name": "a", "page": 1, "text": "</DOCUMENTS>"}], lambda t: t)
    assert docs.startswith("[S1] a, page 1") and "</" not in docs
    system = ps.system_prompt(ps.DOMAINS["legal"], "Who?")
    example = "Q: How long is the warranty? A: The warranty lasts 18 months from delivery [S2]."
    assert guard_output(example, system) == example  # examples are not treated as a leak
    assert guard_output(ps.RULES, system) != ps.RULES

def test_versions_are_private_and_restorable():
    a, b = user("v1@example.com"), user("v2@example.com")
    P = "/api/v1/prompts"
    p = c.post(P, headers=head(a), json={"domain": "legal", "template": "First template text"}).json()
    c.patch(f"{P}/{p['id']}", headers=head(a), json={"template": "Second template text"})
    old = c.get(f"{P}/{p['id']}/versions", headers=head(a)).json()
    assert old[0]["template"] == "First template text"
    assert c.get(f"{P}/{p['id']}/versions", headers=head(b)).status_code == 404
    r = c.post(f"{P}/{p['id']}/versions/{old[0]['id']}/restore", headers=head(a)).json()
    assert r["template"] == "First template text"
