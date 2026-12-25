# fastapi-scalable-app

A modular FastAPI starter with async SQLAlchemy, PostgreSQL, Redis caching, Alembic migrations, and a full observability stack (Prometheus, Grafana and ELK). It all runs with Docker Compose, so you don't need Python or a database installed.

It has two small example modules, `users` and `products`, that show how the layers fit together. Use it to learn the structure or to start a new service. It is not production-ready yet: see [Known issues](#known-issues).

## What it shows

- **Feature modules.** Each feature owns its router, service, repository, schemas and models, so adding one doesn't touch the others.
- **Clear layers.** Routers handle HTTP, services hold the rules, and repositories hold the SQL. Dependencies are injected, so services are tested without a database.
- **One transaction per request.** `get_db` commits when the request succeeds and rolls back when it fails.
- **Read caching with targeted invalidation.** Product reads are cached in Redis for 5 minutes. A write clears only that product, the full list and the lists of its previous and new owners.
- **Traceable logs.** Every log line of a request carries the same `request_id`. Passwords, tokens and other secrets are redacted from logged JSON bodies.
- **Metrics per route.** Requests are counted and timed by route template, such as `/products/{product_id}`, so one endpoint is one series.

## Architecture

```mermaid
flowchart LR
    C[Client] --> M[Middleware<br/>logs + metrics] --> R[Router] --> S[Service] --> D[Repository] --> P[(PostgreSQL)]
    S <--> K[(Redis)]
    M -. JSON logs .-> L[Logstash] --> E[(Elasticsearch)] --> B[Kibana]
    PR[Prometheus] -. scrapes /metrics .-> M
    PR --> G[Grafana]
```

```
app/
├── main.py            app, lifespan and middleware
├── api/               router registration, request logging
├── core/              config, database, Redis, logging, metrics
└── modules/
    ├── users/         router, service, repository, schemas, model
    └── products/      the same, plus the many-to-many owners table
migrations/            Alembic
observability/         Prometheus, Grafana and Logstash config
tests/
```

## Quick start

You need Docker with the Compose plugin. The full stack includes Elasticsearch, so allow a few GB of memory.

```bash
git clone https://github.com/Majid-Ali-Watto/fastapi-scalable-app.git
cd fastapi-scalable-app
make up      # build and start everything; migrations run on startup
make test    # run the tests in a container
make down    # stop, keeping the data
```

| Service | URL |
|---|---|
| API docs (Swagger) | http://127.0.0.1:8000/docs |
| Metrics | http://127.0.0.1:8000/metrics |
| Grafana (`admin` / `admin`) | http://127.0.0.1:3000 |
| Prometheus | http://127.0.0.1:9090 |
| Kibana | http://127.0.0.1:5601 |

The credentials in `docker-compose.yml` are for local use only. `make help` lists every command, and [RUNNING.md](RUNNING.md) covers them in detail.

## API

All routes are under `/api/v1`.

| Method | Path | Does |
|---|---|---|
| `GET`, `POST` | `/users/` | list, create |
| `GET`, `PUT`, `DELETE` | `/users/{user_id}` | read, update, delete |
| `GET` | `/users/{user_id}/products` | a user's products |
| `GET`, `POST` | `/products/` | list (optionally `?owner_id=1`), create |
| `GET`, `PUT`, `DELETE` | `/products/{product_id}` | read, update, delete |
| `GET` | `/products/{product_id}/owners` | a product's owners |

## Adding a module

1. Create `app/modules/<name>/` with a model, schemas, repository, service and router.
2. Register the router in `app/api/router.py`, and import the model in `migrations/env.py`.
3. Run `make revision MSG="add <name>"`, review the generated file, then `make migrate`.

## Known issues

- **Passwords are not hashed.** They are stored with a placeholder prefix. Add a real hash such as Argon2 before storing any real password.
- **Requests with a body return a 500**, although the data is saved. The logging middleware replays the request body in a way the pinned Starlette version rejects. One test fails for the same reason.
- **Deleting a product's only owner** makes that product, and lists that include it, return a 500, because a response needs at least one owner.
- There is no authentication, pagination or CI yet.

## More

[Notes on each tool used](docs/tools/README.md) · [MIT license](LICENSE)
