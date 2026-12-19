# Docker

Official URL: https://docs.docker.com/

## Why It Is Used

Docker packages the app and its runtime dependencies into containers.

## Where It Appears

- `Dockerfile`
- `.dockerignore`
- `docker-compose.yml`
- `Makefile`

## Project Role

Docker builds the FastAPI app image from `python:3.12-slim`, installs Python dependencies, copies the app and migrations, runs Alembic migrations, and starts Uvicorn.

Application logs are written to stdout, so they are available with `docker logs fastapi-scalable-app`.
