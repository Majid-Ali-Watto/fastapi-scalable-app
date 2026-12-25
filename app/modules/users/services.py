import structlog
from fastapi import HTTPException, status

from app.core.security import hash_password
from app.modules.users.models import User
from app.modules.users.repositories import UserRepository
from app.modules.users.schemas import UserCreate, UserUpdate

logger = structlog.get_logger()


class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    async def get_all_users(self) -> list[User]:
        try:
            logger.info("fetching_all_users")
            return await self.repository.get_all()
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error("fetching_all_users_failed", exc)

    async def get_user_by_id(self, user_id: int) -> User:
        try:
            logger.info("fetching_user_by_id", user_id=user_id)
            user = await self.repository.get_by_id(user_id)
            if not user:
                logger.warning("user_not_found", user_id=user_id)
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found",
                )
            return user
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error("fetching_user_by_id_failed", exc, user_id=user_id)

    async def register_user(self, payload: UserCreate) -> User:
        try:
            logger.info("executing_user_registration_flow", email=payload.email)

            existing_user = await self.repository.get_by_email(payload.email)
            if existing_user:
                logger.warning("registration_aborted_email_exists", email=payload.email)
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered",
                )

            existing_user = await self.repository.get_by_username(payload.username)
            if existing_user:
                logger.warning(
                    "registration_aborted_username_exists",
                    username=payload.username,
                )
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already registered",
                )

            new_user = User(
                username=payload.username,
                email=payload.email,
                hashed_password=await hash_password(payload.password),
            )
            return await self.repository.create(new_user)
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error(
                "registering_user_failed",
                exc,
                email=payload.email,
                username=payload.username,
            )

    async def update_user(self, user_id: int, payload: UserUpdate) -> User:
        try:
            logger.info("updating_user_started", user_id=user_id)
            user = await self.get_user_by_id(user_id)

            if payload.email and payload.email != user.email:
                existing_user = await self.repository.get_by_email(payload.email)
                if existing_user:
                    logger.warning("user_update_aborted_email_exists", email=payload.email)
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Email already registered",
                    )

            if payload.username and payload.username != user.username:
                existing_user = await self.repository.get_by_username(payload.username)
                if existing_user:
                    logger.warning(
                        "user_update_aborted_username_exists",
                        username=payload.username,
                    )
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Username already registered",
                    )

            updated_user = await self.repository.update(user_id, payload)
            logger.info("updating_user_completed", user_id=user_id)
            return updated_user
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error("updating_user_failed", exc, user_id=user_id)

    async def delete_user(self, user_id: int) -> None:
        try:
            logger.info("deleting_user_started", user_id=user_id)
            deleted = await self.repository.delete(user_id)
            if not deleted:
                logger.warning("user_delete_aborted_not_found", user_id=user_id)
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found",
                )
            logger.info("deleting_user_completed", user_id=user_id)
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error("deleting_user_failed", exc, user_id=user_id)

    async def get_user_products(self, user_id: int) -> list[dict]:
        try:
            logger.info("fetching_user_products_started", user_id=user_id)
            await self.get_user_by_id(user_id)
            products = await self.repository.get_products(user_id)
            serialized_products = [
                {
                    "id": product.id,
                    "name": product.name,
                    "price": product.price,
                    "owner_ids": sorted(owner.id for owner in product.owners),
                }
                for product in products
            ]
            logger.info(
                "fetching_user_products_completed",
                user_id=user_id,
                product_count=len(serialized_products),
            )
            return serialized_products
        except HTTPException:
            raise
        except Exception as exc:
            self._raise_internal_error(
                "fetching_user_products_failed",
                exc,
                user_id=user_id,
            )

    @staticmethod
    def _raise_internal_error(event: str, exc: Exception, **context) -> None:
        logger.exception(event, error=str(exc), **context)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )
