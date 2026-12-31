from datetime import datetime, timezone
from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.models.user import Base, new_id

def now(): return datetime.now(timezone.utc)
def parent(target): return mapped_column(ForeignKey(target, ondelete="CASCADE"), index=True)

class Conversation(Base):
    __tablename__ = "conversations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = parent("users.id")
    title: Mapped[str] = mapped_column(String(200))
    domain: Mapped[str] = mapped_column(String(50), default="general")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class Thread(Base):
    __tablename__ = "threads"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    conversation_id: Mapped[str] = parent("conversations.id")
    summary: Mapped[str] = mapped_column(Text, default="")
    summarized_until: Mapped[int] = mapped_column(default=0)

class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)  # also the ordering
    thread_id: Mapped[str] = parent("threads.id")
    role: Mapped[str] = mapped_column(String(10))
    content: Mapped[str] = mapped_column(Text)
    tokens: Mapped[int]
    sources: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    request_id: Mapped[str | None] = mapped_column(String(64))
    prompt_tokens: Mapped[int | None]
    completion_tokens: Mapped[int | None]

class Prompt(Base):
    __tablename__ = "prompts"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    owner_id: Mapped[str | None] = parent("users.id")  # None = global, admin managed
    domain: Mapped[str] = mapped_column(String(50))
    template: Mapped[str] = mapped_column(Text)
    is_default: Mapped[bool] = mapped_column(default=False)

class PromptVersion(Base):
    __tablename__ = "prompt_versions"
    id: Mapped[int] = mapped_column(primary_key=True)  # also the ordering
    prompt_id: Mapped[str] = parent("prompts.id")
    template: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
