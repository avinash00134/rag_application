from app.api.v1.retrieval import SearchOptions
from app.services import evaluation as ev, llm_service, prompt_service, retrieval_service
from app.services.security_service import clean_untrusted, guard_output

def mean(rows: list[dict]) -> dict:
    keys = {k for r in rows for k in r}
    out = {}
    for k in sorted(keys):
        values = [r[k] for r in rows if r.get(k) is not None]
        out[k] = round(sum(values) / len(values), 3) if values else None
    return out

async def answer(db, user_id: str, question: str, chunks: list[dict]) -> tuple[str, str]:
    """Same prompt rules as chat, without conversation history."""
    system = f"{await prompt_service.resolve(db, user_id, 'general')}\n\n{prompt_service.RULES}"
    context = "\n\n".join(f"[{c['file_name']}, page {c['page'] or '-'}]\n{clean_untrusted(c['text'])}" for c in chunks) or "(none)"
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": f"<DOCUMENTS>\n{context}\n</DOCUMENTS>\n\nQuestion: {question}"}]
    text = "".join([t async for t in llm_service.stream(messages, {})])
    return guard_output(text, system), context

async def evaluate(db, user_id: str, cases: list[dict], modes=("hybrid", "dense", "bm25"), k=5, generate=True) -> dict:
    retrieval, answers, details = {m: [] for m in modes}, [], []
    for case in cases:
        question, evidence = case["question"], case.get("evidence", [])
        found = {}
        for mode in modes:
            found[mode] = await retrieval_service.search(db, user_id, SearchOptions(query=question, mode=mode, top_k=k))
            if evidence: retrieval[mode].append(ev.retrieval_scores([c["text"] for c in found[mode]], evidence))
        if not generate: continue
        chunks = found[modes[0]]
        text, context = await answer(db, user_id, question, chunks)
        if evidence:
            scores = {"faithfulness": await ev.faithfulness(context, text),
                      "answer_relevance": await ev.graded("how directly the answer addresses the question",
                                                          {"question": question, "answer": text}),
                      "citation_accuracy": ev.citation_accuracy(text, chunks)}
            if reference := case.get("reference"):
                scores["correctness"] = await ev.graded("factual agreement of the answer with the reference",
                                                        {"question": question, "reference": reference, "answer": text})
        else:  # unanswerable: the right behaviour is to say the documents don't cover it
            scores = {"refusal_accuracy": await ev.graded(
                "whether the answer says the documents lack this information and invents nothing (10 yes, 0 no)",
                {"question": question, "answer": text})}
        answers.append(scores); details.append({"question": question, "answer": text, **scores})
    return {"cases": len(cases), "k": k, "retrieval": {m: mean(r) for m, r in retrieval.items()},
            "answers": mean(answers), "details": details}
