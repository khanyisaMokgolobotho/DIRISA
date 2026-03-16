from fastapi.testclient import TestClient

from app.dependencies import get_chat_service
from app.main import create_app
from app.services.providers.llm import LLMConnectionError


def test_healthcheck(client) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ingestion_endpoint(client) -> None:
    response = client.post("/api/ingestion/wiki", json={"start_url": "https://example.com/wiki"})

    assert response.status_code == 200
    assert response.json()["documents"] == 2
    assert response.json()["chunks"] > 0


def test_chat_endpoint(client) -> None:
    response = client.post(
        "/api/chat",
        json={"question": "How do I request DIRISA storage?", "top_k": 2},
    )

    body = response.json()

    assert response.status_code == 200
    assert "Stub answer based on prompt" in body["answer"]
    assert "DIRISA Storage Guide" in body["sources"]
    assert "application form" in body["context"]


def test_chat_endpoint_returns_503_when_ollama_is_unavailable() -> None:
    class BrokenChatService:
        async def ask(self, question: str, top_k: int):
            raise LLMConnectionError("Could not reach Ollama at http://localhost:11434.")

    app = create_app()
    app.dependency_overrides[get_chat_service] = lambda: BrokenChatService()

    with TestClient(app) as client:
        response = client.post(
            "/api/chat",
            json={"question":"How do I request DIRISA storage?","top_k":3},
        )

    assert response.status_code == 503
    assert "Could not reach Ollama" in response.json()["detail"]
