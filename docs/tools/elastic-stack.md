# Elastic Stack

Official URL: https://www.elastic.co/docs

## Included Tools

- Elasticsearch: https://www.elastic.co/guide/en/elasticsearch/reference/current/
- Logstash: https://www.elastic.co/guide/en/logstash/current/
- Kibana: https://www.elastic.co/guide/en/kibana/current/

Project-specific notes:

- [Elasticsearch](elasticsearch.md)
- [Logstash](logstash.md)
- [Kibana](kibana.md)

## Why It Is Used

The Elastic Stack is used for centralized application logging. It is not used for product search or business APIs in this project.

## Where It Appears

- `docker-compose.yml`
- `observability/logstash/pipeline/logstash.conf`
- `RUNNING.md`

## Project Role

The app writes readable structured logs to stdout and sends JSON log lines to Logstash over TCP at `logstash:5000`. Logstash parses those JSON lines and sends them to Elasticsearch indexes named like `fastapi-logs-YYYY.MM.DD`. Kibana provides the UI for searching and analyzing those logs.

## Local URLs

- Elasticsearch: http://127.0.0.1:9200
- Logstash monitoring API: http://127.0.0.1:9600
- Kibana: http://127.0.0.1:5601
