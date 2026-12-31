# ADR 0005 — Ferramentas permitidas e falhas do provedor

- **Estado:** Aceito
- **Data:** 2026-12-18

## Por quê

O modelo pode pedir para rodar uma função. Precisamos limitar quais funções ele usa e dar uma resposta clara quando o Gemini falha.

## Decisão

`ask_with_tools` oferece só `get_document_status`, que hoje usa dados fixos. Antes de rodar a função, o adaptador confere o nome e o ID da chamada. Ele também traduz erros de cota, tempo limite e API para erros da aplicação.

## Efeito

Nessa rota, o modelo só pode usar `get_document_status`. Cota e indisponibilidade retornam HTTP `503`; tempo limite retorna `504`. No streaming, essas falhas aparecem como eventos `error`. Quando houver ferramentas com dados reais, vamos precisar validar argumentos e autorização.

## Outras opções

Rodar qualquer função pedida pelo modelo poderia executar ações inesperadas. Repassar o erro bruto do SDK mostraria detalhes do provedor ao cliente.
