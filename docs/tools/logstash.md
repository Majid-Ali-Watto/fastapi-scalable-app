# Logstash

Official URL: https://www.elastic.co/guide/en/logstash/current/

## Why It Is Used

Logstash collects, parses, and forwards application log events.

## Where It Appears

- `docker-compose.yml`
- `observability/logstash/pipeline/logstash.conf`
- `RUNNING.md`

## Project Role

Logstash listens for app JSON log lines over TCP on port `5000`, enriches events with project metadata, and forwards them to Elasticsearch.

The Python logger writes readable structured logs to stdout for `docker logs` and sends JSON-only copies to Logstash. Request logs use `log_type: REQUEST`, response logs use `log_type: RESPONSE`, and service/internal logs use `log_type: APPLICATION`.

## Local URL

http://127.0.0.1:9600

## TCP Input

Logstash accepts app logs on:

```text
logstash:5000
```
