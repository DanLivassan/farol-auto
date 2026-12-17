# Farol Auto

Curso prático em português para construir um agente de regulação de sinistros
veiculares. O percurso segue a ordem dos labs do UnderCover por três semanas,
com casos próprios, OpenAI e observabilidade e experimentos no Langfuse.

## Preparação

Use Python 3.12, uv e a extensão Jupyter do VS Code ou Cursor.

```sh
uv sync
```

Crie `.env` a partir de `.env.example`. Informe `OPENAI_API_KEY`,
`LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` e a URL regional em
`LANGFUSE_BASE_URL`. Use um projeto Langfuse dedicado ao curso. `OPENAI_MODEL`
seleciona o modelo principal. `FAROL_COMPARISON_MODELS` recebe dois modelos
disponíveis na sua conta, separados por vírgula.

Abra [00_setup.ipynb](notebooks/00_setup.ipynb), selecione o kernel `.venv` e
execute as células de cima para baixo. Cada notebook pode ser aberto sozinho,
mas os conceitos seguem a ordem da tabela. As aulas fazem chamadas reais e
consomem créditos. Nos comparativos, comece com as amostras já configuradas.

## Aulas

| Semana e dia no UnderCover | Farol Auto | O que mostrar |
|---|---|---|
| S1 D1 | [00 · Preparação](notebooks/00_setup.ipynb) | Kernel, chaves e conexão |
| S1 D2 | [01 · Primeiros modelos](notebooks/01_first_models.ipynb) | Caso, apólice, saída estruturada e comparação |
| S1 D3 | [02 · Piloto](notebooks/02_pilot.ipynb) | Fila de triagem e cálculo em centavos |
| S1 D4 | [03 · Eficiência](notebooks/03_models_tokens_and_cost.ipynb) | Modelo, contexto, tokens, latência e custo |
| S1 D5 | [04 · Harness](notebooks/04_agent_harness.ipynb) | Ferramentas, loop, fila e especialistas |
| S2 D1 | [05 · Avaliações](notebooks/05_evals_and_observability.ipynb) | Baseline, calculadora, métricas e traces |
| S2 D2 | [06 · RAG, MCP e memória](notebooks/06_agentic_rag_mcp_memory.ipynb) | Recuperação lexical, servidor e comparação |
| S2 D3 | [07 · Estado durável](notebooks/07_durable_state_and_review.ipynb) | LangGraph, SQLite, pausa e aprovação |
| S2 D4 | [08 · Paralelismo](notebooks/08_parallel_dispatch.ipynb) | Despachante, limite de workers e comparação |
| S2 D5 | [09 · Melhoria](notebooks/09_prompt_improvement.ipynb) | Juiz, configuração versionada e teste reservado |
| S3 D1 | [10 · Arquitetura](notebooks/10_solution_architecture.ipynb) | Fronteiras locais, segredos, custos e serviço |
| S3 D2, lab 1 | [11 · Guardrails](notebooks/11_input_guardrails.ipynb) | Regra textual, classificador e falsos positivos |
| S3 D2, lab 2 | [12 · Gateway](notebooks/12_gateway_policy.ipynb) | Autenticação, permissões e ferramentas autorizadas |
| S3 D3 | [13 · Contexto](notebooks/13_context_layer_and_memory.ipynb) | Contexto institucional e memória de atendimento |
| S3 D4, lab 1 | [14 · Sessões](notebooks/14_runtime_sessions.ipynb) | Runtime HTTP e reabertura de checkpoint |
| S3 D4, lab 2 | [15 · Runtime integrado](notebooks/15_runtime_human_review.ipynb) | Fluxo autenticado e devolução humana |
| S3 D5, lab 1 | [16 · Copiloto](notebooks/16_copilot_and_handover.ipynb) | Conversa com contexto e entrega ao atendente |
| S3 D5, lab 2 | [17 · Encerramento](notebooks/17_teardown.ipynb) | Parar o serviço e conferir os recursos |
| Bônus | [18 · Evidência visual](notebooks/18_vehicle_image_review.ipynb) | Imagens, contradições e limites da visão |

A adaptação usa o SDK da OpenAI nos labs com modelos, um servidor MCP por stdio,
LangGraph com SQLite para estado durável e um runtime HTTP em localhost para
a semana de implantação. O [guia de gravação](docs/RECORDING_GUIDE.md) detalha
o que exibir em cada prova de conceito e onde as ferramentas diferem da referência.

O [plano de implementação da aplicação](docs/APPLICATION_PLAN.md) mapeia a
evolução da Mesa de Sinistros a partir de **First Models**, com entregas,
critérios de aceite, branches, commits e merges por etapa.

## Avaliação e dados

Veja **Tracing** para inspecionar gerações, chamadas de ferramenta e sessões, e
**Experiments** para comparar variantes. O conjunto tem dez casos de
desenvolvimento e seis reservados. Avaliadores determinísticos comparam decisão,
valor e cláusulas com o gabarito. O juiz de fundamentação usa a evidência e o
parecer. O improver recebe métricas agregadas. As respostas esperadas ficam
restritas aos avaliadores.

Os modelos dos veículos são reais. Sinistros, fotos, oficinas, apólices,
preços e documentos são sintéticos. Valores são didáticos e independentes da
FIPE. Cálculos, alçada e liberação simulada são controlados em Python.
O [contrato didático](data/policy_terms.json) e a [pesquisa](docs/RESEARCH.md)
explicam os limites do domínio.

## Executar e verificar

```sh
uv run python scripts/run_notebooks.py --only 05
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

O executor grava saídas em `results/notebooks/`. Os testes verificam o código
com respostas simuladas quando necessário e não medem a qualidade real da IA.
Para limpar as saídas dos notebooks do repositório, use
`uv run python scripts/clear_notebook_outputs.py`. Credenciais, saídas de
execução e bancos locais ficam fora do Git. Consulte o
[estado da validação](docs/STATUS.md).

## Mesa de Sinistros

Na raiz do projeto, com as credenciais configuradas no `.env`, execute cada
comando em um terminal:

```sh
uv run uvicorn app.runtime_api:app --port 8765
```

```sh
uv run uvicorn app.main:app
```

Abra [a mesa local](http://127.0.0.1:8000). Na primeira etapa, use o mesmo
sinistro em duas chamadas, uma por modelo, e compare as traces do Langfuse.


Para comparar o agente sem ferramentas com o agente que consulta a
calculadora e revisar os experimentos no Langfuse:

```sh
uv run python -m app.evaluate --limit 3
```

Veja [a configuração de homologação local](docs/STAGING.md).
