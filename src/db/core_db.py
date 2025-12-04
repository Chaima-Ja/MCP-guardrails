from pymongo import MongoClient
import datetime

client = MongoClient("")
db = client.guardian_system
prompts_collection = db.prompts

def log_prompt(user_id, prompt, blocked=False, reason=None):
    entry = {
        "user_id": user_id,
        "prompt": prompt,
        "blocked": blocked,
        "reason": reason,
        "timestamp": datetime.datetime.utcnow()
    }
    prompts_collection.insert_one(entry)


def log_response(user_id, response, blocked=False, reason=None):
    """Log agent responses"""
    responses_collection = db.responses
    entry = {
        "user_id": user_id,
        "response": response,
        "blocked": blocked,
        "reason": reason,
        "timestamp": datetime.datetime.utcnow()
    }
    responses_collection.insert_one(entry)


def get_user_prompts(user_id, limit=10):
    return list(prompts_collection.find({"user_id": user_id}).sort("timestamp", -1).limit(limit))

