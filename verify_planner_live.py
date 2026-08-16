import os
import sys
import importlib
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

os.environ['LLM_PROVIDER'] = 'ollama'
os.environ['LLM_BASE_URL'] = 'http://127.0.0.1:11434'
os.environ['LLM_MODEL'] = 'llama3.2'

import app.core.config as config_module
import app.api.routes.planner as planner_router
import app.main as main_module

importlib.reload(config_module)
importlib.reload(planner_router)
importlib.reload(main_module)

client = TestClient(main_module.app)
response = client.post('/planner', json={'topic': 'Quantum computing'})
print('STATUS', response.status_code)
print(response.text)
