"""Teste manual da integração direta com o SDK do Gemini.

Execute na raiz do projeto: python -m examples.gemini_smoke
Esta chamada usa a API real e pode consumir sua cota.
"""

import asyncio

from app.core.config import get_settings
from app.infra.adapters.gemini import GeminiAdapter


async def main() -> None:
    adapter = GeminiAdapter(get_settings())
    try:
        answer = await adapter.generate("Explique o que é Kafka em uma frase.")
        print(answer)
    finally:
        await adapter.close()


if __name__ == "__main__":
    asyncio.run(main())
