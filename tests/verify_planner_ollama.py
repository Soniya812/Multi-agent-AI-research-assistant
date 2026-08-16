import os
import importlib
from fastapi.testclient import TestClient
import app.core.config as config_module
import app.api.routes.planner as planner_router
import app.main as main_module

os.environ['LLM_PROVIDER'] = 'ollama'
os.environ['LLM_BASE_URL'] = 'http://127.0.0.1:11434'
os.environ['LLM_MODEL'] = 'llama3.2'

importlib.reload(config_module)
importlib.reload(planner_router)
importlib.reload(main_module)

client = TestClient(main_module.app)
response = client.post('/planner', json={'topic': 'Quantum computing'})
print(response.status_code)
print(response.text)
