def precision_at_k(found: list[str], relevant: set[str], k: int) -> float:
    return len(set(found[:k]) & relevant) / k

def recall_at_k(found: list[str], relevant: set[str], k: int) -> float:
    return len(set(found[:k]) & relevant) / len(relevant) if relevant else 0.0

def mrr(found: list[str], relevant: set[str]) -> float:
    return next((1 / rank for rank, i in enumerate(found, 1) if i in relevant), 0.0)

def context_precision(found: list[str], relevant: set[str]) -> float:
    """Mean precision at each rank that holds a relevant item."""
    hits = [precision_at_k(found, relevant, k) for k, i in enumerate(found, 1) if i in relevant]
    return sum(hits) / len(hits) if hits else 0.0

def context_recall(found: list[str], relevant: set[str]) -> float:
    return recall_at_k(found, relevant, len(found))

async def judge(criterion: str, evidence: str, answer: str) -> float | None:
    """LLM-scored 0..1; None if no usable score."""
    from app.services import llm_service
    reply = await llm_service.complete(f"Score {criterion} from 0 to 10. Reply with the number only.",
                                       f"EVIDENCE:\n{evidence}\n\nANSWER:\n{answer}")
    try: return min(max(float(reply), 0), 10) / 10
    except (TypeError, ValueError): return None

async def faithfulness(context: str, answer: str):
    return await judge("how fully the evidence supports every claim in the answer", context, answer)

async def answer_relevance(question: str, answer: str):
    return await judge("how directly the answer addresses the question in the evidence", question, answer)
