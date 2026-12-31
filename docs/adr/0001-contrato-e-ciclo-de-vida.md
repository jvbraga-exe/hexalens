# ADR 0001 — Contrato de LLM e ciclo de vida

- **Estado:** Aceito
- **Data:** 2026-12-18

## Por quê

As rotas pedem coisas diferentes ao Gemini: texto, resposta estruturada, ferramentas e streaming. Queremos testar o serviço sem depender do cliente do Gemini.

## Decisão

`LLMPort` reúne essas quatro operações. As rotas recebem `LLMService` pelo FastAPI, e o serviço chama o adaptador por essa porta. O `lifespan` cria um adaptador por processo e o fecha quando a API encerra.

## Efeito

Nos testes, colocamos um mock no lugar do adaptador. Se trocarmos a integração com o Gemini, o serviço continua igual. Cada processo mantém seu próprio cliente.

## Outras opções

Criar o cliente dentro das rotas ou a cada requisição repetiria a configuração e o código de encerramento.
