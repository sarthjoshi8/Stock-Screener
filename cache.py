# utils/cache.py — Redis cache wrapper
# Author: Sarth Hemant Joshi | github.com/SarthJoshi

import os
import json
import redis.asyncio as aioredis

_redis = None


async def init_cache():
    global _redis
    _redis = aioredis.from_url(
        os.getenv("REDIS_URL", "redis://localhost:6379"),
        decode_responses=True,
    )
    print("[Cache] Redis connected")


async def get_cache(key: str):
    try:
        val = await _redis.get(key)
        return json.loads(val) if val else None
    except Exception:
        return None


async def set_cache(key: str, value, ttl: int = 60):
    try:
        await _redis.setex(key, ttl, json.dumps(value))
    except Exception:
        pass


async def get_cached_price(symbol: str):
    return await get_cache(f"live:{symbol.upper()}")


async def set_cached_price(symbol: str, data: dict):
    await set_cache(f"live:{symbol.upper()}", data, ttl=120)
