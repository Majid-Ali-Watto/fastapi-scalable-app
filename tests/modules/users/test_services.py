from unittest.mock import AsyncMock, MagicMock

import pytest
from argon2 import PasswordHasher
from fastapi import HTTPException

from app.modules.users.models import User
from app.modules.users.repositories import UserRepository
from app.modules.users.schemas import UserCreate, UserUpdate
from app.modules.users.services import UserService


@pytest.mark.asyncio
async def test_register_user_success():
    mock_repo = MagicMock()
    mock_repo.get_by_email = AsyncMock(return_value=None)
    mock_repo.get_by_username = AsyncMock(return_value=None)
    mock_repo.create = AsyncMock(side_effect=lambda user: user)

    service = UserService(repository=mock_repo)
    payload = UserCreate(
        username="testuser",
        email="test@example.com",
        password="securepassword",
    )

    result = await service.register_user(payload)

    assert result.username == "testuser"
    assert result.email == "test@example.com"
    assert PasswordHasher().verify(result.hashed_password, "securepassword")
    mock_repo.get_by_email.assert_called_once_with("test@example.com")
    mock_repo.get_by_username.assert_called_once_with("testuser")
    mock_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_get_user_by_id_preserves_not_found_exception():
    mock_repo = MagicMock()
    mock_repo.get_by_id = AsyncMock(return_value=None)

    service = UserService(repository=mock_repo)

    with pytest.raises(HTTPException) as exc_info:
        await service.get_user_by_id(123)

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "User not found"


@pytest.mark.asyncio
async def test_register_user_wraps_unexpected_errors():
    mock_repo = MagicMock()
    mock_repo.get_by_email = AsyncMock(side_effect=RuntimeError("database unavailable"))

    service = UserService(repository=mock_repo)
    payload = UserCreate(
        username="testuser",
        email="test@example.com",
        password="securepassword",
    )

    with pytest.raises(HTTPException) as exc_info:
        await service.register_user(payload)

    assert exc_info.value.status_code == 500
    assert exc_info.value.detail == "Internal server error"


@pytest.mark.asyncio
async def test_update_user_hashes_new_password(monkeypatch):
    user = User(id=1, username="testuser", email="test@example.com", hashed_password="old")
    repository = UserRepository(db=AsyncMock())
    monkeypatch.setattr(repository, "get_by_id", AsyncMock(return_value=user))

    await repository.update(1, UserUpdate(password="newpassword"))

    assert PasswordHasher().verify(user.hashed_password, "newpassword")
