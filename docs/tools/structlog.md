# structlog

Official URL: https://www.structlog.org/en/stable/

## Why It Is Used

structlog provides structured logging with consistent JSON objects and request context.

## Where It Appears

- `requirements.txt`
- `app/core/logger.py`
- `app/api/middleware.py`
- `app/core/database.py`
- `app/core/redis.py`
- `app/modules/users/services.py`
- `app/modules/products/services.py`

## Project Role

structlog records readable log headings plus JSON payloads. Request logs include `REQUEST` and `RESPONSE` markers, endpoint path, request payload, response body, status code, duration, and request ID.

Service and internal application logs use `log_type: APPLICATION`, so `logger.info`, `logger.warning`, and `logger.exception` calls outside the request/response middleware can be found separately in Kibana.

The logger writes readable logs to stdout and, when `LOG_TO_LOGSTASH=true`, sends JSON log lines directly to Logstash over TCP using `LOGSTASH_HOST` and `LOGSTASH_PORT`.
