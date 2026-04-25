"""Add analysis_sessions and chat_history tables.

Revision ID: 002
Revises: 001
Create Date: 2024-01-02 00:00:00.000000
"""

import sqlalchemy as sa
from alembic import op

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "analysis_sessions",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("job_title", sa.String(), nullable=True),
        sa.Column("company_name", sa.String(), nullable=True),
        sa.Column("jd_text", sa.Text(), nullable=False),
        sa.Column("resume_text", sa.Text(), nullable=True),
        sa.Column("match_score", sa.Float(), nullable=True),
        sa.Column("match_label", sa.String(), nullable=True),
        sa.Column("gap_analysis", sa.Text(), nullable=True),
        sa.Column("interview_questions", sa.Text(), nullable=True),
        sa.Column("study_roadmap", sa.Text(), nullable=True),
        sa.Column("resume_bullets", sa.Text(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("error_message", sa.String(), nullable=True),
        sa.Column("keyword_score", sa.Float(), nullable=True),
        sa.Column("embedding_score", sa.Float(), nullable=True),
        sa.Column("llm_score", sa.Float(), nullable=True),
        sa.Column("skill_match_keywords", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_analysis_sessions_created_at", "analysis_sessions", ["created_at"])
    op.create_index("ix_analysis_sessions_status", "analysis_sessions", ["status"])

    op.create_table(
        "chat_history",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("session_id", sa.String(), sa.ForeignKey("analysis_sessions.id"), nullable=False),
        sa.Column("role", sa.String(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_chat_history_session_id", "chat_history", ["session_id"])


def downgrade() -> None:
    op.drop_index("ix_chat_history_session_id", "chat_history")
    op.drop_table("chat_history")
    op.drop_index("ix_analysis_sessions_status", "analysis_sessions")
    op.drop_index("ix_analysis_sessions_created_at", "analysis_sessions")
    op.drop_table("analysis_sessions")
