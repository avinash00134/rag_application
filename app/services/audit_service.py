from app.models.user import AuditEvent

async def record(db, user_id: str, action: str, target: str = "") -> None:
    """Append-only trail of who did what. Never store message or document text here."""
    db.add(AuditEvent(user_id=user_id, action=action, target=target[:2000]))
    await db.commit()
