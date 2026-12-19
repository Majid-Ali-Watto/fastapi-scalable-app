# redis-cli

Official URL: https://redis.io/docs/latest/develop/tools/cli/

## Why It Is Used

redis-cli checks and inspects Redis from the command line.

## Where It Appears

- `docker-compose.yml`

## Project Role

The Redis service healthcheck runs `redis-cli ping`. Docker Compose uses that result to know when Redis is ready for the FastAPI app cache connection.
