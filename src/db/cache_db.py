import redis
import json

r = redis.Redis(host='localhost', port=6379, db=1)

CACHE_KEY_TEMPLATE = "conversation:{user_id}"


def save_conversation(user_id, prompt, response):
    key = CACHE_KEY_TEMPLATE.format(user_id=user_id)
    entry = json.dumps({"prompt": prompt, "response": response})
    r.lpush(key, entry)
    r.ltrim(key, 0, 9)  # Keep only last 10 messages


def get_conversation(user_id):
    key = CACHE_KEY_TEMPLATE.format(user_id=user_id)
    entries = r.lrange(key, 0, -1)
    return [json.loads(entry) for entry in entries]

