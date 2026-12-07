"""add course free price consistency constraint

Revision ID: b9d4c2e7f610
Revises: eadb418efd61
"""

from alembic import op

revision = "b9d4c2e7f610"
down_revision = "eadb418efd61"
branch_labels = None
depends_on = None

def upgrade() -> None:

    op.create_check_constraint(
        "ck_courses_free_price_consistency",
        "courses",
        "(is_free = TRUE AND price = 0) OR "
        "(is_free = FALSE AND price > 0)",
    )

def downgrade() -> None:

    op.drop_constraint(
        "ck_courses_free_price_consistency",
        "courses",
        type_="check",
    )