import redis
import time

r = redis.Redis(host='localhost', port=6379, db=2)
RATE_LIMIT_SECONDS = 5


def is_rate_limited(user_id):
    key = f"rate_limit:{user_id}"
    last_access = r.get(key)
    now = int(time.time())

    if last_access and now - int(last_access) < RATE_LIMIT_SECONDS:
        return True

    r.set(key, now)
    return False
