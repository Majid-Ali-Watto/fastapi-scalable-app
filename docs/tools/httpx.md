# HTTPX

Official URL: https://www.python-httpx.org/

## Why It Is Used

HTTPX is used to test the FastAPI app through an ASGI test transport.

## Where It Appears

- `requirements.txt`
- `tests/conftest.py`
- `tests/modules/users/test_integration.py`

## Project Role

HTTPX creates async test clients that can call FastAPI endpoints without starting a real network server.
