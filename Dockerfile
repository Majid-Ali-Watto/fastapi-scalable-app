FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV APP_ENV=production
ENV LOG_LEVEL=INFO
ENV PORT=8000
ENV DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/fastapi_scalable_app
ENV REDIS_URL=redis://redis:6379/0

WORKDIR /app

RUN groupadd --system app && useradd --system --gid app --home-dir /app app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY --chown=app:app alembic.ini .
COPY --chown=app:app migrations ./migrations
COPY --chown=app:app app ./app
COPY --chown=app:app tests ./tests

USER app

EXPOSE 8000

CMD alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT}
