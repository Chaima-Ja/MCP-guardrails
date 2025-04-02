from pymongo import MongoClient
import datetime

client = MongoClient("mongodb://localhost:27017/")
db = client.guardian_system
prompts_collection = db.prompts

def log_prompt(user_id, prompt):
    entry = {
        "user_id": user_id,
        "prompt": prompt,
        "timestamp": datetime.datetime.utcnow()
    }
    prompts_collection.insert_one(entry)


def get_user_prompts(user_id, limit=10):
    return list(prompts_collection.find({"user_id": user_id}).sort("timestamp", -1).limit(limit))

