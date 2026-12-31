import sqlalchemy as sa
from alembic import op
revision, down_revision = "0007", "0006"

def upgrade():
    op.create_table("prompt_versions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("prompt_id", sa.String(36), sa.ForeignKey("prompts.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("template", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))

def downgrade(): op.drop_table("prompt_versions")
