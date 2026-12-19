# Starlette

Official URL: https://starlette.dev/

## Why It Is Used

Starlette is the ASGI toolkit underneath FastAPI. The project also imports `Match` from Starlette to label Prometheus metrics with the matched route path instead of raw URLs.

## Where It Appears

- `app/core/metrics.py`

## Project Role

Starlette helps FastAPI handle ASGI routing and request/response behavior. In this project it also helps normalize metric labels so paths like `/api/v1/products/1` can be counted as `/api/v1/products/{product_id}`.
