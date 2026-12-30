def precision_at_k(found: list[str], relevant: set[str], k: int) -> float:
    return len(set(found[:k]) & relevant) / k

def recall_at_k(found: list[str], relevant: set[str], k: int) -> float:
    return len(set(found[:k]) & relevant) / len(relevant) if relevant else 0.0

def mrr(found: list[str], relevant: set[str]) -> float:
    return next((1 / rank for rank, i in enumerate(found, 1) if i in relevant), 0.0)
