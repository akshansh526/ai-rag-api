"""add user to documents

Revision ID: 04cb52eef1dd
Revises: 09313be3b778
Create Date: 2026-08-20 21:12:33.779373

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '04cb52eef1dd'
down_revision: Union[str, Sequence[str], None] = '09313be3b778'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Temporarily allow NULL
    op.add_column(
        "documents",
        sa.Column("user_id", sa.Integer(), nullable=True)
    )

    # 2. Existing documents ko first user se associate karo
    op.execute("""
        UPDATE documents
        SET user_id = (SELECT id FROM users ORDER BY id LIMIT 1)
        WHERE user_id IS NULL
    """)

    # 3. Ab NULL allowed nahi hoga
    op.alter_column(
        "documents",
        "user_id",
        existing_type=sa.Integer(),
        nullable=False,
    )

    # 4. Foreign key
    op.create_foreign_key(
        "fk_documents_user_id",
        "documents",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )

    # 5. Index
    op.create_index(
        "ix_documents_user_id",
        "documents",
        ["user_id"],
    )
def downgrade() -> None:
    op.drop_index(
        "ix_documents_user_id",
        table_name="documents",
    )

    op.drop_constraint(
        "fk_documents_user_id",
        "documents",
        type_="foreignkey",
    )

    op.drop_column(
        "documents",
        "user_id",
    )
