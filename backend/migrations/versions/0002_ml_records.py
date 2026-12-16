"""Add consent-compatible emotion and model metadata records."""
from alembic import op
import sqlalchemy as sa

revision = "0002_ml_records"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("model_versions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("version", sa.String(64), nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("version"))
    op.create_index("ix_model_versions_version", "model_versions", ["version"], unique=True)
    op.create_table("emotion_predictions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("conversation_id", sa.Integer(), nullable=True),
        sa.Column("emotion", sa.String(32), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("probabilities", sa.JSON(), nullable=False),
        sa.Column("model_version", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["conversation_id"], ["conversations.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_emotion_predictions_user_id", "emotion_predictions", ["user_id"])
    op.create_index("ix_emotion_predictions_conversation_id", "emotion_predictions", ["conversation_id"])


def downgrade():
    op.drop_index("ix_emotion_predictions_conversation_id", table_name="emotion_predictions")
    op.drop_index("ix_emotion_predictions_user_id", table_name="emotion_predictions")
    op.drop_table("emotion_predictions")
    op.drop_index("ix_model_versions_version", table_name="model_versions")
    op.drop_table("model_versions")
