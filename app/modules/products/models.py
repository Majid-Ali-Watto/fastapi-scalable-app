from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.products.associations import user_products


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column()
    price: Mapped[float] = mapped_column()
    owners: Mapped[list["User"]] = relationship(
        secondary=user_products,
        back_populates="products",
    )
