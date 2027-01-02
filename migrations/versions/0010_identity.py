from alembic import op
from app.models.identity import Identity, Mfa
revision, down_revision = "0010", "0009"

def upgrade():
    for m in (Mfa, Identity): m.__table__.create(op.get_bind())

def downgrade():
    for m in (Identity, Mfa): m.__table__.drop(op.get_bind())
