import pytest
from unittest.mock import AsyncMock, Mock, patch

from langchain_google_genai.chat_models import GoogleAPIError

from app.infra.adapters.langchain import LangChainAdapter
from app.modules.llm.exceptions import LLMProviderUnavailableError
from app.modules.llm.schemas import AskDocumentResponse


@pytest.mark.asyncio
async def test_generate_structured_provider_error():

    settings = Mock()
    settings.http_timeout = 10.0

    with patch(
        "app.infra.adapters.langchain.ChatGoogleGenerativeAI"
    ) as mock_model_class:

        adapter = LangChainAdapter(settings)

        model = mock_model_class.return_value

        structured_model = model.with_structured_output.return_value

        original_error = GoogleAPIError(
            code=503,
            response_json={
                "error": {
                    "message": "Service Unavailable"
                }
            }
        )

        structured_model.ainvoke = AsyncMock(
            side_effect=original_error
        )

        with pytest.raises(LLMProviderUnavailableError) as exc_info:
            await adapter.generate_structured(
                "Explique Kafka",
                AskDocumentResponse
            )

        assert exc_info.value.__cause__ is original_error


@pytest.mark.asyncio
async def test_stream_provider_error():
    settings = Mock()
    settings.http_timeout = 10.0

    with patch(
        "app.infra.adapters.langchain.ChatGoogleGenerativeAI"
    ) as mock_model_class:

        adapter = LangChainAdapter(settings)
        model = mock_model_class.return_value

        original_error = GoogleAPIError(
            code=503,
            response_json={
                "error": {"message": "Service Unavailable"}
            }
        )

        async def fake_stream():
            yield Mock(text="Kafka")
            yield Mock(text=" é uma")
            raise original_error

        model.astream.return_value = fake_stream()

        stream = adapter.stream("Explique Kafka")

        assert await anext(stream) == "Kafka"
        assert await anext(stream) == " é uma"

        with pytest.raises(LLMProviderUnavailableError) as exc_info:
            await anext(stream)

        assert exc_info.value.__cause__ is original_error


def test_adapter_resilience_configuration():
    settings = Mock()
    settings.http_timeout = 10.0

    with patch(
        "app.infra.adapters.langchain.ChatGoogleGenerativeAI"
    ) as mock_model_class:

        LangChainAdapter(settings)

        mock_model_class.assert_called_once()

        kwargs = mock_model_class.call_args.kwargs

        assert kwargs["timeout"] == 10
        assert kwargs["max_retries"] == 3
