"""add user session management

Revision ID: c7f4a91d2e60
Revises: 2802aa6fecf0
Create Date: 2026-12-06
"""

from alembic import op
import sqlalchemy as sa


revision = "c7f4a91d2e60"
down_revision = "2802aa6fecf0"
branch_labels = None
depends_on = None


def upgrade() -> None:

    op.create_table(
        "user_sessions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("session_key", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("device_name", sa.String(length=255), nullable=True),
        sa.Column("ip_address", sa.String(length=45), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "last_activity_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "expires_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
        sa.Column(
            "revoked_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("session_key"),
    )

    op.create_index(
        "ix_user_sessions_user_id",
        "user_sessions",
        ["user_id"],
        unique=False,
    )

    op.add_column(
        "refresh_tokens",
        sa.Column(
            "session_id",
            sa.String(length=36),
            nullable=True,
        ),
    )

    op.add_column(
        "refresh_tokens",
        sa.Column(
            "token_family_id",
            sa.String(length=36),
            nullable=True,
        ),
    )

    op.create_foreign_key(
        "fk_refresh_tokens_session_id_user_sessions",
        "refresh_tokens",
        "user_sessions",
        ["session_id"],
        ["session_key"],
        ondelete="CASCADE",
    )

    op.create_index(
        "ix_refresh_tokens_session_id",
        "refresh_tokens",
        ["session_id"],
        unique=False,
    )

    op.create_index(
        "ix_refresh_tokens_token_family_id",
        "refresh_tokens",
        ["token_family_id"],
        unique=False,
    )


def downgrade() -> None:

    op.drop_index(
        "ix_refresh_tokens_token_family_id",
        table_name="refresh_tokens",
    )

    op.drop_index(
        "ix_refresh_tokens_session_id",
        table_name="refresh_tokens",
    )

    op.drop_constraint(
        "fk_refresh_tokens_session_id_user_sessions",
        "refresh_tokens",
        type_="foreignkey",
    )

    op.drop_column(
        "refresh_tokens",
        "token_family_id",
    )

    op.drop_column(
        "refresh_tokens",
        "session_id",
    )

    op.drop_index(
        "ix_user_sessions_user_id",
        table_name="user_sessions",
    )

    op.drop_table("user_sessions")