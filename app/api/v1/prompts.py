from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import or_, select, update
from app.api.v1.conversations import Missing
from app.api.v1.deps import current_auth
from app.core.exceptions import Forbidden
from app.database import get_db
from app.models.conversation import Prompt

router = APIRouter(prefix="/api/v1/prompts", tags=["prompts"])

class Create(BaseModel):
    domain: str = Field(min_length=1, max_length=50)
    template: str = Field(min_length=10, max_length=4000)
    is_default: bool = False
    is_global: bool = False
class Change(BaseModel):
    template: str | None = Field(None, min_length=10, max_length=4000)
    is_default: bool | None = None

def out(p, user):  # global template text is visible to admins only
    visible = p.owner_id == user.id or user.role == "admin"
    return {"id": p.id, "domain": p.domain, "is_default": p.is_default, "is_global": p.owner_id is None,
            "template": p.template if visible else None}

async def find(db, user, prompt_id: str, write=False) -> Prompt:
    p = await db.get(Prompt, prompt_id)
    if not p or p.owner_id not in (None, user.id): raise Missing()
    if write and p.owner_id is None and user.role != "admin": raise Forbidden()
    return p

async def single_default(db, p):
    if p.is_default:
        await db.execute(update(Prompt).where(Prompt.domain == p.domain, Prompt.owner_id == p.owner_id,
                                              Prompt.id != p.id).values(is_default=False))

@router.post("", status_code=201)
async def create(body: Create, auth=Depends(current_auth), db=Depends(get_db)):
    user = auth[0]
    if body.is_global and user.role != "admin": raise Forbidden()
    p = Prompt(owner_id=None if body.is_global else user.id, domain=body.domain,
               template=body.template, is_default=body.is_default)
    db.add(p); await db.flush(); await single_default(db, p); await db.commit()
    return out(p, user)

@router.get("")
async def list_all(auth=Depends(current_auth), db=Depends(get_db)):
    q = select(Prompt).where(or_(Prompt.owner_id == auth[0].id, Prompt.owner_id.is_(None)))
    return [out(p, auth[0]) for p in (await db.scalars(q)).all()]

@router.get("/{prompt_id}")
async def get_one(prompt_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    return out(await find(db, auth[0], prompt_id), auth[0])

@router.patch("/{prompt_id}")
async def change(prompt_id: str, body: Change, auth=Depends(current_auth), db=Depends(get_db)):
    p = await find(db, auth[0], prompt_id, write=True)
    for k, v in body.model_dump(exclude_none=True).items(): setattr(p, k, v)
    await single_default(db, p); await db.commit()
    return out(p, auth[0])

@router.delete("/{prompt_id}", status_code=204)
async def remove(prompt_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    await db.delete(await find(db, auth[0], prompt_id, write=True)); await db.commit()
