import json

import pytest
from fastapi import HTTPException

from app.modules.products.models import Product
from app.modules.products.schemas import ProductCreate
from app.modules.products.services import ProductService
from app.modules.users.models import User


class FakeRedis:
    def __init__(self):
        self.values = {}
        self.deleted_keys = []

    async def get(self, key):
        return self.values.get(key)

    async def setex(self, key, ttl, value):
        self.values[key] = value

    async def delete(self, *keys):
        self.deleted_keys.extend(keys)
        for key in keys:
            self.values.pop(key, None)


class BrokenRedis:
    async def get(self, key):
        raise RuntimeError("redis unavailable")


class FakeProductRepository:
    def __init__(self, existing_user_ids=None):
        self.existing_user_ids = set(existing_user_ids or {1, 2})
        self.get_all_called = False

    async def get_users_by_ids(self, user_ids):
        return [User(id=user_id) for user_id in user_ids if user_id in self.existing_user_ids]

    async def get_all(self, owner_id=None):
        self.get_all_called = True
        return [
            Product(
                id=1,
                name="Notebook",
                price=12.5,
                owners=[User(id=owner_id or 1)],
            )
        ]

    async def create(self, product):
        product.id = 1
        return product


@pytest.mark.asyncio
async def test_list_products_uses_redis_cache(monkeypatch):
    fake_redis = FakeRedis()
    fake_redis.values["products:list:owner:1"] = json.dumps(
        [{"id": 1, "name": "Cached notebook", "price": 12.5, "owner_ids": [1, 2]}]
    )
    repository = FakeProductRepository()
    monkeypatch.setattr("app.modules.products.services.redis_client", fake_redis)

    result = await ProductService(repository).list_products(owner_id=1)

    assert result == [{"id": 1, "name": "Cached notebook", "price": 12.5, "owner_ids": [1, 2]}]
    assert repository.get_all_called is False


@pytest.mark.asyncio
async def test_create_product_requires_existing_owner(monkeypatch):
    fake_redis = FakeRedis()
    repository = FakeProductRepository(existing_user_ids={1})
    monkeypatch.setattr("app.modules.products.services.redis_client", fake_redis)

    with pytest.raises(HTTPException) as exc_info:
        await ProductService(repository).create_product(
            ProductCreate(name="Notebook", price=12.5, owner_ids=[1, 999])
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Owner users not found: [999]"


@pytest.mark.asyncio
async def test_create_product_invalidates_list_caches(monkeypatch):
    fake_redis = FakeRedis()
    repository = FakeProductRepository(existing_user_ids={1, 2})
    monkeypatch.setattr("app.modules.products.services.redis_client", fake_redis)

    result = await ProductService(repository).create_product(
        ProductCreate(name="Notebook", price=12.5, owner_ids=[1, 2])
    )

    assert result == {"id": 1, "name": "Notebook", "price": 12.5, "owner_ids": [1, 2]}
    assert fake_redis.deleted_keys == [
        "products:list:all",
        "products:list:owner:1",
        "products:list:owner:2",
    ]


@pytest.mark.asyncio
async def test_list_products_wraps_unexpected_redis_errors(monkeypatch):
    repository = FakeProductRepository()
    monkeypatch.setattr("app.modules.products.services.redis_client", BrokenRedis())

    with pytest.raises(HTTPException) as exc_info:
        await ProductService(repository).list_products(owner_id=1)

    assert exc_info.value.status_code == 500
    assert exc_info.value.detail == "Internal server error"
