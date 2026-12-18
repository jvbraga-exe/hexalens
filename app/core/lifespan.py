from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import get_settings
from app.infra.adapters.langchain import LangChainAdapter


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    provider = LangChainAdapter(settings)

    try:
        app.state.llm_provider = provider
        yield
    finally:
        await provider.close()
