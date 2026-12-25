import pytest
from httpx import AsyncClient

from app.main import app
from app.modules.products.router import get_product_service


class FakeProductService:
    async def create_product(self, payload):
        return {"id": 1, **payload.model_dump()}

    async def list_products(self, owner_id=None):
        return [{"id": 1, "name": "Notebook", "price": 12.5, "owner_ids": []}]


@pytest.fixture(autouse=True)
def fake_service():
    app.dependency_overrides[get_product_service] = FakeProductService


@pytest.mark.asyncio
async def test_request_body_passes_through_the_logging_middleware(client: AsyncClient):
    payload = {"name": "Notebook", "price": 12.5, "owner_ids": [1]}

    response = await client.post("/api/v1/products/", json=payload)

    assert response.status_code == 201
    assert response.json() == {"id": 1, **payload}


@pytest.mark.asyncio
async def test_products_without_owners_can_be_listed(client: AsyncClient):
    response = await client.get("/api/v1/products/")

    assert response.status_code == 200
    assert response.json()[0]["owner_ids"] == []


@pytest.mark.asyncio
async def test_creating_a_product_still_requires_an_owner(client: AsyncClient):
    response = await client.post(
        "/api/v1/products/", json={"name": "Notebook", "price": 12.5, "owner_ids": []}
    )

    assert response.status_code == 422
