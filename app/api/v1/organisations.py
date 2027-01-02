from typing import Literal
from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import delete, func, select
from app.api.v1.deps import current_auth
from app.core.exceptions import AppError, Conflict, Forbidden
from app.database import get_db
from app.models.document import Document
from app.models.organisation import Membership, Organisation, Share, Team, TeamMember
from app.models.user import User
from app.repositories.users import UserRepository
from app.services.access_service import readable
from app.services.audit_service import record

router = APIRouter(prefix="/api/v1/orgs", tags=["organisations"])

class Missing(AppError): status, message = 404, "Not found"
class Name(BaseModel): name: str = Field(min_length=1, max_length=100)
class NewMember(BaseModel):
    email: EmailStr
    role: Literal["admin", "member"] = "member"
class ShareBody(BaseModel):
    document_id: str
    team_id: str | None = None

async def member(db, org_id: str, user_id: str, manage=False) -> Membership:
    m = await db.get(Membership, (org_id, user_id))
    if not m: raise Missing()  # outsiders can't tell the organisation exists
    if manage and m.role == "member": raise Forbidden()
    return m

async def team_in(db, org_id: str, team_id: str) -> Team:
    t = await db.get(Team, team_id)
    if not t or t.org_id != org_id: raise Missing()
    return t

@router.post("", status_code=201)
async def create(body: Name, auth=Depends(current_auth), db=Depends(get_db)):
    org = Organisation(name=body.name); db.add(org); await db.flush()
    db.add(Membership(org_id=org.id, user_id=auth[0].id, role="owner")); await db.commit()
    return {"id": org.id, "name": org.name}

@router.get("")
async def mine(auth=Depends(current_auth), db=Depends(get_db)):
    q = select(Organisation, Membership.role).join(Membership).where(Membership.user_id == auth[0].id)
    return [{"id": o.id, "name": o.name, "role": r} for o, r in (await db.execute(q)).all()]

@router.get("/shared-documents")
async def shared(auth=Depends(current_auth), db=Depends(get_db)):
    q = select(Document).where(Document.id.in_(readable(auth[0].id)), Document.user_id != auth[0].id)
    return [{"id": d.id, "file_name": d.file_name, "status": d.status} for d in (await db.scalars(q)).all()]

@router.get("/{org_id}/members")
async def members(org_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    await member(db, org_id, auth[0].id)
    q = select(User.id, User.email, Membership.role).join(Membership, Membership.user_id == User.id).where(Membership.org_id == org_id)
    return [{"user_id": i, "email": e, "role": r} for i, e, r in (await db.execute(q)).all()]

@router.post("/{org_id}/members", status_code=201)
async def add_member(org_id: str, body: NewMember, auth=Depends(current_auth), db=Depends(get_db)):
    me = await member(db, org_id, auth[0].id, manage=True)
    if body.role == "admin" and me.role != "owner": raise Forbidden()
    user = await UserRepository(db).by_email(body.email)
    if not user: raise Missing("No registered user with that email")
    if await db.get(Membership, (org_id, user.id)): raise Conflict("Already a member")
    db.add(Membership(org_id=org_id, user_id=user.id, role=body.role)); await db.commit()
    await record(db, auth[0].id, "member_added", user.id)
    return {"user_id": user.id}

@router.delete("/{org_id}/members/{user_id}", status_code=204)
async def remove_member(org_id: str, user_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    me = await member(db, org_id, auth[0].id, manage=user_id != auth[0].id)
    target = await member(db, org_id, user_id)
    if target.role == "admin" and me.role != "owner" and user_id != auth[0].id: raise Forbidden()
    if target.role == "owner":
        owners = await db.scalar(select(func.count()).select_from(Membership).where(Membership.org_id == org_id, Membership.role == "owner"))
        if owners == 1: raise Conflict("An organisation needs an owner")
        if me.role != "owner": raise Forbidden()
    teams = select(Team.id).where(Team.org_id == org_id)
    await db.execute(delete(TeamMember).where(TeamMember.user_id == user_id, TeamMember.team_id.in_(teams)))
    theirs = select(Document.id).where(Document.user_id == user_id)  # their shares leave with them
    await db.execute(delete(Share).where(Share.org_id == org_id, Share.document_id.in_(theirs)))
    await db.delete(target); await db.commit()
    await record(db, auth[0].id, "member_removed", user_id)

@router.post("/{org_id}/teams", status_code=201)
async def add_team(org_id: str, body: Name, auth=Depends(current_auth), db=Depends(get_db)):
    await member(db, org_id, auth[0].id, manage=True)
    if await db.scalar(select(Team.id).where(Team.org_id == org_id, Team.name == body.name)): raise Conflict("Team exists")
    t = Team(org_id=org_id, name=body.name); db.add(t); await db.commit()
    return {"id": t.id, "name": t.name}

@router.get("/{org_id}/teams")
async def teams(org_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    await member(db, org_id, auth[0].id)
    return [{"id": t.id, "name": t.name} for t in (await db.scalars(select(Team).where(Team.org_id == org_id))).all()]

@router.put("/{org_id}/teams/{team_id}/members/{user_id}", status_code=204)
async def join_team(org_id: str, team_id: str, user_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    await member(db, org_id, auth[0].id, manage=True); await team_in(db, org_id, team_id); await member(db, org_id, user_id)
    await db.merge(TeamMember(team_id=team_id, user_id=user_id)); await db.commit()
    await record(db, auth[0].id, "team_joined", user_id)

@router.delete("/{org_id}/teams/{team_id}/members/{user_id}", status_code=204)
async def leave_team(org_id: str, team_id: str, user_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    await member(db, org_id, auth[0].id, manage=True); await team_in(db, org_id, team_id)
    await db.execute(delete(TeamMember).where(TeamMember.team_id == team_id, TeamMember.user_id == user_id)); await db.commit()
    await record(db, auth[0].id, "team_left", user_id)

@router.post("/{org_id}/shares", status_code=201)
async def share(org_id: str, body: ShareBody, auth=Depends(current_auth), db=Depends(get_db)):
    me = await member(db, org_id, auth[0].id)
    d = await db.get(Document, body.document_id)
    if not d or d.user_id != auth[0].id: raise Missing()  # only the document's owner can share it
    if body.team_id:
        await team_in(db, org_id, body.team_id)
        if me.role == "member" and not await db.get(TeamMember, (body.team_id, auth[0].id)): raise Forbidden()
    s = Share(document_id=d.id, org_id=org_id, team_id=body.team_id); db.add(s); await db.commit()
    await record(db, auth[0].id, "document_shared", d.id)
    return {"id": s.id}

@router.get("/{org_id}/shares")
async def shares(org_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    me = await member(db, org_id, auth[0].id)
    q = select(Share, Document.file_name, Document.user_id).join(Document).where(Share.org_id == org_id)
    return [{"id": s.id, "document_id": s.document_id, "file_name": n, "team_id": s.team_id}
            for s, n, owner in (await db.execute(q)).all() if me.role != "member" or owner == auth[0].id]

@router.delete("/{org_id}/shares/{share_id}", status_code=204)
async def unshare(org_id: str, share_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    me = await member(db, org_id, auth[0].id)
    s = await db.get(Share, share_id)
    if not s or s.org_id != org_id: raise Missing()
    d = await db.get(Document, s.document_id)
    if d.user_id != auth[0].id and me.role == "member": raise Forbidden()
    await db.delete(s); await db.commit()
    await record(db, auth[0].id, "document_unshared", d.id)
