import logging, time
from functools import lru_cache
from app.core.config import get_settings

log = logging.getLogger("rag.llm")
GEMINI = "https://generativelanguage.googleapis.com/v1beta/openai/"

@lru_cache
def _client():
    s = get_settings()
    opts = {"api_key": s.llm_api_key, "timeout": s.llm_timeout, "max_retries": 3}  # SDK backoff, transient only
    if s.llm_provider == "anthropic":
        from anthropic import AsyncAnthropic
        return AsyncAnthropic(**opts)
    if s.llm_provider in ("openai", "gemini"):
        from openai import AsyncOpenAI
        return AsyncOpenAI(**opts, base_url=GEMINI if s.llm_provider == "gemini" else None)
    raise ValueError("Unknown LLM provider")

async def stream(messages: list[dict], usage: dict, max_tokens: int | None = None):
    s, start = get_settings(), time.perf_counter()
    limit = max_tokens or s.llm_max_tokens
    extra = {} if s.llm_temperature is None else {"temperature": s.llm_temperature}
    if s.llm_provider == "echo":  # offline, tests only
        yield "Test answer. "; yield "Contact test@example.com now."
    elif s.llm_provider == "anthropic":
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        chat = [m for m in messages if m["role"] != "system"]
        async with _client().messages.stream(model=s.llm_model, system=system, messages=chat, max_tokens=limit, **extra) as r:
            async for text in r.text_stream: yield text
            final = await r.get_final_message()
            usage.update(prompt=final.usage.input_tokens, completion=final.usage.output_tokens)
    else:
        key = "max_completion_tokens" if s.llm_provider == "openai" else "max_tokens"
        r = await _client().chat.completions.create(model=s.llm_model, messages=messages, stream=True,
                                                    stream_options={"include_usage": True}, **{key: limit}, **extra)
        async with r:
            async for chunk in r:
                if chunk.usage: usage.update(prompt=chunk.usage.prompt_tokens, completion=chunk.usage.completion_tokens)
                if chunk.choices and chunk.choices[0].delta.content: yield chunk.choices[0].delta.content
    log.info("llm_call", extra={"ctx": {"provider": s.llm_provider, "model": s.llm_model, **usage,
                                        "ms": round((time.perf_counter() - start) * 1000)}})

async def complete(instruction: str, text: str, max_tokens: int = 500) -> str | None:
    """Small helper call (rewrite, summary). None means: use the offline fallback."""
    if get_settings().llm_provider == "echo": return None
    messages = [{"role": "system", "content": instruction}, {"role": "user", "content": text}]
    try: return "".join([t async for t in stream(messages, {}, max_tokens)]).strip() or None
    except Exception:
        log.error("llm_helper_failed", exc_info=True)
        return None
