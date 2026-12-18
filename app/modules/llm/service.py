from app.modules.llm.prompts import DOCUMENT_QA_PROMPT
from app.modules.llm.ports.port import LLMPort
from app.modules.llm.schemas import AskDocumentResponse
from app.modules.documents.tools import get_document_status
from collections.abc import AsyncIterator

class LLMService:
    def __init__(self, provider: LLMPort):
        self.provider = provider

    async def generate(self, prompt: str) -> str:
      return await self.provider.generate(prompt)


    async def ask_document(self, context: str, question: str) -> AskDocumentResponse:
        prompt = DOCUMENT_QA_PROMPT.format(
        context=context,
        question=question
        )

        return await self.provider.generate_structured(prompt, schema=AskDocumentResponse)


    async def ask_with_tools(self, question: str) -> str:
        return await self.provider.generate_with_tools(
            prompt=question,
            tools=[get_document_status]
        )

    def stream(self, prompt: str) -> AsyncIterator[str]:
        return self.provider.stream(prompt)
