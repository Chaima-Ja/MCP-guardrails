# src/guardian_kernel.py

from flask import Flask, request, jsonify
import redis
import requests
import json

from plugins_policies_referee.app import app as referee_app
from db import core_db, cache_db, rate_limiter
from db.vector_db import add_to_vector_db, search_similar_prompts
from llm.llama_client import query_llama

app = Flask(__name__)

@app.route("/guardian", methods=["POST"])
def handle_prompt():
    data = request.get_json()
    user_id = data.get("user_id")
    prompt = data.get("prompt")

    # Step 1: Rate-limit
    if rate_limiter.is_rate_limited(user_id):
        return jsonify({"error": "Rate limit exceeded"}), 429

    # Step 2: Validate via Policies Referee
    is_malicious = referee_app.test_client().post(
        '/process_prompt',
        json={"prompt": prompt}
    ).get_json()

    if is_malicious['status'] == 'malicious':
        return jsonify({"status": "blocked", "reason": is_malicious['response']}), 403

    # Step 3: Log prompt
    core_db.log_prompt(user_id=user_id, prompt=prompt)

    # Step 4: Search for similar past prompts (optional, helpful for debug or UI)
    similar = search_similar_prompts(user_id, prompt, top_k=3)

    # Step 5: Query LLaMA
    model_response = query_llama(prompt)

    # Step 6: Save response in Cache and VectorDB
    cache_db.save_conversation(user_id, prompt, model_response)
    add_to_vector_db(user_id, prompt, model_response)

    return jsonify({
        "status": "ok",
        "response": model_response,
        "similar_prompts": similar,
        "history": cache_db.get_conversation(user_id)
    })

if __name__ == "__main__":
    app.run(port=5100, debug=True)
