"""LangSmith tracing. Personal data is masked before anything leaves the machine."""
import os
from functools import lru_cache
from app.core.config import get_settings

def enabled() -> bool:
    s = get_settings()
    return s.langsmith_tracing and bool(s.langsmith_api_key)

@lru_cache
def client():
    from langsmith import Client
    from langsmith.anonymizer import create_anonymizer
    from app.services.pii_service import mask
    s = get_settings()
    privacy = {"hide_inputs": True, "hide_outputs": True} if s.langsmith_hide_content else \
        {"anonymizer": create_anonymizer(lambda text, path: mask(text))}
    return Client(api_key=s.langsmith_api_key, api_url=s.langsmith_endpoint, **privacy)

def setup() -> None:
    """Call once per process. One shared client, so LangGraph runs are masked too."""
    if not enabled():
        os.environ["LANGSMITH_TRACING"] = "false"  # never trace unmasked by accident
        return
    import langsmith
    s = get_settings()
    os.environ["LANGSMITH_TRACING"] = "true"
    destination = {}
    if s.langsmith_agent_id:
        os.environ["LANGSMITH_AGENT_ID"] = s.langsmith_agent_id
        os.environ["LANGSMITH_AGENT_ENVIRONMENT"] = s.langsmith_agent_environment
        for old in ("LANGSMITH_PROJECT", "LANGCHAIN_PROJECT", "LANGCHAIN_SESSION"):
            os.environ.pop(old, None)
    else:
        destination["project_name"] = s.langsmith_project
    langsmith.configure(client=client(), enabled=True, **destination)

def wrap(openai_client):
    if not enabled(): return openai_client
    from langsmith.wrappers import wrap_openai
    return wrap_openai(openai_client, tracing_extra={"client": client()})
