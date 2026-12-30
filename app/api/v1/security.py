import json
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
