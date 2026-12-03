"""Add per-user JWT revocation version."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f08ac42d61be"
down_revision: Union[str, None] = "a7b4c9d1e2f3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "auth_version",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "auth_version")
