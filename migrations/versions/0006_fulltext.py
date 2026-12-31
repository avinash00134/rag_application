from alembic import op
revision, down_revision = "0006", "0005"

def upgrade():
    if op.get_bind().dialect.name == "postgresql":
        op.execute("CREATE INDEX ix_chunks_fts ON chunks USING gin "
                   "(to_tsvector('simple', coalesce(section, '') || ' ' || text))")

def downgrade():
    if op.get_bind().dialect.name == "postgresql": op.execute("DROP INDEX ix_chunks_fts")
