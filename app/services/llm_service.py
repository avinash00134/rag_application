import logging, time
from functools import lru_cache
from app.core.config import get_settings

log = logging.getLogger("rag.llm")
GEMINI = "https://generativelanguage.googleapis.com/v1beta/openai/"

@lru_cache
def _client(provider: str, key: str | None):
    opts = {"api_key": key, "timeout": get_settings().llm_timeout, "max_retries": 3}
    if provider == "anthropic":
        from anthropic import AsyncAnthropic
        return AsyncAnthropic(**opts)
    if provider in ("openai", "gemini"):
        from openai import AsyncOpenAI
        return AsyncOpenAI(**opts, base_url=GEMINI if provider == "gemini" else None)
    raise ValueError("Unknown LLM provider")

async def _call(provider, model, key, messages, usage, limit):
    """Yields text; records token counts and usage['truncated']."""
    s = get_settings()
    extra = {} if s.llm_temperature is None else {"temperature": s.llm_temperature}
    if provider == "echo":  # offline, tests only
        yield "Test answer [S1]. "; yield "Contact test@example.com now."
    elif provider == "anthropic":
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        chat = [m for m in messages if m["role"] != "system"]
        async with _client(provider, key).messages.stream(model=model, system=system, messages=chat, max_tokens=limit, **extra) as r:
            async for text in r.text_stream: yield text
            final = await r.get_final_message()
            usage.update(prompt=final.usage.input_tokens, completion=final.usage.output_tokens,
                         truncated=final.stop_reason == "max_tokens")
    else:
        field = "max_completion_tokens" if provider == "openai" else "max_tokens"
        r = await _client(provider, key).chat.completions.create(model=model, messages=messages, stream=True,
                                                  stream_options={"include_usage": True}, **{field: limit}, **extra)
        async with r:
            async for chunk in r:
                if chunk.usage: usage.update(prompt=chunk.usage.prompt_tokens, completion=chunk.usage.completion_tokens)
                if not chunk.choices: continue
                if chunk.choices[0].finish_reason == "length": usage["truncated"] = True
                if chunk.choices[0].delta.content: yield chunk.choices[0].delta.content

async def stream(messages: list[dict], usage: dict, max_tokens: int | None = None, small: bool = False):
    """Primary model, then the fallback if the primary fails before producing any text."""
    s, start = get_settings(), time.perf_counter()
    targets = [(s.llm_provider, (small and s.llm_small_model) or s.llm_model, s.llm_api_key)]
    if s.fallback_provider: targets.append((s.fallback_provider, s.fallback_model, s.fallback_api_key))
    for n, (provider, model, key) in enumerate(targets, 1):
        sent = False
        try:
            async for text in _call(provider, model, key, messages, usage, max_tokens or s.llm_max_tokens):
                sent = True
                yield text
        except Exception as e:
            if sent or n == len(targets): raise
            log.warning("llm_fallback", extra={"ctx": {"provider": provider, "error": type(e).__name__}})
            continue
        log.info("llm_call", extra={"ctx": {"provider": provider, "model": model, **usage,
                                            "ms": round((time.perf_counter() - start) * 1000)}})
        return

async def complete(instruction: str, text: str, max_tokens: int = 500) -> str | None:
    """Helper calls on the small model. None means: use the offline fallback."""
    if get_settings().llm_provider == "echo": return None
    messages = [{"role": "system", "content": instruction}, {"role": "user", "content": text}]
    try: return "".join([t async for t in stream(messages, {}, max_tokens, small=True)]).strip() or None
    except Exception:
        log.error("llm_helper_failed", exc_info=True)
        return None
