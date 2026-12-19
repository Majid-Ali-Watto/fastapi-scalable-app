# Elasticsearch

Official URL: https://www.elastic.co/guide/en/elasticsearch/reference/current/

## Why It Is Used

Elasticsearch stores structured application logs so they can be searched and analyzed.

## Where It Appears

- `docker-compose.yml`
- `observability/logstash/pipeline/logstash.conf`
- `RUNNING.md`

## Project Role

Logstash sends parsed FastAPI log events to Elasticsearch indexes named like `fastapi-logs-YYYY.MM.DD`. Kibana then reads from Elasticsearch to provide log search and inspection.

## Local URL

http://127.0.0.1:9200
