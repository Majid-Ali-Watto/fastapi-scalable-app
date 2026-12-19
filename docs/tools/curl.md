# curl

Official URL: https://curl.se/docs/

## Why It Is Used

curl checks HTTP endpoints from inside containers.

## Where It Appears

- `docker-compose.yml`

## Project Role

The Elasticsearch healthcheck uses curl to call `http://localhost:9200/_cluster/health`. Docker Compose uses that check before starting dependent services such as Logstash and Kibana.
