import sqlalchemy as sa
from alembic import op
revision, down_revision = "0003", "0002"

def upgrade():
    op.add_column("documents", sa.Column("chunk_options", sa.JSON))
    op.create_table("chunks",
        sa.Column("id", sa.String(50), primary_key=True),
        sa.Column("document_id", sa.String(36), sa.ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("position", sa.Integer, nullable=False),
        sa.Column("text", sa.Text, nullable=False),
        sa.Column("parent_text", sa.Text),
        sa.Column("page", sa.Integer),
        sa.Column("section", sa.Text),
        sa.Column("tokens", sa.Integer, nullable=False))

def downgrade():
    op.drop_table("chunks"); op.drop_column("documents", "chunk_options")
