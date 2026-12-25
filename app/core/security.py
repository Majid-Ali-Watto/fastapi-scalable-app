import asyncio

from argon2 import PasswordHasher

_hasher = PasswordHasher()


async def hash_password(password: str) -> str:
    # Argon2 is slow on purpose; a thread keeps it from blocking other requests.
    return await asyncio.to_thread(_hasher.hash, password)
