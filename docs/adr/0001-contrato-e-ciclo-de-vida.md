# ADR 0001 — Contrato de LLM e ciclo de vida

- **Estado:** Aceito
- **Data:** 2026-12-18

## Contexto

As rotas precisam de geração simples, resposta estruturada, uso de ferramentas e streaming. Acoplar o serviço ao cliente concreto do Gemini dificultaria testes e a troca da integração. Criar um cliente a cada requisição também dispersaria a responsabilidade por seu encerramento.

## Decisão

`LLMPort` define as quatro operações assíncronas necessárias ao serviço. `LLMService` depende desse contrato; as rotas obtêm o serviço pela injeção de dependências do FastAPI. O `lifespan` cria um único adaptador ativo por processo, armazena-o em `app.state.llm_provider` e o fecha ao encerrar a aplicação.

## Consequências

- Testes substituem o provedor sem chamar a API externa.
- A integração concreta pode mudar sem alterar a lógica das rotas ou do serviço, desde que implemente o contrato.
- O estado em `app.state` é local a cada processo; múltiplos workers criam seus próprios clientes.
- O contrato modela as necessidades atuais da aplicação, não todos os recursos de um SDK de LLM.

## Alternativas consideradas

- Instanciar o cliente diretamente em cada rota: menos componentes, mas duplicaria configuração e impediria isolamento simples nos testes.
- Criar o cliente em cada requisição: ciclo de vida explícito por chamada, porém com custo e gestão repetidos.
