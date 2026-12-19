from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.products.models import Product
from app.modules.products.schemas import ProductUpdate
from app.modules.users.models import User


class ProductRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_users_by_ids(self, user_ids: list[int]) -> list[User]:
        result = await self.db.execute(select(User).where(User.id.in_(user_ids)))
        return list(result.scalars().all())

    async def get_by_id(self, product_id: int) -> Optional[Product]:
        result = await self.db.execute(
            select(Product)
            .options(selectinload(Product.owners))
            .where(Product.id == product_id)
        )
        return result.scalars().first()

    async def get_all(self, owner_id: int | None = None) -> list[Product]:
        statement = select(Product).options(selectinload(Product.owners)).order_by(Product.id)
        if owner_id is not None:
            statement = statement.join(Product.owners).where(User.id == owner_id)

        result = await self.db.execute(statement)
        return list(result.scalars().unique().all())

    async def create(self, product: Product) -> Product:
        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product, attribute_names=["owners"])
        return product

    async def update(
        self,
        product_id: int,
        payload: ProductUpdate,
        owners: list[User] | None = None,
    ) -> Optional[Product]:
        db_product = await self.get_by_id(product_id)
        if not db_product:
            return None

        update_data = payload.model_dump(exclude={"owner_ids"}, exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_product, key, value)

        if owners is not None:
            db_product.owners = owners

        await self.db.flush()
        await self.db.refresh(db_product, attribute_names=["owners"])
        return db_product

    async def delete(self, product_id: int) -> bool:
        db_product = await self.get_by_id(product_id)
        if not db_product:
            return False

        await self.db.delete(db_product)
        await self.db.flush()
        return True
