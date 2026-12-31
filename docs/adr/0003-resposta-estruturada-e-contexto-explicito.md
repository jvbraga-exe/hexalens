# ADR 0003 — Resposta estruturada e contexto explícito

- **Estado:** Aceito
- **Data:** 2026-12-18

## Por quê

O cliente manda um texto e faz uma pergunta sobre ele. Precisamos mostrar quando a resposta não está no texto. Ainda não temos ingestão nem busca de documentos.

## Decisão

`POST /api/v1/llm/ask` recebe `context` e `question`. Pedimos ao modelo que use só esse contexto. A resposta tem `content` e `isFound`, conforme `AskDocumentResponse`.

## Efeito

O cliente escolhe e envia o contexto. A API confere os campos da resposta, mas não verifica se o modelo acertou. O limite de 20.000 caracteres controla o tamanho do texto enviado; não mede tokens nem custo.

## Outras opções

Uma resposta em texto livre não teria `isFound`. Para usar RAG, precisaríamos antes extrair, guardar e buscar documentos.
