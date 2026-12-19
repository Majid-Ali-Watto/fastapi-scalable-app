# Kibana

Official URL: https://www.elastic.co/guide/en/kibana/current/

## Why It Is Used

Kibana provides the browser UI for searching and analyzing logs stored in Elasticsearch.

## Where It Appears

- `docker-compose.yml`
- `RUNNING.md`

## Project Role

Kibana connects to the project Elasticsearch service at `http://elasticsearch:9200`. It is used to create data views and inspect FastAPI logs from indexes such as `fastapi-logs-*`.

Useful filters in Discover:

- `app.log_type: REQUEST`
- `app.log_type: RESPONSE`
- `app.log_type: APPLICATION`

## Local URL

http://127.0.0.1:5601
