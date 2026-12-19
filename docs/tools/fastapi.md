# FastAPI

Official URL: https://fastapi.tiangolo.com/

## Why It Is Used

FastAPI is the main web framework for building the HTTP API. It provides routing, dependency injection, request validation, response models, status codes, and automatic OpenAPI documentation.

## Where It Appears

- `requirements.txt`
- `app/main.py`
- `app/api/router.py`
- `app/modules/users/router.py`
- `app/modules/products/router.py`

## Project Role

FastAPI exposes the users and products APIs under `/api/v1`, serves the Swagger UI at `/docs`, and runs middleware for request logging and metrics.
