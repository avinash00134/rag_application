"""The single rule for who may read a document."""
from sqlalchemy import and_, or_, select
from app.models.document import Document
from app.models.organisation import Membership, Share, TeamMember

def readable(user_id: str):
    """IDs of documents the user owns, or that are shared with their organisation or team."""
    orgs = select(Membership.org_id).where(Membership.user_id == user_id)
    teams = select(TeamMember.team_id).where(TeamMember.user_id == user_id)
    shared = select(Share.document_id).where(and_(Share.org_id.in_(orgs),
                                                  or_(Share.team_id.is_(None), Share.team_id.in_(teams))))
    return select(Document.id).where(or_(Document.user_id == user_id, Document.id.in_(shared)))
