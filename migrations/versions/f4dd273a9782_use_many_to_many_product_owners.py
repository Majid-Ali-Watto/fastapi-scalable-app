"""use many to many product owners

Revision ID: f4dd273a9782
Revises: c72a7c5c2a70
Create Date: 2026-07-22 20:05:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f4dd273a9782"
down_revision: Union[str, None] = "c72a7c5c2a70"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "user_products",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "product_id"),
    )
    op.execute(
        """
        INSERT INTO user_products (user_id, product_id)
        SELECT owner_id, id
        FROM products
        WHERE owner_id IS NOT NULL
        """
    )
    op.drop_constraint("fk_products_owner_id_users", "products", type_="foreignkey")
    op.drop_index(op.f("ix_products_owner_id"), table_name="products")
    op.drop_column("products", "owner_id")


def downgrade() -> None:
    op.add_column("products", sa.Column("owner_id", sa.Integer(), nullable=True))
    op.execute(
        """
        UPDATE products
        SET owner_id = owner_map.user_id
        FROM (
            SELECT product_id, MIN(user_id) AS user_id
            FROM user_products
            GROUP BY product_id
        ) AS owner_map
        WHERE products.id = owner_map.product_id
        """
    )
    op.execute("DELETE FROM products WHERE owner_id IS NULL")
    op.alter_column("products", "owner_id", nullable=False)
    op.create_index(op.f("ix_products_owner_id"), "products", ["owner_id"], unique=False)
    op.create_foreign_key(
        "fk_products_owner_id_users",
        "products",
        "users",
        ["owner_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.drop_table("user_products")
