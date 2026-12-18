# ADR 0004 — Streaming em NDJSON

- **Estado:** Aceito
- **Data:** 2026-12-18

## Contexto

A geração pode produzir texto incrementalmente. O consumidor precisa identificar trechos, término bem-sucedido e falhas ocorridas depois que a resposta HTTP começou.

## Decisão

`POST /api/v1/llm/stream` usa `StreamingResponse` com `application/x-ndjson`. Cada linha contém um objeto JSON com `type`: `chunk` traz `content`, `done` marca sucesso e `error` traz `code`, `message` e `retryable`. Erros conhecidos são convertidos em evento `error` dentro do fluxo.

## Consequências

- Clientes podem processar cada linha sem esperar a resposta inteira.
- Depois de iniciada a resposta, o status HTTP permanece 200 mesmo quando ocorre um erro do provedor. O cliente deve observar o evento terminal.
- Uma conexão interrompida sem `done` ou `error` indica resultado incompleto.
- O streaming cobre falhas conhecidas do provedor; exceções não mapeadas ainda dependem do comportamento padrão do servidor.

## Alternativas consideradas

- Texto puro em chunks: formato menor, mas não transporta estados de conclusão e erro de forma inequívoca.
- Server-Sent Events: adequado para eventos, mas NDJSON simplifica consumo por ferramentas de linha de comando e processamento de JSON por linha neste protótipo.
