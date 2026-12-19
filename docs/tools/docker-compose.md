# Docker Compose

Official URL: https://docs.docker.com/compose/

## Why It Is Used

Docker Compose defines and runs the multi-container project stack.

## Where It Appears

- `docker-compose.yml`
- `Makefile`

## Project Role

Docker Compose starts and connects:

- FastAPI app
- PostgreSQL
- Redis
- Elasticsearch
- Logstash
- Kibana
- Prometheus
- Grafana

It also manages ports, healthchecks, service dependencies, and named volumes.

The app does not mount a log file volume. It writes logs to stdout for `docker logs` and sends JSON log lines to Logstash over TCP at `logstash:5000`.
