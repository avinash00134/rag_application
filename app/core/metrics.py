from collections import Counter

requests, seconds = Counter(), Counter()

def record(status: int, elapsed: float):
    requests[status] += 1; seconds["total"] += elapsed

def render() -> str:
    lines = ["# TYPE rag_requests_total counter",
             *(f'rag_requests_total{{status="{s}"}} {n}' for s, n in sorted(requests.items())),
             "# TYPE rag_request_seconds_total counter", f"rag_request_seconds_total {seconds['total']:.3f}"]
    return "\n".join(lines) + "\n"
