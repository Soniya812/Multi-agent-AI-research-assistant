import importlib
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from fastapi.testclient import TestClient


class StubOllamaHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        payload = json.loads(body.decode("utf-8"))
        assert payload["messages"][0]["content"] == "Hello"

        response_body = {
            "message": {"content": "stub response"},
        }
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response_body).encode("utf-8"))

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return


@pytest.fixture()
def stub_ollama_server():
    server = HTTPServer(("127.0.0.1", 0), StubOllamaHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        thread.join(timeout=2)


def test_chat_endpoint_returns_llm_response(stub_ollama_server):
    os.environ["LLM_PROVIDER"] = "ollama"
    os.environ["LLM_BASE_URL"] = stub_ollama_server
    os.environ["LLM_MODEL"] = "stub-model"

    import app.core.config as config_module
    import app.api.routes.chat as chat_router
    import app.main as main_module

    importlib.reload(config_module)
    importlib.reload(chat_router)
    importlib.reload(main_module)

    client = TestClient(main_module.app)
    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 200
    assert response.json()["response"] == "stub response"
    assert response.json()["provider"] == "ollama"
