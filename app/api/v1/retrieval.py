from typing import Literal
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.api.v1.deps import current_auth
from app.database import get_db
from app.services import retrieval_service
from app.services.security_service import check_input, clean_untrusted

router = APIRouter(prefix="/api/v1/retrieval", tags=["retrieval"])

class SearchOptions(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    history: list[str] = Field(default=[], max_length=10)
    document_ids: list[str] = Field(default=[], max_length=50)
    mode: Literal["hybrid", "dense", "bm25"] = "hybrid"
    top_k: int = Field(5, ge=1, le=20)
    threshold: float = Field(0.0, ge=-1, le=1)
    max_tokens: int = Field(3000, ge=100, le=16000)
    mmr: bool = False
    expand: bool = False
    compress: bool = False

@router.post("/search")
async def search(body: SearchOptions, auth=Depends(current_auth), db=Depends(get_db)):
    body.query = check_input(body.query)
    results = await retrieval_service.search(db, auth[0].id, body)
    return {"results": [{**r, "text": clean_untrusted(r["text"])} for r in results]}
