from types import SimpleNamespace

import pytest
from httpx import AsyncClient

from app.main import app
from app.modules.users.router import get_user_service


@pytest.mark.asyncio
async def test_api_create_user_integration(client: AsyncClient):
    class FakeUserService:
        async def register_user(self, payload):
            return SimpleNamespace(
                id=1,
                username=payload.username,
                email=payload.email,
            )

    async def override_get_user_service():
        return FakeUserService()

    app.dependency_overrides[get_user_service] = override_get_user_service

    payload = {
        "username": "api_tester",
        "email": "api_test@example.com",
        "password": "supersecretpassword",
    }

    response = await client.post("/api/v1/users/", json=payload)

    assert response.status_code == 201
    json_data = response.json()
    assert json_data["username"] == "api_tester"
    assert json_data["email"] == "api_test@example.com"
    assert "id" in json_data
