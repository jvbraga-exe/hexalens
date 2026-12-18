# HexaLens

API em Python para experimentar perguntas sobre um contexto documental com Gemini. O projeto reúne respostas estruturadas, chamadas de ferramenta e geração em streaming em uma aplicação FastAPI, com um contrato que separa o serviço de LLM da implementação do provedor.

> **Estado atual:** protótipo funcional de uma API de LLM. O cliente envia o texto do documento no corpo da requisição. Ainda não há upload, extração de arquivos, indexação, busca semântica, banco de dados ou autenticação.

## O que já funciona

| Recurso | Implementação atual |
| --- | --- |
| Pergunta sobre documento | Recebe `context` e `question` e solicita uma resposta estruturada com `content` e `isFound`. |
| Uso de ferramenta | O modelo pode consultar `get_document_status(document_id)`, uma função de demonstração com dados fixos. |
| Streaming | Envia um evento JSON por linha (`chunk`, `done` ou `error`) em `application/x-ndjson`. |
| Tratamento de falhas | Traduz erros conhecidos de cota, tempo limite e indisponibilidade do provedor para respostas da API. |
| Testes | Testes unitários e de integração com provedor simulado, sem consumir a API do Gemini. |

## Arquitetura

```mermaid
flowchart LR
    C[Cliente HTTP] --> R[FastAPI /api/v1/llm]
    R --> S[LLMService]
    S --> P[LLMPort]
    P --> L[LangChainAdapter ativo]
    P -. implementação alternativa .-> G[GeminiAdapter SDK direto]
    L --> M[Gemini]
    G --> M
    S --> T[get_document_status: demonstração]
```

O `lifespan` cria um `LangChainAdapter` por processo e o fecha no encerramento. A injeção de dependências entrega o adaptador como `LLMPort` ao `LLMService`; por isso os testes conseguem substituir o provedor por um mock. `GeminiAdapter` implementa o mesmo contrato e está disponível para experimentação direta, mas **não** é usado pelas rotas no momento.

As decisões e suas consequências estão em [docs/adr](docs/adr/README.md):

| ADR | Decisão |
| --- | --- |
| [0001](docs/adr/0001-contrato-e-ciclo-de-vida.md) | Contrato de LLM, injeção de dependências e ciclo de vida. |
| [0002](docs/adr/0002-langchain-como-adaptador-ativo.md) | LangChain como adaptador ativo e SDK direto como alternativa. |
| [0003](docs/adr/0003-resposta-estruturada-e-contexto-explicito.md) | Resposta estruturada e contexto enviado pelo cliente. |
| [0004](docs/adr/0004-streaming-ndjson.md) | Streaming com NDJSON e eventos de término ou erro. |
| [0005](docs/adr/0005-ferramentas-permitidas-e-falhas-do-provedor.md) | Lista de ferramentas permitidas e tratamento de falhas. |

## Requisitos

- Python 3.13 (versão usada no desenvolvimento e na validação deste repositório).
- Uma chave da API do Gemini para chamadas reais. Os testes automatizados não precisam dela.

## Como executar

Na raiz do projeto, crie um ambiente virtual e instale as dependências.

**PowerShell (Windows)**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Edite `.env` e preencha `GEMINI_API_KEY`. Se necessário, ajuste `GEMINI_MODEL` para um modelo disponível na sua conta. O arquivo `.env` é ignorado pelo Git.

```bash
python -m uvicorn main:app --reload
```

A API estará em `http://127.0.0.1:8000`. A documentação interativa fica em `/docs`, o esquema OpenAPI em `/openapi.json` e a verificação básica do processo em `/health`. O endpoint `/health` não testa conectividade com o Gemini.

### Configuração

| Variável | Obrigatória | Valor padrão | Uso |
| --- | --- | --- | --- |
| `GEMINI_API_KEY` | Sim, para iniciar a API | — | Credencial do provedor. |
| `GEMINI_MODEL` | Não | `gemini-3.5-flash-lite` | Modelo passado aos adaptadores; confirme sua disponibilidade na conta. |
| `HTTP_TIMEOUT` | Não | `10` | Tempo limite em segundos para chamadas ao provedor. Deve ser maior que zero. |

O adaptador LangChain usa até três tentativas (`max_retries=3`), além do tempo limite configurado.

## API

