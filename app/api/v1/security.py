import json
from sqlalchemy import select
from app.database import get_db
from app.models.user import AuditEvent
from pathlib import Path
from fastapi import APIRouter, Depends, Query
from app.api.v1.deps import require_role
from app.core.config import get_settings

router = APIRouter(prefix="/api/v1/security", tags=["security"])

@router.get("/audit", dependencies=[Depends(require_role("admin"))])
async def audit(limit: int = Query(100, ge=1, le=500)):
    path = Path(get_settings().log_dir) / "security.log"
    lines = path.read_text(encoding="utf-8").splitlines()[-limit:] if path.exists() else []
    return [json.loads(line) for line in lines]

@router.get("/audit-events", dependencies=[Depends(require_role("admin"))])
async def events(user_id: str | None = None, limit: int = Query(100, ge=1, le=500), db=Depends(get_db)):
    q = select(AuditEvent).order_by(AuditEvent.id.desc()).limit(limit)
    if user_id: q = q.where(AuditEvent.user_id == user_id)
    return [{"user_id": e.user_id, "action": e.action, "target": e.target, "at": e.created_at} for e in (await db.scalars(q)).all()]
