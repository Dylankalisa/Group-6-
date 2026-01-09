
from redis import Redis

redis_client = None

def get_redis():
    return redis_client

def connect_redis():
    global redis_client
    redis_client = Redis(host='localhost', port=6379, db=0, decode_responses=True)

def close_redis():
    if redis_client:
        redis_client.close()
