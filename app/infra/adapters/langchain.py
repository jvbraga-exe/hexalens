from typing import Callable

from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import Settings
from app.modules.llm.ports.port import LLMPort, T
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage
from collections.abc import AsyncIterator

from langchain_google_genai.chat_models import GoogleAPIError
from app.modules.llm.exceptions import LLMProviderUnavailableError
from app.infra.adapters.decorators import handle_google_errors, handle_google_stream_errors, handle_mcp_errors
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter
from app.modules.llm.ports.mcp_port import MCPAgentPort
from langchain.agents.middleware import ModelCallLimitMiddleware
from fastmcp import Client as FastMCPClient
from app.modules.llm.exceptions import MCPServerUnavailableError

class LangChainAdapter(LLMPort, MCPAgentPort):

    def __init__(self, settings: Settings):
        self.model = ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            api_key=settings.gemini_api_key.get_secret_value(),
            vertexai=False,
            timeout=settings.http_timeout,
            max_retries=3,
        )
        self.mcp_url = settings.mcp_url
        self.mcp_model_call_limit = settings.mcp_model_call_limit
        self.mcp_service_token = settings.mcp_service_token


    @handle_google_errors
    async def generate(self, prompt: str) -> str:
        response = await self.model.ainvoke(prompt)
        return response.text

    @handle_google_errors
    async def generate_structured(
        self,
        prompt: str,
        schema: type[T]
    ) -> T:

        structured_model = self.model.with_structured_output(
            schema,
            method="json_schema"
        )

        response = await structured_model.ainvoke(prompt)
        return schema.model_validate(response)

    @handle_google_errors
    async def generate_with_tools(
        self,
        prompt: str,
        tools: list[Callable]
    ) -> str:

        model_with_tools = self.model.bind_tools(tools)

        # Histórico desta execução
        messages: list[BaseMessage] = [
            HumanMessage(content=prompt)
        ]

        response = await model_with_tools.ainvoke(prompt)

        if not response.tool_calls:
              return response.text

        # Preserva a solicitação original do Gemini
        messages.append(response)


        available_tools = {
            tool.__name__: tool for tool in tools
        }

        for call in response.tool_calls:
            name = call["name"]
            args = call["args"]
            call_id = call["id"]

            if name not in available_tools:
                raise ValueError(f"Ferramenta não permitida: {name}")


            if not call_id:
                raise ValueError("Tool call sem ID.")

            selected_tool = available_tools[name]

            result = selected_tool(**args)

              # Registra o resultado da execução
            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=call_id
                )
            )

        # Segunda chamada, agora com os resultados
        final_response = await model_with_tools.ainvoke(messages)

        return final_response.text

    @handle_google_stream_errors
    async def stream(self, prompt: str) -> AsyncIterator[str]:
        async for chunk in self.model.astream(prompt):
            if chunk.text:
                yield chunk.text

    async def close(self) -> None:
         await self.model.aclose()

    @handle_mcp_errors
    @handle_google_errors
    async def generate_with_mcp(self, prompt: str) -> str:
        if self.mcp_service_token is None:
            raise MCPServerUnavailableError(
                "Credencial MCP não configurada."
            )

        client = FastMCPClient(
            self.mcp_url,
            auth=self.mcp_service_token.get_secret_value()
        )

        async with MCPAdapter(client) as adapter:

            if self.mcp_service_token is None:
                    raise MCPServerUnavailableError(
                        "Credencial MCP não configurada."
                    )


            tools = await adapter.list_tools()

            allowed_tools = [
                tool for tool in tools
                if tool.name == "consultar_processo"
            ]

            agent = create_agent(
                self.model,
                tools=allowed_tools,
                    middleware=[
                ModelCallLimitMiddleware(
                    run_limit=self.mcp_model_call_limit,
                    exit_behavior="end"
                )
            ]
            )

            result = await agent.ainvoke({
                    "messages": [HumanMessage(content=prompt)]
                })

            for message in result["messages"]:
                if isinstance(message, ToolMessage):
                    print("Ferramenta:", message.name)
                    print("Resultado:", message.content)



            return result["messages"][-1].text
