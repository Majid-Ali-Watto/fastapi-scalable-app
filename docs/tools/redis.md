# Redis

Official URL: https://redis.io/docs/latest/

## Why It Is Used

Redis is used as an in-memory cache for product read operations.

## Where It Appears

- `docker-compose.yml`
- `app/core/redis.py`
- `app/modules/products/services.py`

## Project Role

Redis caches product lists and product details using keys such as:

- `products:list:all`
- `products:list:owner:{owner_id}`
- `products:item:{product_id}`

Product create, update, and delete operations invalidate related cache keys.
