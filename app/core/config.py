from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    environment: str = "production"
    secret_key: str = Field(min_length=32)
    database_url: str
    langsmith_agent_id: str = ""                # set = send to this agent, not a project
    langsmith_agent_environment: str = "local"  # local | development | staging | production
    access_minutes: int = 15
    refresh_days: int = 7
    embedding_provider: str = "huggingface"  # huggingface | openai
    embedding_model: str = "BAAI/bge-small-en-v1.5"  # English; 384 dimensions, 512 tokens
    embedding_query_prefix: str = ""     # only for models that expect an instruction
    embedding_document_prefix: str = ""
    openai_api_key: str | None = None
    chroma_persist_directory: str = "./storage/chroma_db"
    chroma_host: str | None = None
    chroma_port: int = 8001
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L6-v2"  # "none" disables
    rerank_min_score: float = 0.0   # 0..1; 0 keeps all, raise only after evaluating
    rerank_candidates: int = 20     # lower is faster on CPU
    pii_entities: str = "EMAIL,CREDIT_CARD,BANK_ACCOUNT,IFSC,AADHAAR,PAN,GOV_ID,PHONE"
    use_presidio: bool = False
    rate_limit_backend: str = "memory"  # memory | redis
    rate_limit_auth: int = 10   # per minute per IP
    rate_limit_api: int = 120
    llm_provider: str = "openai"  # openai (echo is for tests)
    llm_model: str = "gpt-6.2-sol"
    llm_api_key: str | None = None
    llm_temperature: float | None = None  # not sent unless set
    llm_max_tokens: int = 4000  # includes reasoning tokens
    llm_timeout: int = 60
    vector_store: str = "chroma"  # chroma | qdrant
    qdrant_url: str | None = None
    qdrant_path: str = "./storage/qdrant"
    llm_small_model: str = "gpt-6-luna"      # rewrites, summaries, checks; empty = main model
    fallback_model: str = "gpt-6.1-terra"
    response_cache_seconds: int = 600
    whole_doc_tokens: int = 12000
    verify_answers: bool = False   # extra model call that checks each answer
    ocr_languages: str = "eng"     # e.g. eng+hin
    vision_enabled: bool = False   # sends images to OpenAI, unmasked
    vision_model: str = "gpt-6.1-terra"
    vision_max_images: int = 20
    clamav_host: str = ""          # empty = no malware scan
    clamav_port: int = 3310
    max_failed_logins: int = 5
    lockout_minutes: int = 15
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    mail_from: str = ""
    retention_days: int = 0          # 0 keeps chat history forever
    moderation_enabled: bool = False
    guard_model_enabled: bool = False   # small model also screens questions for injection
    langsmith_tracing: bool = False
    langsmith_api_key: str | None = None
    langsmith_project: str = "rag-app"
    langsmith_endpoint: str = "https://api.smith.langchain.com"  # change for other regions
    langsmith_hide_content: bool = False  # true = send timings and tokens, no text
    llm_reasoning_effort: str = "low"  # empty = model default
    oidc_issuer: str = ""          # empty = single sign-on off
    oidc_client_id: str = ""
    oidc_client_secret: str | None = None
    oidc_redirect_uri: str = "http://localhost:3000/api/v1/auth/sso/callback"
    oidc_success_url: str = "/dashboard"
    oidc_allowed_domains: str = ""  # e.g. company.com
    oidc_trust_email: bool = False  # only for a single-organisation provider that sends no email_verified
    log_dir: str = "logs"
    storage_dir: str = "storage/uploads"
    max_file_mb: int = 20
    max_files: int = 10
    redis_url: str = "redis://localhost:6379"
    tasks_inline: bool = False  # true = process in the API process (no Redis)

@lru_cache
def get_settings() -> Settings:
    return Settings()
