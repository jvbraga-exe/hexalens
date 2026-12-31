from app.modules.llm.ports.mcp_port import MCPAgentPort


class MCPAgentService:

    def __init__(self, provider: MCPAgentPort):
        self.provider = provider

    async def ask(self, question: str) -> str:
        return await self.provider.generate_with_mcp(question)