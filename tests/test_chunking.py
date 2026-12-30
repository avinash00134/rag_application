import pytest
from app.services.chunking_service import STRATEGIES, split

@pytest.mark.parametrize("strategy", STRATEGIES)
def test_strategy(strategy):
    text = "name|city\n" + "\n".join(f"user{i}|Ahmedabad." for i in range(100))
    chunks = split([{"page": 1, "section": None, "text": text}], strategy, 400, 50)
    assert chunks and all(c["text"] and c["tokens"] for c in chunks)
    if strategy == "table": assert all(c["text"].startswith("name|city") for c in chunks)
    if strategy == "parent_child": assert all(c["text"] in c["parent_text"] for c in chunks)
