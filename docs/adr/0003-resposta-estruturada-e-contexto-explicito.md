# ADR 0003 — Resposta estruturada e contexto explícito

- **Estado:** Aceito
- **Data:** 2026-12-18

## Contexto

O caso de uso inicial é responder perguntas sobre um texto fornecido pelo cliente. Uma resposta livre dificulta ao consumidor distinguir uma resposta encontrada no contexto de uma ausência de informação. Ainda não existe pipeline de ingestão ou busca de documentos.

## Decisão

`POST /api/v1/llm/ask` recebe `context` e `question`. O serviço monta um prompt que instrui o modelo a responder somente com base no contexto. O adaptador solicita e valida `AskDocumentResponse`, com `content: str` e `isFound: bool`. Os limites de comprimento são validados no esquema de entrada.

## Consequências

- O contrato HTTP oferece um formato estável para o cliente.
- O cliente é responsável por selecionar e enviar o contexto. Não existe recuperação automática nem citação de fontes.
- A validação garante tipos e campos, mas não verifica se o texto gerado ou `isFound` correspondem ao documento. Isso exige avaliação adicional antes de usos sensíveis.
- O limite de 20.000 caracteres controla o tamanho da entrada, mas não representa uma estimativa de tokens ou de custo.

## Alternativas consideradas

- Resposta em texto livre: mais simples, porém sem sinal estruturado para ausência de resposta.
- Implementar RAG antes do primeiro endpoint: adicionaria armazenamento, extração e busca além do objetivo deste protótipo.
