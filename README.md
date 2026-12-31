# HexaLens

Uma API para fazer perguntas sobre um texto usando Gemini. O projeto mostra uma arquitetura de portas e adaptadores com FastAPI, respostas estruturadas, ferramentas locais, integração MCP e streaming.

**Ainda é um protótipo.** Em `/ask`, você envia o contexto junto com a pergunta. A rota `/mcp` consulta um servidor externo.

## O que dá para fazer

| Rota | Para quê serve |
| --- | --- |
| `POST /api/v1/llm/ask` | Responde a uma pergunta com base no contexto enviado. |
| `POST /api/v1/llm/tools` | Deixa o modelo consultar o status de um documento de exemplo. |
| `POST /api/v1/llm/mcp` | Permite ao agente usar a ferramenta `consultar_processo` de um servidor MCP externo. |
| `POST /api/v1/llm/stream` | Envia a resposta aos poucos, em linhas JSON. |
| `GET /health` | Confirma que a API está no ar. Não testa o Gemini. |

## Rodando localmente

Use **Python 3.13**. Crie o ambiente:

```bash
python -m venv .venv
```

Ative com `.\.venv\Scripts\Activate.ps1` no PowerShell ou `source .venv/bin/activate` no macOS/Linux. Depois instale as dependências:

```bash
python -m pip install -r requirements.txt
```

Copie `.env.example` para `.env` e preencha `GEMINI_API_KEY`. Se o modelo padrão não estiver disponível na sua conta, ajuste `GEMINI_MODEL` no mesmo arquivo. Para usar `/mcp`, configure também `MCP_URL` e `MCP_SERVICE_TOKEN` com os dados do servidor MCP.

```bash
python -m uvicorn main:app --reload
```

Abra `http://127.0.0.1:8000/docs` para testar pela interface do FastAPI. O `.env` fica fora do Git.

| Variável | Padrão | Uso |
| --- | --- | --- |
| `GEMINI_API_KEY` | Obrigatória | Chave da API do Gemini. |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Modelo usado nas chamadas. |
| `HTTP_TIMEOUT` | `10` | Tempo limite por chamada, em segundos. |
| `MCP_URL` | `http://localhost:8001/mcp` | Endereço do servidor MCP externo. |
| `MCP_SERVICE_TOKEN` | Não definido | Token enviado pelo cliente ao servidor MCP; obrigatório para usar `/mcp`. |
| `MCP_MODEL_CALL_LIMIT` | `4` | Máximo de chamadas ao modelo por execução do agente MCP. |

O adaptador ativo configura até três tentativas para chamadas ao provedor.

As dependências da integração MCP estão declaradas em `requirements.txt`. Para ativar a rota, descomente e preencha `MCP_SERVICE_TOKEN` no `.env` e disponibilize o servidor indicado por `MCP_URL`.

## Exemplos rápidos

### Perguntar sobre um contexto

```bash
curl -X POST http://127.0.0.1:8000/api/v1/llm/ask \
  -H "Content-Type: application/json" \
  -d '{"context":"Kafka é uma plataforma de eventos.","question":"O que é Kafka?"}'
```

Resposta no formato:

```json
{"content":"Kafka é uma plataforma de eventos.","isFound":true}
```

`context` aceita até 20.000 caracteres; `question`, até 1.000. O prompt pede uma resposta baseada só no contexto, mas a API valida apenas o formato. Ela não confere se o modelo acertou.

### Consultar a ferramenta de exemplo

Envie `{"question":"Qual o status do documento 1?"}` para `/api/v1/llm/tools`. A resposta vem como `{"content":"..."}`. A ferramenta tem dados fixos: IDs `1`, `2` e `3` retornam `READY`, `PROCESSING` e `FAILED`; os demais retornam `NOT_FOUND`. O texto da resposta pode variar porque é escrito pelo modelo.

### Consultar um processo via MCP

O endpoint `/api/v1/llm/mcp` recebe uma `question` de até 1.000 caracteres e responde com `{"content":"..."}`. Por exemplo:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/llm/mcp \
  -H "Content-Type: application/json" \
  -d '{"question":"Qual é o andamento do processo 123?"}'
