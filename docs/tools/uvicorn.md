# Uvicorn

Official URL: https://www.uvicorn.org/

## Why It Is Used

Uvicorn is the ASGI server used to run the FastAPI application inside Docker.

## Where It Appears

- `requirements.txt`
- `Dockerfile`

## Project Role

The Docker container starts the app with:

```bash
uvicorn app.main:app --host 0.0.0.0 --port ${PORT}
```

This makes the FastAPI app available on container port `8000`.
