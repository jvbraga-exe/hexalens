"""Conecta o provedor criado no lifespan ao serviço de LLM."""

from typing import Annotated
from fastapi import Depends, Request
from app.modules.llm.ports.port import LLMPort
from app.modules.llm.service import LLMService



# Fornece o adaptador ativo por meio do contrato LLMPort.
def get_llm_provider(
  request: Request
) -> LLMPort:
    return request.app.state.llm_provider

# Injeta o provider no LLMService
def get_llm_service(
    provider: Annotated[LLMPort, Depends(get_llm_provider)]
) -> LLMService:
     return  LLMService(provider)
