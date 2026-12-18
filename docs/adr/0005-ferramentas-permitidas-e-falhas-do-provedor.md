# ADR 0005 — Ferramentas permitidas e falhas do provedor

- **Estado:** Aceito
- **Data:** 2026-12-18

## Contexto

Chamadas de ferramenta permitem ao modelo consultar dados fora do prompt, mas a execução indiscriminada de funções seria perigosa. Erros do Gemini também não devem fazer parte do contrato público da API.

## Decisão

`LLMService.ask_with_tools` entrega ao adaptador somente `get_document_status`. O adaptador vincula essa lista ao modelo, confere o nome e o ID de cada chamada, executa as funções permitidas e devolve os resultados ao modelo para uma resposta final. A ferramenta atual usa uma tabela fixa de demonstração. O adaptador LangChain traduz erros de cota, tempo limite e API para exceções da aplicação; handlers HTTP e o serializador NDJSON traduzem essas exceções para respostas públicas.

## Consequências

- O modelo só pode escolher funções fornecidas pela aplicação nessa operação.
- O texto final pode variar, mas os valores retornados pela ferramenta são fixos.
- Cota e indisponibilidade retornam HTTP 503; tempo limite retorna 504 nas rotas comuns. No streaming, a falha é um evento `error`.
- Validação de argumentos e autorização de usuário ainda precisam ser desenhadas quando forem adicionadas ferramentas com dados reais ou efeitos externos.

## Alternativas consideradas

- Expor qualquer função mencionada pelo modelo: aumentaria o risco de executar ações não previstas.
- Devolver erros brutos do SDK: acoplaria clientes HTTP a detalhes do provedor e poderia expor mensagens internas.
