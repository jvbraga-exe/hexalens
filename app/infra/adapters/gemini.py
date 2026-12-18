from google import genai
from app.core.config import Settings
from app.modules.llm.ports.port import LLMPort
from app.modules.llm.ports.port import T
from google.genai import types
from collections.abc import AsyncIterator, Callable

class GeminiAdapter(LLMPort):
    def __init__(self, settings: Settings):
        self.client = genai.Client(
            api_key=settings.gemini_api_key.get_secret_value(),
            http_options=types.HTTPOptions(
                timeout=int(settings.http_timeout * 1000)
            )
        )

        self.model = settings.gemini_model


    async def generate(self, prompt: str) -> str:
        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt
        )

        return response.text or ""


    async def generate_structured(
        self,
        prompt: str,
        schema: type[T]
    ) -> T:

        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_json_schema": schema.model_json_schema()
            }
        )

        if not response.text:
            raise ValueError("O Gemini retornou uma resposta vazia.")

        return schema.model_validate_json(response.text)


    async def generate_with_tools(
        self,
        prompt: str,
        tools: list[Callable]
    ) -> str:

        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=tools
            )
        )

        return response.text or ""

    async def stream(self, prompt: str) -> AsyncIterator[str]:
        response = await self.client.aio.models.generate_content_stream(
            model=self.model,
            contents=prompt
        )

        async for chunk in response:
            if chunk.text:
                yield chunk.text


    async def close(self) -> None:
      try:
          await self.client.aio.aclose()
      finally:
          self.client.close()
