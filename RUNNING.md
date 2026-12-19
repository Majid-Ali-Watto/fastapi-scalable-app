# Running fastapi-scalable-app

This project is Docker-only. You do not need a local Python virtual environment,
local Python package installs, local PostgreSQL, or local Redis.

The Docker stack includes:

- FastAPI app
- PostgreSQL
- Redis
- Elasticsearch, Logstash, and Kibana for logs
- Prometheus for metrics scraping
- Grafana for metrics dashboards

Tool-by-tool notes are available in `docs/tools/README.md`.

## Commands

Show all available shortcuts:

    make help

Build the app image:

    make build

Start everything in the background:

    make up

Start everything in the foreground:

    make run

Stop containers while keeping database/cache volumes:

    make down

Restart the stack:

    make restart

Show container status:

    make ps

Follow app logs:

    make logs

Open a shell in the app container:

    make shell

Run tests inside Docker:

    make test

Run database migrations inside Docker:

    make migrate

Create a migration after changing SQLAlchemy models:

    make revision MSG="describe your schema change"

Show the current database migration:

    make current

Reset PostgreSQL, Redis, and observability volumes:

    make db-reset

Follow ELK, Prometheus, and Grafana logs:

    make observability-logs

Remove containers and volumes:

    make clean

## API

After `make up` or `make run`, open:

    http://127.0.0.1:8000/docs

Prometheus metrics are exposed at:

    http://127.0.0.1:8000/metrics

Prometheus UI:

    http://127.0.0.1:9090

Grafana UI:

    http://127.0.0.1:3000

Default Grafana login:

    admin / admin

Kibana UI:

    http://127.0.0.1:5601

## Services

PostgreSQL runs in Docker with:

    postgresql+asyncpg://postgres:postgres@db:5432/fastapi_scalable_app

Redis runs in Docker with:

    redis://redis:6379/0

The app writes readable structured logs to stdout, so you can inspect them with:

    docker logs fastapi-scalable-app

It also sends JSON log lines to Logstash over TCP:

    app -> logstash:5000

Logstash sends parsed JSON log records to Elasticsearch using indexes like:

    fastapi-logs-YYYY.MM.DD

Elasticsearch runs inside Docker with:

    http://elasticsearch:9200

Kibana connects to Elasticsearch inside Docker.

Prometheus scrapes the app inside Docker with:

    http://app:8000/metrics

Grafana is provisioned with Prometheus as its default data source and includes a
starter FastAPI dashboard.

The app container runs `alembic upgrade head` before starting Uvicorn.

## Module Relationships

Users and products have a many-to-many relationship:

    users.id -> user_products.user_id
    products.id -> user_products.product_id

Create one or more users first:

    POST /api/v1/users/

Update a user:

    PUT /api/v1/users/{user_id}

Delete a user:

    DELETE /api/v1/users/{user_id}

Then create products with those user IDs as `owner_ids`:

    POST /api/v1/products/

Example product payload:

    {
      "name": "Shared laptop",
      "price": 1200,
      "owner_ids": [1, 2]
    }

List all products:

    GET /api/v1/products/

List products owned by a specific user:

    GET /api/v1/products/?owner_id=1

Get products for one user:

    GET /api/v1/users/{user_id}/products

Get owners for one product:

    GET /api/v1/products/{product_id}/owners

Redis caches product reads:

- `GET /api/v1/products/`
- `GET /api/v1/products/?owner_id=...`
- `GET /api/v1/products/{product_id}`

Product create/update/delete operations invalidate the related Redis cache keys.

Elasticsearch is not used by the FastAPI business endpoints. It is part of the
ELK stack only, where Logstash indexes application logs for Kibana.
