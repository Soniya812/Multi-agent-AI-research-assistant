import importlib
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from fastapi.testclient import TestClient


class StubOllamaHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        payload = json.loads(body.decode("utf-8"))
        # Basic assertion that payload contains the prompt
        assert "messages" in payload

        response_body = {
            "title": "Research plan: Quantum computing applications",
            "subtasks": [
                {"title": "Define the topic", "description": "Clarify scope and terms."},
                {"title": "Identify key questions", "description": "List 5 research questions."},
                {"title": "Gather sources", "description": "Collect recent papers and articles."},
                {"title": "Analyze information", "description": "Synthesize findings and compare approaches."},
                {"title": "Summarize findings", "description": "Write concise summary and next steps."},
            ],
        }

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response_body).encode("utf-8"))

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return


def test_planner_endpoint_returns_structured_plan():
    server = HTTPServer(("127.0.0.1", 0), StubOllamaHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base_url = f"http://127.0.0.1:{server.server_address[1]}"
        os.environ["LLM_PROVIDER"] = "ollama"
        os.environ["LLM_BASE_URL"] = base_url
        os.environ["LLM_MODEL"] = "llama3.2"

        import app.core.config as config_module
        import app.api.routes.planner as planner_router
        import app.main as main_module

        importlib.reload(config_module)
        importlib.reload(planner_router)
        importlib.reload(main_module)

        client = TestClient(main_module.app)
        response = client.post("/planner", json={"topic": "Quantum computing"})

        assert response.status_code == 200
        body = response.json()
        assert "title" in body
        assert "subtasks" in body
        assert isinstance(body["subtasks"], list)
        assert len(body["subtasks"]) >= 4
    finally:
        server.shutdown()
        thread.join(timeout=2)
