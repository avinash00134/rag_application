import json, logging
from contextvars import ContextVar
from logging.handlers import RotatingFileHandler
from pathlib import Path

request_id: ContextVar[str] = ContextVar("request_id", default="-")

class JsonFormatter(logging.Formatter):
    def format(self, r: logging.LogRecord) -> str:
        data = {"time": self.formatTime(r), "level": r.levelname, "logger": r.name,
                "request_id": request_id.get(), "message": r.getMessage(), **getattr(r, "ctx", {})}
        if r.exc_info:  # frames and type only: exception messages can carry PII
            data["error_type"] = r.exc_info[0].__name__
            data["stack"] = self.formatException(r.exc_info).splitlines()[1:-1]
        return json.dumps(data)

def setup_logging(log_dir: str) -> None:
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    def handler(name: str, level=logging.INFO):
        h = RotatingFileHandler(Path(log_dir) / name, maxBytes=5_000_000, backupCount=3, encoding="utf-8")
        h.setFormatter(JsonFormatter()); h.setLevel(level)
        return h
    root = logging.getLogger("rag")
    root.setLevel(logging.INFO)
    if root.handlers: return
    root.addHandler(handler("app.log")); root.addHandler(handler("errors.log", logging.ERROR))
    for name in ("api", "auth", "security", "retrieval", "llm"):
        logging.getLogger(f"rag.{name}").addHandler(handler(f"{name}.log"))
