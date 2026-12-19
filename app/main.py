from fastapi import FastAPI

from app.api.middleware import log_requests_middleware
from app.api.router import api_router
from app.core.config import settings
from app.core.database import engine
from app.core.logger import setup_logging
from app.core.metrics import metrics_endpoint, metrics_middleware
from app.core.redis import close_redis, connect_redis

setup_logging()


async def lifespan(app: FastAPI):
    await connect_redis()
    yield
    await close_redis()
    await engine.dispose()


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)
app.middleware("http")(metrics_middleware)
app.middleware("http")(log_requests_middleware)
app.include_router(api_router)
app.add_api_route("/metrics", metrics_endpoint, methods=["GET"], include_in_schema=False)
