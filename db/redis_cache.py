# db/redis_cache.py
import redis
from config import REDIS_URL

# Simple redis client (used for caching chat history or rate limit)
r = redis.from_url(REDIS_URL, decode_responses=True)

def set_cache(key, value, ex=None):
    r.set(key, value, ex=ex)

def get_cache(key):
    return r.get(key)
