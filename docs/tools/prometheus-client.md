# prometheus-client

Official URL: https://prometheus.github.io/client_python/

Source URL: https://github.com/prometheus/client_python

## Why It Is Used

prometheus-client is the Python instrumentation library used to expose app metrics in Prometheus format.

## Where It Appears

- `requirements.txt`
- `app/core/metrics.py`

## Project Role

The project uses prometheus-client counters and histograms to expose:

- `fastapi_http_requests_total`
- `fastapi_http_request_duration_seconds`

Prometheus scrapes those metrics from `/metrics`.
