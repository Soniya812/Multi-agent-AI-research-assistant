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
        prompt = payload["messages"][0]["content"]

        if "Create a concise, structured research plan" in prompt:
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
        elif "Provide a detailed research summary" in prompt:
            response_body = {
                "title": "Research: Quantum computing",
                "summary": "A detailed summary of quantum computing applications.",
                "key_concepts": ["qubits", "entanglement", "quantum algorithms"],
                "important_points": ["Noisy hardware challenges", "Speedups for specific problems"],
                "conclusion": "Quantum computing has promising use-cases but significant challenges remain.",
            }
        elif "Generate a Markdown research report" in prompt:
            response_body = {
                "message": {
                    "content": "# Research Report\n\n## Introduction\nThis is a research introduction.\n\n## Key Concepts\n- qubits\n- entanglement\n\n## Important Points\n- point one\n- point two\n\n## Conclusion\nThis is the conclusion.\n\n## References\nNone available yet."
                }
            }
        else:
            response_body = {"message": {"content": "Unknown prompt"}}

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response_body).encode("utf-8"))

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return


def test_workflow_endpoint_chains_agents():
    server = HTTPServer(("127.0.0.1", 0), StubOllamaHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base_url = f"http://127.0.0.1:{server.server_address[1]}"
        os.environ["LLM_PROVIDER"] = "ollama"
        os.environ["LLM_BASE_URL"] = base_url
        os.environ["LLM_MODEL"] = "llama3.2"

        import app.core.config as config_module
        import app.api.routes.workflow as workflow_router
        import app.main as main_module

        importlib.reload(config_module)
        importlib.reload(workflow_router)
        importlib.reload(main_module)

        client = TestClient(main_module.app)
        response = client.post("/workflow", json={"topic": "Quantum computing"})

        assert response.status_code == 200
        body = response.json()
        assert "plan" in body
        assert "research" in body
        assert "markdown" in body
        assert body["plan"]["title"].startswith("Research plan")
        assert body["research"]["title"] == "Research: Quantum computing"
        assert "# Research Report" in body["markdown"]
    finally:
        server.shutdown()
        thread.join(timeout=2)
