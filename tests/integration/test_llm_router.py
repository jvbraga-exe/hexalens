import json
import pytest
from unittest.mock import AsyncMock
from fastapi.testclient import TestClient

from app.modules.documents.tools import get_document_status
from app.modules.llm.schemas import AskDocumentResponse
from main import app
from app.dependencies import get_llm_provider
from app.modules.llm.ports.port import LLMPort

from app.modules.llm.exceptions import LLMProviderUnavailableError, LLMRateLimitError, LLMProviderTimeoutError


@pytest.fixture
def mock_provider():
    return AsyncMock(spec_set=LLMPort)


@pytest.fixture
def test_client(mock_provider):
    app.dependency_overrides[get_llm_provider] = lambda: mock_provider
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_ask_document_success_not_found(test_client, mock_provider):
    response = test_client.post(
        "/api/v1/llm/stream",
        json={"prompt": ""}
    )

    assert response.status_code == 422
    mock_provider.stream.assert_not_called()


def test_ask_document_success_with_metadata(test_client, mock_provider):
    expected = AskDocumentResponse(
        content="Uma plataforma de eventos",
        isFound=True
    )

    mock_provider.generate_structured.return_value = expected

    response = test_client.post(
        '/api/v1/llm/ask',
        json={
            "context": "Kafka é uma plataforma de eventos.",
            "question": "O que é Kafka?"
        }
    )


    assert response.status_code == 200
    assert response.json() == expected.model_dump()

    mock_provider.generate_structured.assert_awaited_once()


def test_ask_with_tools_success(test_client,mock_provider):
    expected = "Processado"

    mock_provider.generate_with_tools.return_value = expected

    response = test_client.post(
        '/api/v1/llm/tools',
        json={"question": "Qual o status do documento?"}
    )

    assert response.status_code == 200
    assert response.json() == {"content": expected}

    mock_provider.generate_with_tools.assert_awaited_once_with(
    prompt="Qual o status do documento?",
    tools=[get_document_status]
)

def test_stream_success(test_client, mock_provider):
    prompt = 'Explique Kafka de forma curta'

    async def fake_stream():
        yield "Kafka"
        yield " é"
        yield " uma plataforma"
        yield " de mensageria"


    mock_provider.stream.return_value = fake_stream()

    response = test_client.post(
        '/api/v1/llm/stream',
        json={"prompt": prompt}
    )

    assert response.status_code == 200


    assert response.headers["content-type"].startswith(
            "application/x-ndjson"
    )

    events = []

    for line in response.text.splitlines():
        event = json.loads(line)
        events.append(event)


    assert events == [
        {"type": "chunk", "content": "Kafka"},
        {"type": "chunk", "content": " é"},
        {"type": "chunk", "content": " uma plataforma"},
        {"type": "chunk", "content": " de mensageria"},
        {"type": "done", "success": True}
    ]

    mock_provider.stream.assert_called_once_with(prompt)


def test_ask_document_provider_unavailable(
    test_client, mock_provider
):
    mock_provider.generate_structured.side_effect = (
        LLMProviderUnavailableError("Falha interna simulada")
    )

    response = test_client.post(
        "/api/v1/llm/ask",
        json={
            "context": "Kafka é uma plataforma de eventos.",
            "question": "O que é Kafka?"
        }
    )

    assert response.status_code == 503

    assert response.json() == {
        "detail": "O provedor de IA está indisponível."
    }

    mock_provider.generate_structured.assert_awaited_once()


def test_stream_provider_error(test_client, mock_provider):

    async def fake_stream():
        yield "Kafka"
        yield " é uma"

        raise LLMProviderUnavailableError(
            "Falha interna simulada"
        )

    mock_provider.stream.return_value = fake_stream()

    response = test_client.post(
        "/api/v1/llm/stream",
        json={"prompt": "Explique Kafka"}
    )

    assert response.status_code == 200

    events = []

    for line in response.text.splitlines():
        events.append(json.loads(line))

    assert events == [
        {"type": "chunk", "content": "Kafka"},
        {"type": "chunk", "content": " é uma"},
        {
            "type": "error",
            "code": "PROVIDER_UNAVAILABLE",
            "message": "O provedor de IA está indisponível.",
            "retryable": True
        }
    ]

def test_stream_timeout(test_client, mock_provider):

    async def fake_stream():
        yield "Kafka"
        raise LLMProviderTimeoutError("Timeout simulado")

    mock_provider.stream.return_value = fake_stream()

    response = test_client.post(
        "/api/v1/llm/stream",
        json={"prompt": "Explique Kafka"}
    )

    assert response.status_code == 200

    events = []

    for line in response.text.splitlines():
        events.append(json.loads(line))

    assert events == [
        {"type": "chunk", "content": "Kafka"},
        {
            "type": "error",
            "code": "PROVIDER_TIMEOUT",
            "message": "Tempo limite do provedor excedido.",
            "retryable": True
        }
    ]

def test_ask_document_timeout(test_client, mock_provider):

    mock_provider.generate_structured.side_effect = (
        LLMProviderTimeoutError("Timeout simulado")
    )

    response = test_client.post(
        "/api/v1/llm/ask",
        json={
            "context": "Kafka é uma plataforma de eventos.",
            "question": "O que é Kafka?"
        }
    )

    assert response.status_code == 504

    assert response.json() == {
        "detail": "Tempo limite do provedor excedido."
    }

    mock_provider.generate_structured.assert_awaited_once()


def test_ask_document_rate_limit(test_client, mock_provider):

    mock_provider.generate_structured.side_effect = (
        LLMRateLimitError("Cota excedida")
    )

    response = test_client.post(
        "/api/v1/llm/ask",
        json={
            "context": "Kafka é uma plataforma de eventos.",
            "question": "O que é Kafka?"
        }
    )

    assert response.status_code == 503

    assert response.json() == {
        "code": "PROVIDER_RATE_LIMIT",
        "detail": "Limite de uso do provedor excedido."
    }

    mock_provider.generate_structured.assert_awaited_once()


def test_stream_rate_limit(test_client, mock_provider):

    async def fake_stream():
        yield "Kafka"
        raise LLMRateLimitError("Cota excedida")

    mock_provider.stream.return_value = fake_stream()

    response = test_client.post(
        "/api/v1/llm/stream",
        json={"prompt": "Explique Kafka"}
    )

    assert response.status_code == 200

    events = []

    for line in response.text.splitlines():
        events.append(json.loads(line))

    assert events == [
        {"type": "chunk", "content": "Kafka"},
        {
            "type": "error",
            "code": "PROVIDER_RATE_LIMIT",
            "message": "Limite de uso do provedor excedido.",
            "retryable": True
        }
    ]
