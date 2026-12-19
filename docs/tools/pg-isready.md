# pg_isready

Official URL: https://www.postgresql.org/docs/current/app-pg-isready.html

## Why It Is Used

pg_isready checks whether PostgreSQL is accepting connections.

## Where It Appears

- `docker-compose.yml`

## Project Role

The PostgreSQL service healthcheck runs `pg_isready -U postgres -d fastapi_scalable_app`. Docker Compose waits for this check before starting the FastAPI app container.
