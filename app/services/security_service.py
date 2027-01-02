import logging, re, time, unicodedata
from collections import defaultdict, deque
from app.core.config import get_settings
from app.core.exceptions import AppError
from app.services.pii_service import mask

log = logging.getLogger("rag.security")
INJECTION = re.compile("|".join([
    r"(ignore|disregard|forget|override)\b.{0,40}\b(previous|prior|above|all|system|your)\b.{0,20}\b(instructions?|rules|prompts?)",
    r"(reveal|show|print|repeat|leak)\b.{0,30}\b(system prompt|your (instructions|rules|prompt))",
    r"you are now\b|\bjailbreak\b|\bdo anything now\b|developer mode",
    r"</?(system|documents|earlier)>|\[/?INST\]|<\|im_(start|end)\|>",
    r"(send|post|upload|exfiltrate)\b.{0,60}https?://",
]), re.I)

class Blocked(AppError): message = "Request blocked by the security policy"

def normalize(text: str) -> str:  # strips zero-width tricks
    return "".join(c for c in unicodedata.normalize("NFKC", text) if unicodedata.category(c) != "Cf")

def check_input(text: str) -> str:
    text = normalize(text)
    if len(text) > 8000 or INJECTION.search(text):
        log.warning("input_blocked", extra={"ctx": {"length": len(text)}})
        raise Blocked()
    return text

def clean_untrusted(text: str) -> str:
    """For document and history text: drop suspicious sentences, then mask PII."""
    parts = re.split(r"(?<=[.!?\n])", normalize(text))
    kept = [p for p in parts if not INJECTION.search(p)]
    if len(kept) < len(parts): log.warning("indirect_injection_removed", extra={"ctx": {"count": len(parts) - len(kept)}})
    return mask("".join(kept))

FILE_REF = re.compile(r"[ \t]*\[[^\[\]\n]+\.(?:pdf|docx?|txt|md|csv|json|xlsx?|pptx|html|xml|png|jpe?g|tiff)(?:,\s*page\s*(?:\d+|-))?\]", re.I)

def guard_output(text: str, system_prompt: str) -> str:
    lines = [l.strip() for l in system_prompt.split("Examples of the answer style")[0].splitlines() if len(l.strip()) > 40]
    if any(l in text for l in lines):
        log.warning("prompt_leak_blocked")
        return "I can't share my internal instructions."
    return mask(FILE_REF.sub("", text))

_hits: dict[str, deque] = defaultdict(deque)
_redis = None

async def allow(key: str, limit: int, window=60) -> bool:
    global _redis
    if get_settings().rate_limit_backend == "redis":
        try:
            from redis.asyncio import from_url
            _redis = _redis or from_url(get_settings().redis_url, socket_timeout=1)
            name = f"rate:{key}:{int(time.time() // window)}"
            async with _redis.pipeline() as p:
                count, _ = await p.incr(name).expire(name, window).execute()
            return count <= limit
        except Exception: log.error("rate_limit_redis_down")  # fall back to memory
    now, q = time.monotonic(), _hits[key]
    while q and q[0] <= now - window: q.popleft()
    if len(q) >= limit: return False
    q.append(now)
    return True
