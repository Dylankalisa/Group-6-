
import time
import logging
from fastapi import Depends, HTTPException
from redis import Redis, RedisError
from models import APIKey
from auth import get_api_key
from redis_client import get_redis

RATE_LIMITS = {
    "Free": {"limit": 100, "window": 3600},
    "Pro": {"limit": 1000, "window": 3600},
}

LUA_SCRIPT = """
local key = KEYS[1]
local current_time = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local limit = tonumber(ARGV[3])

-- Remove old entries
redis.call('ZREMRANGEBYSCORE', key, 0, current_time - window)

-- Get the current count
local count = redis.call('ZCARD', key)

if count >= limit then
    return 1
end

-- Add the new request and set expiry
redis.call('ZADD', key, current_time, current_time)
redis.call('EXPIRE', key, window)

return 0
"""

def rate_limiter(
    db_api_key: APIKey = Depends(get_api_key),
    redis_client: Redis = Depends(get_redis)
):
    try:
        tier = db_api_key.tier
        limits = RATE_LIMITS.get(tier, RATE_LIMITS["Free"])

        key = f"rate_limit:{db_api_key.api_key}"
        current_time = time.time()

        # Register the script if it's not already cached
        if not hasattr(redis_client, "rate_limit_script"):
            redis_client.rate_limit_script = redis_client.register_script(LUA_SCRIPT)

        # Execute the script
        is_rate_limited = redis_client.rate_limit_script(
            keys=[key],
            args=[current_time, limits["window"], limits["limit"]]
        )

        if is_rate_limited:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")

    except RedisError as e:
        logging.warning(f"Redis error: {e}. Failing open.")
        # Fail-open: If Redis is down, allow the request to proceed.
        pass

    return True
