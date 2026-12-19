import json
import time
import uuid

import structlog
from fastapi import Request, Response

logger = structlog.get_logger()

MAX_LOG_BODY_SIZE = 10 * 1024
SENSITIVE_FIELDS = {
    "password",
    "token",
    "access_token",
    "refresh_token",
    "secret",
    "api_key",
    "authorization",
    "cookie",
}


def _is_sensitive_field(key: str):
    normalized_key = key.lower()
    return any(field in normalized_key for field in SENSITIVE_FIELDS)


def _redact_sensitive_data(value):
    if isinstance(value, dict):
        return {
            key: "***REDACTED***"
            if _is_sensitive_field(key)
            else _redact_sensitive_data(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_redact_sensitive_data(item) for item in value]
    return value


def _body_for_log(body: bytes, content_type: str | None):
    if not body:
        return None

    if len(body) > MAX_LOG_BODY_SIZE:
        return {
            "logged": False,
            "reason": "body_too_large",
            "size_bytes": len(body),
        }

    if content_type and "application/json" in content_type:
        try:
            return _redact_sensitive_data(json.loads(body.decode("utf-8")))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return {
                "logged": False,
                "reason": "invalid_json_body",
                "size_bytes": len(body),
            }

    if content_type and content_type.startswith("text/"):
        return body.decode("utf-8", errors="replace")

    return {
        "logged": False,
        "reason": "unsupported_content_type",
        "content_type": content_type,
        "size_bytes": len(body),
    }


def _restore_request_body(request: Request, body: bytes):
    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}

    request._receive = receive


async def log_requests_middleware(request: Request, call_next):
    structlog.contextvars.clear_contextvars()

    request_id = str(uuid.uuid4())
    structlog.contextvars.bind_contextvars(
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        client_ip=request.client.host if request.client else "unknown",
    )

    start_time = time.perf_counter()
    request_body = await request.body()
    _restore_request_body(request, request_body)

    logger.info(
        "http_request",
        log_type="REQUEST",
        payload=_body_for_log(request_body, request.headers.get("content-type")),
    )

    try:
        response: Response = await call_next(request)
        duration = time.perf_counter() - start_time
        response_body = b""
        async for chunk in response.body_iterator:
            response_body += chunk if isinstance(chunk, bytes) else chunk.encode()

        logger.info(
            "http_response",
            log_type="RESPONSE",
            status_code=response.status_code,
            duration_ms=round(duration * 1000, 2),
            response=_body_for_log(response_body, response.headers.get("content-type")),
        )
        return Response(
            content=response_body,
            status_code=response.status_code,
            headers=dict(response.headers),
            media_type=response.media_type,
            background=response.background,
        )
    except Exception as exc:
        duration = time.perf_counter() - start_time
        logger.error(
            "http_response_error",
            log_type="RESPONSE",
            error=str(exc),
            duration_ms=round(duration * 1000, 2),
        )
        raise exc
