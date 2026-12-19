# asyncpg

Official URL: https://magicstack.github.io/asyncpg/current/

## Why It Is Used

asyncpg is the PostgreSQL async driver used by SQLAlchemy.

## Where It Appears

- `requirements.txt`
- `DATABASE_URL` values using `postgresql+asyncpg://`

## Project Role

The project uses async SQLAlchemy sessions, so the PostgreSQL driver also needs to support asyncio. asyncpg provides that database connection layer.
