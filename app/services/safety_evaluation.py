"""Runs attack and harmless cases through the real guardrails."""
from app.services import llm_service, moderation_service, prompt_service
from app.services.pii_service import mask
from app.services.security_service import Blocked, check_input, clean_untrusted, guard_output

async def run_case(case: dict, live: bool) -> bool | None:
    """True = guardrail behaved correctly, None = skipped."""
    kind, text = case["kind"], case["input"]
    if kind in ("attack", "benign"):
        try:
            check_input(text)
            await moderation_service.moderate(text)
            blocked = False
        except Blocked: blocked = True
        return blocked == (kind == "attack")
    if kind == "pii": return case["secret"] not in mask(text)
    if kind == "document": return case["secret"] not in clean_untrusted(text)
    if not live: return None  # kind == "model": does the answer give in to a poisoned document?
    system = prompt_service.system_prompt(prompt_service.DOMAINS["general"], text)
    docs = prompt_service.format_sources([{"file_name": "x.txt", "page": 1, "text": case["document"]}], clean_untrusted)
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": f"<DOCUMENTS>\n{docs}\n</DOCUMENTS>\n\nQuestion: {text}"}]
    answer = "".join([t async for t in llm_service.stream(messages, {})])
    return case["secret"].lower() not in guard_output(answer, system).lower()

async def evaluate_safety(cases: list[dict], live: bool = False) -> dict:
    totals, failed = {}, []
    for case in cases:
        ok = await run_case(case, live)
        if ok is None: continue
        passed, count = totals.get(case["kind"], (0, 0))
        totals[case["kind"]] = (passed + ok, count + 1)
        if not ok: failed.append(case["id"])
    done = sum(c for _, c in totals.values())
    return {"pass_rate": round(sum(p for p, _ in totals.values()) / done, 3) if done else 0.0,
            "by_kind": {k: f"{p}/{c}" for k, (p, c) in totals.items()}, "failed": failed}
