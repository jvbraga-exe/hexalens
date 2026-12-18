from collections.abc import AsyncIterator

from app.modules.llm.schemas import (
    StreamChunk,
    StreamDone,
    StreamError
)

from app.modules.llm.exceptions import LLMProviderTimeoutError, LLMProviderUnavailableError, LLMRateLimitError


async def stream_ndjson(
    chunks: AsyncIterator[str]
) -> AsyncIterator[str]:

    try:
        async for chunk in chunks:
            event = StreamChunk(content=chunk)
            yield event.model_dump_json() + "\n"

    except LLMProviderTimeoutError:
        error = StreamError(
            code="PROVIDER_TIMEOUT",
            message="Tempo limite do provedor excedido.",
            retryable=True
        )

        yield error.model_dump_json() + "\n"

    except LLMProviderUnavailableError:
        error = StreamError(
            code="PROVIDER_UNAVAILABLE",
            message="O provedor de IA está indisponível.",
            retryable=True
        )

        yield error.model_dump_json() + "\n"

    except LLMRateLimitError:
        error = StreamError(
            code="PROVIDER_RATE_LIMIT",
            message="Limite de uso do provedor excedido.",
            retryable=True
        )

        yield error.model_dump_json() + "\n"

    else:
        yield StreamDone().model_dump_json() + "\n"
