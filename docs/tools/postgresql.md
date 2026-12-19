# PostgreSQL

Official URL: https://www.postgresql.org/docs/

## Why It Is Used

PostgreSQL is the primary relational database for persistent application data.

## Where It Appears

- `docker-compose.yml`
- `app/core/database.py`
- `migrations/`

## Project Role

PostgreSQL stores users, products, and the many-to-many `user_products` relationship table. It is exposed on host port `5432` so external tools such as DBeaver can connect during development.