```

O servidor MCP precisa estar acessível em `MCP_URL`, aceitar o token `MCP_SERVICE_TOKEN` e oferecer a ferramenta `consultar_processo`. O adaptador lista as ferramentas disponíveis, mas entrega ao agente apenas `consultar_processo`. Quando o agente usa a ferramenta, a resposta depende dos dados retornados por esse servidor e do texto produzido pelo Gemini. O limite `MCP_MODEL_CALL_LIMIT` controla chamadas ao modelo nessa execução; não é um limite de chamadas à ferramenta. A rota `/tools` continua usando a ferramenta local de demonstração.

### Receber a resposta em streaming

Envie `{"prompt":"Explique Kafka"}` para `/api/v1/llm/stream`. O corpo da resposta usa `application/x-ndjson`, com um JSON por linha:

```jsonl
{"type":"chunk","content":"Kafka"}
{"type":"chunk","content":" é uma plataforma"}
{"type":"done","success":true}
```

Se o provedor falhar durante o fluxo, a última linha será um evento `error`. Mesmo nesse caso, o HTTP pode continuar em `200`, porque a resposta já começou. O cliente precisa ler até `done` ou `error`; se a conexão cair antes, a resposta ficou incompleta. Para ver os chunks em tempo real com `curl`, use `-N`.

## Como está organizado

```mermaid
flowchart LR
    HTTP[FastAPI] --> Service[LLMService]
    HTTP --> MCPService[MCPAgentService]
    Service --> Port[LLMPort]
    MCPService --> MCPPort[MCPAgentPort]
    Port --> Active[LangChainAdapter: ativo]
    MCPPort --> Active
    Port -. alternativa .-> SDK[GeminiAdapter: SDK direto]
    Active --> Gemini
    Active --> MCP[Servidor MCP externo]
    SDK --> Gemini
```

O `lifespan` cria um `LangChainAdapter` por processo e o fecha no encerramento. As rotas `/ask`, `/tools` e `/stream` usam `LLMService` e `LLMPort`; `/mcp` usa `MCPAgentService` e `MCPAgentPort`. O mesmo adaptador implementa os dois contratos. O `GeminiAdapter` existe para experimentar a integração direta com o SDK, mas as rotas não o usam hoje.

As decisões por trás disso estão nos [ADRs](docs/adr/README.md):

1. [Contrato e ciclo de vida](docs/adr/0001-contrato-e-ciclo-de-vida.md)
2. [LangChain como adaptador ativo](docs/adr/0002-langchain-como-adaptador-ativo.md)
3. [Resposta estruturada e contexto explícito](docs/adr/0003-resposta-estruturada-e-contexto-explicito.md)
4. [Streaming em NDJSON](docs/adr/0004-streaming-ndjson.md)
5. [Ferramentas permitidas e falhas do provedor](docs/adr/0005-ferramentas-permitidas-e-falhas-do-provedor.md)
6. [Agente com ferramenta MCP externa](docs/adr/0006-agente-com-ferramenta-mcp-externa.md)

## Testes e erros

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Os testes usam mocks, então não gastam cota do Gemini. O exemplo `python -m examples.gemini_smoke` faz uma chamada real e pode consumir cota.

Entradas inválidas retornam HTTP `422`. Nas rotas comuns, indisponibilidade e limite do provedor retornam `503`; tempo limite retorna `504`. No streaming, essas falhas viram eventos `error` com os códigos `PROVIDER_UNAVAILABLE`, `PROVIDER_RATE_LIMIT` ou `PROVIDER_TIMEOUT`.

Em `/mcp`, a ausência de `MCP_SERVICE_TOKEN` e as falhas de conexão MCP reconhecidas pelo adaptador retornam HTTP `503` com `{"code":"MCP_UNAVAILABLE","detail":"Servidor MCP indisponível."}`. Erros conhecidos do Gemini seguem os mesmos códigos HTTP das outras rotas comuns. A rota MCP não usa streaming.

## Próximos passos

Para virar uma aplicação documental completa, faltam ingestão de arquivos, extração de texto, busca de trechos, referências às fontes e dados reais para a ferramenta local de status. Antes de expor a API publicamente, também faltam autenticação de clientes, limite de uso por cliente e observabilidade.

Licença: [MIT](LICENSE).
