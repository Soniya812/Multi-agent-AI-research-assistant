import importlib
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from fastapi.testclient import TestClient


class StubOllamaHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        self.rfile.read(length)
        response_body = {
            "message": {
                "content": "# Research Report\n\n"
                "## Introduction\nThis is a research introduction.\n\n"
                "## Key Concepts\n- qubits\n- entanglement\n\n"
                "## Important Points\n- point one\n- point two\n\n"
                "## Conclusion\nThis is the conclusion.\n\n"
                "## References\nNone available yet."
            }
        }

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(bytes(str(response_body).replace("'", '"'), "utf-8"))

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return


def test_writer_endpoint_formats_markdown():
    server = HTTPServer(("127.0.0.1", 0), StubOllamaHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base_url = f"http://127.0.0.1:{server.server_address[1]}"
        os.environ["LLM_PROVIDER"] = "ollama"
        os.environ["LLM_BASE_URL"] = base_url
        os.environ["LLM_MODEL"] = "llama3.2"

        import app.core.config as config_module
        import app.api.routes.writer as writer_router
        import app.main as main_module

        importlib.reload(config_module)
        importlib.reload(writer_router)
        importlib.reload(main_module)

        client = TestClient(main_module.app)
        response = client.post(
            "/writer",
            json={
                "title": "Quantum Computing Report",
                "summary": "A detailed summary.",
                "key_concepts": ["qubits", "superposition"],
                "important_points": ["Challenge A", "Opportunity B"],
                "conclusion": "This field is promising.",
            },
        )

        assert response.status_code == 200
        body = response.json()
        assert "markdown" in body
        assert "# Research Report" in body["markdown"]
        assert "## Conclusion" in body["markdown"]
    finally:
        server.shutdown()
        thread.join(timeout=2)
