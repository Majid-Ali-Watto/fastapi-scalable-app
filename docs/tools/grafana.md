# Grafana

Official URL: https://grafana.com/docs/grafana/latest/introduction/

## Why It Is Used

Grafana visualizes Prometheus metrics with dashboards.

## Where It Appears

- `docker-compose.yml`
- `observability/grafana/provisioning/datasources/prometheus.yml`
- `observability/grafana/provisioning/dashboards/dashboards.yml`
- `observability/grafana/dashboards/fastapi-overview.json`

## Project Role

Grafana is provisioned with Prometheus as the default data source and includes a starter dashboard for FastAPI request rate and p95 latency.

## Local URL

http://127.0.0.1:3000

Default login:

```text
admin / admin
```
