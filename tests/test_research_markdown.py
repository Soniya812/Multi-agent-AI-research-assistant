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
        assert "messages" in payload

        # The LLM returns a text message that includes explanation plus a
        # markdown-wrapped JSON code fence.
        content = (
            "Here is the research summary:\n\n"
            "```json\n"
            "{\n"
            "  \"title\": \"Research: Quantum computing\",\n"
            "  \"summary\": \"A detailed summary of quantum computing applications.\",\n"
            "  \"key_concepts\": [\"qubits\", \"entanglement\", \"quantum algorithms\"],\n"
            "  \"important_points\": [\"Noisy hardware challenges\", \"Speedups for specific problems\"],\n"
            "  \"conclusion\": \"Quantum computing has promising use-cases but significant challenges remain.\"\n"
            "}\n"
            "```\n"
        )

        response_body = {"message": {"content": content}}

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response_body).encode("utf-8"))

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return


def test_research_markdown_json_parsing():
    server = HTTPServer(("127.0.0.1", 0), StubOllamaHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base_url = f"http://127.0.0.1:{server.server_address[1]}"
        os.environ["LLM_PROVIDER"] = "ollama"
        os.environ["LLM_BASE_URL"] = base_url
        os.environ["LLM_MODEL"] = "llama3.2"

        import app.core.config as config_module
        import app.api.routes.research as research_router
        import app.main as main_module

        importlib.reload(config_module)
        importlib.reload(research_router)
        importlib.reload(main_module)

        client = TestClient(main_module.app)
        response = client.post("/research", json={"topic": "Quantum computing"})

        assert response.status_code == 200
        body = response.json()
        assert body["title"] == "Research: Quantum computing"
        assert isinstance(body["key_concepts"], list)
        assert isinstance(body["important_points"], list)
        assert "conclusion" in body
    finally:
        server.shutdown()
        thread.join(timeout=2)
