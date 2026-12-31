from typing import Annotated
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.dependencies import get_llm_service
from app.modules.llm.service import LLMService
from app.modules.llm.schemas import AskDocumentRequest, AskDocumentResponse, AskWithToolsRequest, GenerateRequest, GenerateResponse
from app.modules.llm.streaming import stream_ndjson
from app.dependencies import get_mcp_service
from app.modules.llm.mcp_service import MCPAgentService

router = APIRouter(prefix="/llm", tags=["LLM"])

@router.post("/ask", response_model=AskDocumentResponse)
async def ask_document(
    body: AskDocumentRequest,
    service: Annotated[LLMService, Depends(get_llm_service)]
):
    return await service.ask_document(
        body.context,
        body.question
    )


@router.post("/tools", response_model=GenerateResponse)
async def ask_with_tools(
    body: AskWithToolsRequest,
    service: Annotated[LLMService, Depends(get_llm_service)]
):
    content = await service.ask_with_tools(body.question)

    return GenerateResponse(content=content)


@router.post("/stream")
async def stream(
    body: GenerateRequest,
    service: Annotated[LLMService, Depends(get_llm_service)]
):

    chunks = service.stream(body.prompt)


    return StreamingResponse(
        stream_ndjson(chunks),
        media_type="application/x-ndjson"
    )



@router.post("/mcp", response_model=GenerateResponse)
async def ask_with_mcp(
    body: AskWithToolsRequest,
    service: Annotated[
        MCPAgentService, Depends(get_mcp_service)
    ]
):
    content = await service.ask(body.question)

    return GenerateResponse(content=content)