from abc import ABC, abstractmethod


class MCPAgentPort(ABC):

    @abstractmethod
    async def generate_with_mcp(self, prompt: str) -> str:
        pass