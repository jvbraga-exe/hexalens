"""Conecta o provedor criado no lifespan ao serviço de LLM."""

from typing import Annotated
from fastapi import Depends, Request
from app.modules.llm.ports.port import LLMPort
from app.modules.llm.service import LLMService
from fastapi import HTTPException
from app.modules.llm.ports.mcp_port import MCPAgentPort
from app.modules.llm.mcp_service import MCPAgentService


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



# Injeta o provedor do MCP
def get_mcp_provider(request: Request) -> MCPAgentPort:
    provider = request.app.state.llm_provider

    if not isinstance(provider, MCPAgentPort):
        raise HTTPException(
            status_code=503,
            detail="Provedor MCP indisponível."
        )

    return provider


# Injeta o provedor no MCPAgentService
def get_mcp_service(
    provider: Annotated[
        MCPAgentPort, Depends(get_mcp_provider)
    ]
) -> MCPAgentService:
    return MCPAgentService(provider)
