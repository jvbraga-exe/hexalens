# ADR 0002 — LangChain como adaptador ativo

- **Estado:** Aceito
- **Data:** 2026-12-18

## Contexto

O projeto explora formatos estruturados, chamadas de ferramentas e streaming. Há duas implementações de `LLMPort`: uma com `langchain-google-genai` e outra com o SDK `google-genai`.

## Decisão

O `lifespan` usa `LangChainAdapter` em produção local. Ele concentra as chamadas ao modelo, usa a saída estruturada de LangChain, faz o ciclo de ferramenta e traduz erros conhecidos. `GeminiAdapter` fica como implementação alternativa e exemplo de integração direta; não é selecionável por variável de ambiente nem usado pelas rotas atualmente.

## Consequências

- O serviço fica independente da biblioteca escolhida para falar com o Gemini.
- O adaptador ativo usa `HTTP_TIMEOUT` e até três tentativas para chamadas ao provedor.
- A dependência de LangChain aumenta a superfície de manutenção e a diferença entre adaptadores: o SDK direto ainda não implementa a mesma tradução de erros.
- Trocar o adaptador ativo exige alterar a composição no `lifespan` e validar o comportamento dos endpoints.

## Alternativas consideradas

- Usar apenas o SDK direto: menos dependências, mas exigiria implementar e manter os mesmos fluxos de ferramentas e erros.
- Seleção dinâmica de adaptador por configuração: prematura enquanto há somente um provedor ativo e nenhuma necessidade operacional de alternância.
