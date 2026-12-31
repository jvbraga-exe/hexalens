# ADR 0004 — Streaming em NDJSON

- **Estado:** Aceito
- **Data:** 2026-12-18

## Por quê

O cliente recebe a resposta aos poucos. Ele precisa saber quando terminou e quando deu erro.

## Decisão

`POST /api/v1/llm/stream` envia um JSON por linha (NDJSON). `chunk` traz texto, `done` indica sucesso e `error` traz código, mensagem e `retryable`.

## Efeito

O cliente pode ler cada linha assim que ela chega. Depois que a resposta começa, o HTTP pode continuar em `200` mesmo se o Gemini falhar. Por isso, o cliente precisa esperar `done` ou `error`. Se a conexão cair antes, a resposta ficou incompleta. Só os erros conhecidos viram eventos `error`.

## Outras opções

Texto puro não separaria fim e erro. SSE também funcionaria; escolhemos NDJSON porque dá para ler uma linha por vez com ferramentas simples.
