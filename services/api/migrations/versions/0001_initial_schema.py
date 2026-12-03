"""Create the initial SourcePilot persistence schema."""
import sqlalchemy as sa
from alembic import op

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("users", sa.Column("id", sa.String(36), primary_key=True), sa.Column("email", sa.String(255), nullable=False), sa.Column("password_hash", sa.Text(), nullable=False), sa.Column("created_at", sa.DateTime(), nullable=False))
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_table("documents", sa.Column("id", sa.String(36), primary_key=True), sa.Column("workspace_id", sa.String(120), nullable=False), sa.Column("filename", sa.String(255), nullable=False), sa.Column("status", sa.String(32), nullable=False), sa.Column("page_count", sa.Integer(), nullable=False), sa.Column("chunk_count", sa.Integer(), nullable=False), sa.Column("created_at", sa.DateTime(), nullable=False))
    op.create_index("ix_documents_workspace_id", "documents", ["workspace_id"])
    op.create_table("conversations", sa.Column("id", sa.String(36), primary_key=True), sa.Column("workspace_id", sa.String(120), nullable=False), sa.Column("title", sa.String(255), nullable=False), sa.Column("updated_at", sa.DateTime(), nullable=False))
    op.create_index("ix_conversations_workspace_id", "conversations", ["workspace_id"])
    op.create_table("messages", sa.Column("id", sa.String(36), primary_key=True), sa.Column("conversation_id", sa.String(36), sa.ForeignKey("conversations.id"), nullable=False), sa.Column("question", sa.Text(), nullable=False), sa.Column("answer", sa.Text(), nullable=False))
    op.create_index("ix_messages_conversation_id", "messages", ["conversation_id"])

def downgrade() -> None:
    op.drop_index("ix_messages_conversation_id", table_name="messages")
    op.drop_table("messages")
    op.drop_index("ix_conversations_workspace_id", table_name="conversations")
    op.drop_table("conversations")
    op.drop_index("ix_documents_workspace_id", table_name="documents")
    op.drop_table("documents")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
