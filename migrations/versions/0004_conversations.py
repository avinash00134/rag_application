from alembic import op
from app.models.conversation import Conversation, Message, Prompt, Thread
revision, down_revision = "0004", "0003"
TABLES = [Conversation.__table__, Thread.__table__, Message.__table__, Prompt.__table__]

def upgrade():
    for t in TABLES: t.create(op.get_bind())

def downgrade():
    for t in reversed(TABLES): t.drop(op.get_bind())
