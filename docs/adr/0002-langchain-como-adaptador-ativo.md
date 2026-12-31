# ADR 0002 — LangChain como adaptador ativo

- **Estado:** Aceito
- **Data:** 2026-12-18

## Por quê

O projeto tem dois jeitos de chamar o Gemini: LangChain e o SDK direto. Precisamos escolher um para as rotas.

## Decisão

As rotas usam `LangChainAdapter`. Ele chama o modelo, lida com as ferramentas e traduz erros conhecidos. `GeminiAdapter` mostra como usar o SDK direto, mas nenhuma rota o usa hoje.

## Efeito

O serviço fica sem dependência direta de LangChain. O adaptador ativo usa `HTTP_TIMEOUT` e faz até três tentativas. Para passar a usar o SDK direto, precisamos mudar o `lifespan` e conferir as rotas, pois o tratamento de erros ainda é diferente.

## Outras opções

Usar só o SDK direto exigiria refazer os fluxos de ferramentas e erros. Também não precisamos escolher o adaptador por configuração neste momento.
