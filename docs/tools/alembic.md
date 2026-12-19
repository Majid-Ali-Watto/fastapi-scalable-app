# Alembic

Official URL: https://alembic.sqlalchemy.org/en/latest/

## Why It Is Used

Alembic manages database schema migrations for SQLAlchemy models.

## Where It Appears

- `requirements.txt`
- `alembic.ini`
- `migrations/`
- `Dockerfile`
- `Makefile`

## Project Role

Alembic creates and applies migration files so PostgreSQL tables stay in sync with the app models. The Docker container runs `alembic upgrade head` before starting Uvicorn.
