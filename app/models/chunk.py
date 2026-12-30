from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.models.user import Base

class Chunk(Base):
    __tablename__ = "chunks"
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    document_id: Mapped[str] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    position: Mapped[int]
    text: Mapped[str] = mapped_column(Text)
    parent_text: Mapped[str | None] = mapped_column(Text)
    page: Mapped[int | None]
    section: Mapped[str | None] = mapped_column(Text)
    tokens: Mapped[int]
