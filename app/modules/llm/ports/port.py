from abc import ABC, abstractmethod
from typing import TypeVar
from pydantic import BaseModel
from collections.abc import Callable
from collections.abc import AsyncIterator

T = TypeVar("T", bound=BaseModel)

class LLMPort(ABC):
    @abstractmethod
    async def generate(self, prompt: str) -> str :
        pass

    @abstractmethod
    async def generate_structured(
        self,
        prompt: str,
        schema: type[T],
    ) -> T:
        pass


    @abstractmethod
    async def generate_with_tools(
        self,
        prompt: str,
        tools: list[Callable]
    ) -> str:
        pass


    @abstractmethod
    def stream(self, prompt: str) -> AsyncIterator[str]:
        pass
