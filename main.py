from fastapi import FastAPI
from app.core.lifespan import lifespan
from app.modules.llm.router import router as llm_router
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from app.modules.llm.exceptions import LLMProviderUnavailableError
from app.modules.llm.exceptions import LLMProviderTimeoutError
from app.modules.llm.exceptions import LLMRateLimitError
from app.modules.llm.exceptions import MCPServerUnavailableError

app = FastAPI(
    title="HexaLens",
    version="1.0.0",
    lifespan=lifespan
)

@app.exception_handler(LLMProviderUnavailableError)
async def provider_unavailable_handler(
    request: Request,
    exc: LLMProviderUnavailableError
):
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "detail": "O provedor de IA está indisponível."
        }
    )


@app.exception_handler(LLMProviderTimeoutError)
async def provider_timeout_handler(
    request: Request,
    exc: LLMProviderTimeoutError
):
    return JSONResponse(
        status_code=status.HTTP_504_GATEWAY_TIMEOUT,
        content={
            "detail": "Tempo limite do provedor excedido."
        }
    )

@app.exception_handler(LLMRateLimitError)
async def rate_limit_handler(
    request: Request,
    exc: LLMRateLimitError
):
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "code": "PROVIDER_RATE_LIMIT",
            "detail": "Limite de uso do provedor excedido."
        }
    )

@app.exception_handler(MCPServerUnavailableError)
async def mcp_unavailable_handler(
    request: Request,
    exc: MCPServerUnavailableError
):
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "code": "MCP_UNAVAILABLE",
            "detail": "Servidor MCP indisponível."
        }
    )

app.include_router(llm_router, prefix="/api/v1")

@app.get("/health")
def health_check():
    return {"status": "ok"}
