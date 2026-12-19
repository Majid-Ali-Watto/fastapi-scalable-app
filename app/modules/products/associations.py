from sqlalchemy import Column, ForeignKey, Table

from app.core.database import Base

user_products = Table(
    "user_products",
    Base.metadata,
    Column("user_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("product_id", ForeignKey("products.id", ondelete="CASCADE"), primary_key=True),
)
