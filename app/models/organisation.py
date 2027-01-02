from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.models.document import Document  # noqa: F401  (foreign key target)
from app.models.user import Base, new_id

def link(target, **kw): return mapped_column(ForeignKey(target, ondelete="CASCADE"), index=True, **kw)

class Organisation(Base):
    __tablename__ = "organisations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(100))

class Membership(Base):
    __tablename__ = "memberships"
    org_id: Mapped[str] = link("organisations.id", primary_key=True)
    user_id: Mapped[str] = link("users.id", primary_key=True)
    role: Mapped[str] = mapped_column(String(10), default="member")  # owner | admin | member

class Team(Base):
    __tablename__ = "teams"
    __table_args__ = (UniqueConstraint("org_id", "name"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    org_id: Mapped[str] = link("organisations.id")
    name: Mapped[str] = mapped_column(String(100))

class TeamMember(Base):
    __tablename__ = "team_members"
    team_id: Mapped[str] = link("teams.id", primary_key=True)
    user_id: Mapped[str] = link("users.id", primary_key=True)

class Share(Base):
    __tablename__ = "document_shares"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    document_id: Mapped[str] = link("documents.id")
    org_id: Mapped[str] = link("organisations.id")
    team_id: Mapped[str | None] = link("teams.id", nullable=True)  # None = whole organisation
