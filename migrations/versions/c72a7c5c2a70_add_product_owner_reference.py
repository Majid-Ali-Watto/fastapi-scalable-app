"""add product owner reference

Revision ID: c72a7c5c2a70
Revises: abadb13673f7
Create Date: 2026-07-22 19:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c72a7c5c2a70"
down_revision: Union[str, None] = "abadb13673f7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("products", sa.Column("owner_id", sa.Integer(), nullable=False))
    op.create_index(op.f("ix_products_owner_id"), "products", ["owner_id"], unique=False)
    op.create_foreign_key(
        "fk_products_owner_id_users",
        "products",
        "users",
        ["owner_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint("fk_products_owner_id_users", "products", type_="foreignkey")
    op.drop_index(op.f("ix_products_owner_id"), table_name="products")
    op.drop_column("products", "owner_id")
