import logging, time
from functools import lru_cache
from app.core import tracing
from app.core.config import get_settings

log = logging.getLogger("rag.llm")

@lru_cache
def client():
    from openai import AsyncOpenAI
    s = get_settings()
    return tracing.wrap(AsyncOpenAI(api_key=s.llm_api_key or s.openai_api_key, timeout=s.llm_timeout, max_retries=3))

async def _call(model, messages, usage, limit):
    """Yields text; records token counts and usage['truncated']."""
    s = get_settings()
    if s.llm_provider == "echo":  # offline, tests only
        yield "Test answer [S1]. "; yield "Contact test@example.com now."
        return
    extra = {} if s.llm_temperature is None else {"temperature": s.llm_temperature}
    if s.llm_reasoning_effort: extra["reasoning_effort"] = s.llm_reasoning_effort
    async def create():
        return await client().chat.completions.create(model=model, messages=messages, stream=True,
                   max_completion_tokens=limit, stream_options={"include_usage": True}, **extra)
    try: r = await create()
    except Exception as e:
        if type(e).__name__ != "BadRequestError" or not extra.pop("reasoning_effort", None): raise
        r = await create()  # this model doesn't accept the setting
    async with r:
        async for chunk in r:
            if chunk.usage: usage.update(prompt=chunk.usage.prompt_tokens, completion=chunk.usage.completion_tokens)
            if not chunk.choices: continue
            if chunk.choices[0].finish_reason == "length": usage["truncated"] = True
            if chunk.choices[0].delta.content: yield chunk.choices[0].delta.content

async def stream(messages: list[dict], usage: dict, max_tokens: int | None = None, small: bool = False):
    """Main model, then the fallback model if the first fails before producing any text."""
    s, start = get_settings(), time.perf_counter()
    models = [(small and s.llm_small_model) or s.llm_model] + ([s.fallback_model] if s.fallback_model else [])
    for n, model in enumerate(models, 1):
        sent = False
        try:
            async for text in _call(model, messages, usage, max_tokens or s.llm_max_tokens):
                sent = True
                yield text
        except Exception as e:
            if sent or n == len(models): raise
            log.warning("llm_fallback", extra={"ctx": {"model": model, "error": type(e).__name__}})
            continue
        log.info("llm_call", extra={"ctx": {"model": model, **usage, "ms": round((time.perf_counter() - start) * 1000)}})
        return

async def complete(instruction: str, text: str, max_tokens: int = 500) -> str | None:
    """Helper calls on the small model. None means: use the offline fallback."""
    if get_settings().llm_provider == "echo": return None
    messages = [{"role": "system", "content": instruction}, {"role": "user", "content": text}]
    try: return "".join([t async for t in stream(messages, {}, max(max_tokens, 2000), small=True)]).strip() or None
    except Exception:
        log.error("llm_helper_failed", exc_info=True)
        return None
