
"""add session device details

Revision ID: d1c8a7f4b902
Revises: 94bfb8911d22
Create Date: 2026-12-06
"""

from alembic import op
import sqlalchemy as sa


revision = "d1c8a7f4b902"

down_revision = "94bfb8911d22"

branch_labels = None

depends_on = None


def upgrade() -> None:

    op.add_column(
        "user_sessions",
        sa.Column(
            "device_type",
            sa.String(length=30),
            nullable=True,
        ),
    )

    op.add_column(
        "user_sessions",
        sa.Column(
            "user_agent",
            sa.Text(),
            nullable=True,
        ),
    )


def downgrade() -> None:

    op.drop_column(
        "user_sessions",
        "user_agent",
    )

    op.drop_column(
        "user_sessions",
        "device_type",
    )
