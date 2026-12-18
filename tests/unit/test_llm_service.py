import pytest
from unittest.mock import AsyncMock
from app.modules.documents.tools import get_document_status
from app.modules.llm.schemas import AskDocumentResponse
from app.modules.llm.service import LLMService
from app.modules.llm.ports.port import LLMPort

@pytest.fixture
def provider():
    return AsyncMock(spec_set=LLMPort)


@pytest.fixture
def service(provider):
    return LLMService(provider)


@pytest.mark.asyncio
async def test_generate(service, provider):
  # preparo o mock
  provider.generate.return_value = "Resposta gerada"

  # executo
  result = await service.generate("Escreva algo:")

  # asserção
  assert result == "Resposta gerada"

  provider.generate.assert_awaited_once_with("Escreva algo:")


@pytest.mark.asyncio
async def test_ask_document(service, provider):
    context = "Kafka é uma plataforma de eventos."
    question = "O que é Kafka?"

    expected = AskDocumentResponse(
        content="Uma plataforma de eventos.",
        isFound=True
    )

    provider.generate_structured.return_value = expected

    result = await service.ask_document(context, question)

    assert result == expected

    provider.generate_structured.assert_awaited_once()

    args, kwargs = provider.generate_structured.call_args

    assert context in args[0]
    assert question in args[0]
    assert kwargs["schema"] is AskDocumentResponse


@pytest.mark.asyncio
async def test_ask_with_tools(service, provider):
    question = "Qual o status do documento 1?"
    expected = "Documento processado."

    provider.generate_with_tools.return_value = expected

    result = await service.ask_with_tools(question)

    assert result == expected

    provider.generate_with_tools.assert_awaited_once_with(
        prompt=question,
        tools=[get_document_status]
    )


@pytest.mark.asyncio
async def test_stream(service, provider):

    # gerador assincrono de palavras
    async def fake_stream():
        yield "Kafka"
        yield " é uma"
        yield " plataforma de eventos."

    provider.stream.return_value = fake_stream()

    chunks = []

    # vai adicionando cada palalvra a lista
    async for chunk in service.stream("Explique Kafka"):
        chunks.append(chunk)

    assert chunks == [
        "Kafka",
        " é uma",
        " plataforma de eventos."
    ]

    provider.stream.assert_called_once_with("Explique Kafka")
