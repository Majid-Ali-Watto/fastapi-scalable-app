# Prometheus

Official URL: https://prometheus.io/docs/introduction/overview/

## Why It Is Used

Prometheus collects and stores application metrics.

## Where It Appears

- `docker-compose.yml`
- `observability/prometheus/prometheus.yml`
- `app/core/metrics.py`

## Project Role

Prometheus scrapes the FastAPI app at `/metrics` and stores request counters and latency histograms.

## Local URL

http://127.0.0.1:9090
