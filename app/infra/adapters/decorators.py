from functools import wraps
from langchain_google_genai.chat_models import (
    GoogleAPIError,
    GoogleTimeoutError
)
from app.modules.llm.exceptions import (
    LLMProviderUnavailableError,
    LLMProviderTimeoutError
)

from httpx2 import ConnectError
from app.modules.llm.exceptions import MCPServerUnavailableError


from langchain_google_genai.chat_models import GoogleRateLimitError
from app.modules.llm.exceptions import LLMRateLimitError


def handle_google_errors(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)

        except GoogleRateLimitError as error:
            raise LLMRateLimitError(
                "Limite de requisições do provedor excedido."
            ) from error

        except GoogleTimeoutError as error:
            raise LLMProviderTimeoutError(
                "Tempo limite do provedor excedido."
            ) from error

        except GoogleAPIError as error:
            raise LLMProviderUnavailableError(
                "O provedor de IA está indisponível."
            ) from error

    return wrapper

def handle_google_stream_errors(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            async for chunk in func(*args, **kwargs):
                yield chunk


        except GoogleRateLimitError as error:
            raise LLMRateLimitError(
                "Limite de requisições do provedor excedido."
            ) from error

        except GoogleTimeoutError as error:
            raise LLMProviderTimeoutError(
                "Tempo limite do provedor excedido."
            ) from error

        except GoogleAPIError as error:
            raise LLMProviderUnavailableError(
                "O provedor de IA está indisponível."
            ) from error

    return wrapper

def handle_mcp_errors(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)

        except RuntimeError as exc:
            if isinstance(exc.__cause__, ConnectError):
                raise MCPServerUnavailableError(
                    "Servidor MCP indisponível."
                ) from exc

            raise

    return wrapper