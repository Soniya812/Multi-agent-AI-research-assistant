import os
import httpx
import json

os.environ['LLM_PROVIDER'] = 'ollama'
base = 'http://127.0.0.1:11434'
endpoint = f"{base}/api/chat"

payload = {
    'model': 'llama3.2',
    'messages': [{ 'role': 'user', 'content': 'Create a concise JSON research plan for "Quantum computing" with 5 subtasks.' }],
    'stream': False,
}

try:
    r = httpx.post(endpoint, json=payload, timeout=180.0)
    print('STATUS', r.status_code)
    try:
        print(r.json())
    except Exception:
        print(r.text)
except Exception as e:
    print('ERROR', repr(e))
