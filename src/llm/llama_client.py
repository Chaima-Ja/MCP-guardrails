import requests

MODEL_API_URL = "http://localhost:11434/api/generate"

def query_llama(prompt):
    headers = {'Content-Type': 'application/json'}
    payload = {
        'prompt': prompt,
        'stream': False,
    }
    try:
        response = requests.post(MODEL_API_URL, json=payload, headers=headers)
        if response.status_code == 200:
            return response.json().get("response", "")
        else:
            return f"Model error: {response.status_code}"
    except Exception as e:
        return f"Exception: {str(e)}"