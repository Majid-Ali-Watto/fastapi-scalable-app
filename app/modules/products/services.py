import json

import structlog
from fastapi import HTTPException, status

from app.core.redis import redis_client
from app.modules.products.models import Product
from app.modules.products.repositories import ProductRepository
from app.modules.products.schemas import ProductCreate, ProductUpdate
from app.modules.users.models import User

logger = structlog.get_logger()

PRODUCT_CACHE_TTL_SECONDS = 300


class ProductService:
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    async def list_products(self, owner_id: int | None = None) -> list[dict]:
        try:
            logger.info("listing_products_started", owner_id=owner_id)
            cache_key = self._list_cache_key(owner_id)
            cached_products = await redis_client.get(cache_key)
            if cached_products:
                logger.info("product_list_cache_hit", owner_id=owner_id, cache_key=cache_key)
                return json.loads(cached_products)

            logger.info("product_list_cache_miss", owner_id=owner_id, cache_key=cache_key)
            products = await self.repository.get_all(owner_id=owner_id)
            serialized_products = [self._serialize(product) for product in products]
            await redis_client.setex(
                cache_key,
                PRODUCT_CACHE_TTL_SECONDS,
                json.dumps(serialized_products),
            )
            logger.info(
                "listing_products_completed",
                owner_id=owner_id,
                product_count=len(serialized_products),
                cache_key=cache_key,
            )
            return serialized_products
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error("listing_products_failed", exc, owner_id=owner_id)

    async def create_product(self, payload: ProductCreate) -> dict:
        try:
            logger.info(
                "creating_product_started",
                name=payload.name,
                price=payload.price,
                owner_ids=payload.owner_ids,
            )
            owners = await self._get_existing_users(payload.owner_ids)

            product = Product(
                name=payload.name,
                price=payload.price,
                owners=owners,
            )
            created_product = await self.repository.create(product)
            await self._invalidate_list_caches(owner_ids=self._owner_ids(created_product))
            serialized_product = self._serialize(created_product)
            logger.info(
                "creating_product_completed",
                product_id=created_product.id,
                owner_ids=serialized_product["owner_ids"],
            )
            return serialized_product
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error(
                "creating_product_failed",
                exc,
                name=payload.name,
                owner_ids=payload.owner_ids,
            )

    async def get_product(self, product_id: int) -> dict:
        try:
            logger.info("fetching_product_started", product_id=product_id)
            cache_key = self._product_cache_key(product_id)
            cached_product = await redis_client.get(cache_key)
            if cached_product:
                logger.info("product_cache_hit", product_id=product_id, cache_key=cache_key)
                return json.loads(cached_product)

            logger.info("product_cache_miss", product_id=product_id, cache_key=cache_key)
            product = await self.repository.get_by_id(product_id)
            if not product:
                logger.warning("product_not_found", product_id=product_id)
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Product not found",
                )

            serialized_product = self._serialize(product)
            await redis_client.setex(
                cache_key,
                PRODUCT_CACHE_TTL_SECONDS,
                json.dumps(serialized_product),
            )
            logger.info(
                "fetching_product_completed",
                product_id=product_id,
                owner_ids=serialized_product["owner_ids"],
                cache_key=cache_key,
            )
            return serialized_product
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error(
                "fetching_product_failed",
                exc,
                product_id=product_id,
            )

    async def get_product_owners(self, product_id: int) -> list[dict]:
        try:
            logger.info("fetching_product_owners_started", product_id=product_id)
            product = await self.repository.get_by_id(product_id)
            if not product:
                logger.warning("product_owners_fetch_aborted_not_found", product_id=product_id)
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Product not found",
                )

            owners = [
                {
                    "id": owner.id,
                    "username": owner.username,
                    "email": owner.email,
                }
                for owner in sorted(product.owners, key=lambda user: user.id)
            ]
            logger.info(
                "fetching_product_owners_completed",
                product_id=product_id,
                owner_count=len(owners),
            )
            return owners
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error(
                "fetching_product_owners_failed",
                exc,
                product_id=product_id,
            )

    async def update_product(self, product_id: int, payload: ProductUpdate) -> dict:
        try:
            update_data = payload.model_dump(exclude_unset=True)
            logger.info(
                "updating_product_started",
                product_id=product_id,
                update_fields=sorted(update_data.keys()),
            )
            existing_product = await self.repository.get_by_id(product_id)
            if not existing_product:
                logger.warning("product_update_aborted_not_found", product_id=product_id)
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Product not found",
                )

            previous_owner_ids = self._owner_ids(existing_product)
            owners = None
            if payload.owner_ids is not None:
                owners = await self._get_existing_users(payload.owner_ids)

            updated_product = await self.repository.update(product_id, payload, owners=owners)
            await self._invalidate_product_caches(
                product_id=product_id,
                owner_ids=previous_owner_ids | self._owner_ids(updated_product),
            )
            serialized_product = self._serialize(updated_product)
            logger.info(
                "updating_product_completed",
                product_id=product_id,
                previous_owner_ids=sorted(previous_owner_ids),
                owner_ids=serialized_product["owner_ids"],
            )
            return serialized_product
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error("updating_product_failed", exc, product_id=product_id)

    async def delete_product(self, product_id: int) -> None:
        try:
            logger.info("deleting_product_started", product_id=product_id)
            product = await self.repository.get_by_id(product_id)
            if not product:
                logger.warning("product_delete_aborted_not_found", product_id=product_id)
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Product not found",
                )

            owner_ids = self._owner_ids(product)
            await self.repository.delete(product_id)
            await self._invalidate_product_caches(product_id=product_id, owner_ids=owner_ids)
            logger.info(
                "deleting_product_completed",
                product_id=product_id,
                owner_ids=sorted(owner_ids),
            )
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error("deleting_product_failed", exc, product_id=product_id)

    async def _get_existing_users(self, user_ids: list[int]) -> list[User]:
        try:
            unique_user_ids = sorted(set(user_ids))
            logger.info("validating_product_owners", owner_ids=unique_user_ids)
            users = await self.repository.get_users_by_ids(unique_user_ids)
            found_user_ids = {user.id for user in users}
            missing_user_ids = sorted(set(unique_user_ids) - found_user_ids)
            if missing_user_ids:
                logger.warning(
                    "product_owner_validation_failed",
                    owner_ids=unique_user_ids,
                    missing_owner_ids=missing_user_ids,
                )
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Owner users not found: {missing_user_ids}",
                )
            logger.info("product_owner_validation_completed", owner_ids=unique_user_ids)
            return users
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error(
                "validating_product_owners_failed",
                exc,
                owner_ids=user_ids,
            )

    async def _invalidate_product_caches(
        self,
        product_id: int,
        owner_ids: set[int],
    ) -> None:
        try:
            keys = [self._product_cache_key(product_id), self._list_cache_key(None)]
            keys.extend(self._list_cache_key(owner_id) for owner_id in owner_ids)
            logger.info(
                "invalidating_product_cache",
                product_id=product_id,
                owner_ids=sorted(owner_ids),
                cache_keys=keys,
            )
            await redis_client.delete(*keys)
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error(
                "invalidating_product_cache_failed",
                exc,
                product_id=product_id,
                owner_ids=sorted(owner_ids),
            )

    async def _invalidate_list_caches(self, owner_ids: set[int]) -> None:
        try:
            keys = [self._list_cache_key(None)]
            keys.extend(self._list_cache_key(owner_id) for owner_id in owner_ids)
            logger.info(
                "invalidating_product_list_cache",
                owner_ids=sorted(owner_ids),
                cache_keys=keys,
            )
            await redis_client.delete(*keys)
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error(
                "invalidating_product_list_cache_failed",
                exc,
                owner_ids=sorted(owner_ids),
            )

    @staticmethod
    def _serialize(product: Product) -> dict:
        return {
            "id": product.id,
            "name": product.name,
            "price": product.price,
            "owner_ids": sorted(user.id for user in product.owners),
        }

    @staticmethod
    def _owner_ids(product: Product) -> set[int]:
        return {user.id for user in product.owners}

    @staticmethod
    def _product_cache_key(product_id: int) -> str:
        return f"products:item:{product_id}"

    @staticmethod
    def _list_cache_key(owner_id: int | None) -> str:
        if owner_id is None:
            return "products:list:all"
        return f"products:list:owner:{owner_id}"

    @staticmethod
    def _raise_internal_error(event: str, exc: Exception, **context) -> None:
        logger.exception(event, error=str(exc), **context)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )
