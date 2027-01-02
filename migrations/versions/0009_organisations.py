from alembic import op
from app.models.organisation import Membership, Organisation, Share, Team, TeamMember
revision, down_revision = "0009", "0008"
TABLES = [m.__table__ for m in (Organisation, Membership, Team, TeamMember, Share)]

def upgrade():
    for t in TABLES: t.create(op.get_bind())

def downgrade():
    for t in reversed(TABLES): t.drop(op.get_bind())
