import logging
from app.core.config import get_settings
from app.services import llm_service
from app.services.security_service import Blocked

async def moderate(text: str) -> None:
    """OpenAI moderation of user input. An outage is logged and lets the request through."""
    if not get_settings().moderation_enabled: return
    try: result = await llm_service.client().moderations.create(model="omni-moderation-latest", input=text)
    except Exception:
        logging.getLogger("rag.security").error("moderation_unavailable", exc_info=True)
        return
    if result.results[0].flagged:
        logging.getLogger("rag.security").warning("moderation_blocked")
        raise Blocked()