Todas as rotas de LLM usam o prefixo `/api/v1/llm`. Os limites de tamanho são validados pelo Pydantic; entradas inválidas retornam HTTP 422.

### `POST /api/v1/llm/ask`

Responde com base no contexto enviado. `context` aceita de 1 a 20.000 caracteres; `question`, de 1 a 1.000.

```bash
curl -X POST http://127.0.0.1:8000/api/v1/llm/ask \
  -H "Content-Type: application/json" \
  -d '{"context":"Kafka é uma plataforma de eventos.","question":"O que é Kafka?"}'
```

Formato da resposta:

```json
{"content":"Kafka é uma plataforma de eventos.","isFound":true}
```

O prompt pede ao modelo que responda apenas com o contexto e não invente informações. A aplicação valida **o formato** da resposta, mas não comprova de forma independente a veracidade de `content` ou `isFound`. Não há recuperação automática de documentos.

### `POST /api/v1/llm/tools`

Recebe `{"question":"Qual o status do documento 1?"}` (1 a 1.000 caracteres) e devolve `{"content":"..."}`. A ferramenta permitida, `get_document_status`, possui apenas os IDs de exemplo `1 → READY`, `2 → PROCESSING` e `3 → FAILED`; outros IDs retornam `NOT_FOUND`. A formulação final é gerada pelo modelo, então o texto pode variar.

### `POST /api/v1/llm/stream`

Recebe `{"prompt":"Explique Kafka"}` (1 a 4.000 caracteres). A resposta tem `Content-Type: application/x-ndjson`; cada linha é um objeto JSON independente:

```jsonl
{"type":"chunk","content":"Kafka"}
{"type":"chunk","content":" é uma plataforma"}
{"type":"done","success":true}
```

Se ocorrer uma falha conhecida durante a geração, o último evento será `error`, por exemplo:

```json
{"type":"error","code":"PROVIDER_TIMEOUT","message":"Tempo limite do provedor excedido.","retryable":true}
```

Depois que o streaming começa, o status HTTP continua 200. Clientes devem ler as linhas até `done` ou `error` e tratar uma conexão encerrada sem um desses eventos como resposta incompleta. Para visualizar a saída em tempo real com `curl`, use `-N`.

### Erros conhecidos

| Condição | Rotas sem streaming | Evento no streaming |
| --- | --- | --- |
| Provedor indisponível | HTTP 503, `detail` | `PROVIDER_UNAVAILABLE` |
| Tempo limite | HTTP 504, `detail` | `PROVIDER_TIMEOUT` |
| Limite do provedor | HTTP 503, `code: PROVIDER_RATE_LIMIT` e `detail` | `PROVIDER_RATE_LIMIT` |

Falhas não mapeadas seguem o tratamento padrão do FastAPI. Mensagens internas do provedor não são expostas nos erros conhecidos.

## Testes

Instale as dependências de desenvolvimento e execute a suíte completa:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Os testes usam mocks e verificam o serviço, as rotas, o ciclo de vida e parte do tratamento de falhas do adaptador. Para testar **manualmente** a integração do SDK direto com uma chave real:

```bash
python -m examples.gemini_smoke
```

Esse exemplo realiza uma chamada externa e pode consumir cota. Ele não integra a suíte automatizada.

## Estrutura

```text
app/
  core/                 # Configuração e lifespan
  infra/adapters/       # LangChain (ativo), Gemini SDK e tradução de erros
  modules/documents/    # Ferramenta de status demonstrativa
  modules/llm/          # Rotas, serviço, esquemas, streaming e contrato
docs/adr/               # Registros de decisões arquiteturais
examples/               # Exemplo manual com API real
tests/                  # Testes unitários e de integração
main.py                 # Aplicação FastAPI e handlers HTTP
```

## Limites e próximos passos

Este repositório demonstra a camada de interação com LLM. Para uma aplicação documental completa, os próximos passos são implementar ingestão e armazenamento de documentos, extração de texto, busca de trechos relevantes, referências às fontes e substituir a tabela fixa de status por dados persistidos. Antes de expor a API na internet, também é necessário definir autenticação, limites de uso por cliente, observabilidade e uma política para dados enviados ao provedor. O contrato atual permite trocar o adaptador sem alterar as rotas ou o serviço.

## Licença

Distribuído sob a licença MIT. Consulte [LICENSE](LICENSE).
