# SQLAlchemy

Official URL: https://docs.sqlalchemy.org/en/20/

## Why It Is Used

SQLAlchemy is used for ORM models, async database sessions, relationship loading, and database queries.

## Where It Appears

- `requirements.txt`
- `app/core/database.py`
- `app/modules/users/models.py`
- `app/modules/products/models.py`
- `app/modules/products/associations.py`
- `app/modules/users/repositories.py`
- `app/modules/products/repositories.py`

## Project Role

SQLAlchemy maps Python classes to PostgreSQL tables and keeps database access isolated in repository classes.
