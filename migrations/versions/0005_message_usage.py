import sqlalchemy as sa
from alembic import op
revision, down_revision = "0005", "0004"
NAMES = ("request_id", "prompt_tokens", "completion_tokens")

def upgrade():
    # 0004 builds from the models, so a fresh database may already have these columns
    have = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("messages")}
    for name in NAMES:
        if name not in have:
            op.add_column("messages", sa.Column(name, sa.String(64) if name == "request_id" else sa.Integer))

def downgrade():
    for name in NAMES: op.drop_column("messages", name)
