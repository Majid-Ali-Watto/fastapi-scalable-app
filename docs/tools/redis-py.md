# redis-py

Official URL: https://github.com/redis/redis-py

## Why It Is Used

redis-py is the Python client library used to communicate with Redis.

## Where It Appears

- `requirements.txt`
- `app/core/redis.py`
- `app/modules/products/services.py`

## Project Role

The project uses `redis.asyncio.Redis` to connect to Redis from async FastAPI code and to run cache operations such as `get`, `setex`, and `delete`.
