# ADR 0006 — Agente com ferramenta MCP externa

- **Estado:** Aceito
- **Data:** 2026-12-31

## Por quê

`/tools` usa status fixos de exemplo. Para consultar processos em um servidor MCP, criamos outra rota.

## Decisão

`POST /api/v1/llm/mcp` recebe `question` e devolve `content`. `MCPAgentService` usa `MCPAgentPort`, implementada pelo `LangChainAdapter` que já atende as outras rotas. Em cada chamada, o adaptador conecta um cliente FastMCP a `MCP_URL` com `MCP_SERVICE_TOKEN` e busca as ferramentas do servidor. O agente só recebe `consultar_processo`. Ele usa o mesmo Gemini das outras rotas. `MCP_MODEL_CALL_LIMIT` limita as chamadas ao modelo por execução; o padrão é quatro.

## Efeito

Para `/mcp` funcionar, o servidor precisa estar acessível e oferecer `consultar_processo`. O token fica na configuração da API; a requisição recebe só a pergunta. Se faltar o token ou houver uma falha de conexão que o adaptador reconheça, a API responde HTTP `503` com `MCP_UNAVAILABLE`. Erros conhecidos do Gemini seguem as mesmas respostas das outras rotas. A resposta vem inteira, sem streaming.

## Outras opções

Poderíamos colocar MCP em `LLMPort`, mas as outras rotas não usam essa conexão. Também poderíamos liberar todas as ferramentas do servidor; por enquanto, o agente só pode usar `consultar_processo`.
