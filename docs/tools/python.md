# Python

Official URL: https://docs.python.org/3.12/

## Why It Is Used

Python is the application language for this FastAPI service. The Docker image uses `python:3.12-slim`, and all app modules, tests, migrations, and configuration code are written in Python.

## Where It Appears

- `Dockerfile`
- `app/`
- `tests/`
- `migrations/`

## Project Role

Python provides the runtime for the API server, async application code, database access, Redis caching, request logging, metrics, and tests.
