# Farol Auto

Laboratório em português para estudar regulação de sinistros veiculares com a
API da OpenAI e experimentos no Langfuse. A evolução acontece em notebooks;
não há aplicação web nem pagamento real. Inspirado na progressão didática do
UnderCover, com implementação e dados próprios.

## Começar

Requer Python 3.12+, uv e VS Code/Cursor com a extensão Jupyter.

```sh
uv sync
```

Crie `.env` a partir de `.env.example`, ou reutilize seu arquivo local existente.
Configure `OPENAI_API_KEY`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` e
`LANGFUSE_BASE_URL` da região do seu projeto. `OPENAI_MODEL` seleciona o modelo;
na ausência dele, usamos `MODEL_NAME`, depois `gpt-6-luna`.

Abra `notebooks/01_contexto_e_conexao.ipynb`, selecione o interpretador
`.venv` e execute em ordem. Não há modo offline: análises e experimentos usam
APIs reais, consomem créditos e enviam dados sintéticos ao projeto Langfuse
configurado. O exemplo começa com um caso por variante; `FAROL_AMOSTRA=10`
executa todo o desenvolvimento. O conjunto de teste tem seis casos.

## Percurso

| Notebook | Experimento |
|---|---|
| 01 | Domínio, dados e conexão OpenAI/Langfuse |
| 02 | Franquia, limites e cálculos em centavos |
| 03 | Prompt curto versus roteiro de análise |
| 04 | Scores e investigação de erros |
| 05 | Agente com ferramentas pela Responses API |
| 06 | Contrato completo versus busca lexical |
| 07 | Checkpoint, revisão humana e liberação simulada |
| 08 | Instruções maliciosas e teste reservado |
| 09 | Imagens, contradições e comparação entre modelos de visão |

No Langfuse, veja **Tracing** para inspecionar chamadas, ferramentas e gerações;
**Experiments** para comparar execuções, scores e metadados. O SDK usa datasets
locais, com os resultados enviados ao Langfuse; isso não é um modo de execução
offline. Não cria datasets hospedados permanentes. Tokens e latência são
registrados nas gerações instrumentadas; custo depende do catálogo do Langfuse.

## Dados e limites

16 casos: dez de desenvolvimento e seis reservados. Modelos reais de carros,
mas segurados, transcrições, eventos, preços, oficinas e apólices são fictícios.
Valores não são cotações FIPE. Imagens são geradas por IA e têm legenda de uso
didático; podem conter diferenças em relação ao ano/versão anunciados.

O gabarito deriva do contrato sintético `dados/condicoes.json`, não de decisão
real de seguradora. Só os avaliadores o recebem. Referência citada não prova
fundamentação correta; confira a justificativa manualmente. Os casos não cobrem
toda a legislação nem comprovam aptidão comercial. Fotos não confirmam dano
interno, autoria, autenticidade, data ou custo de reparo.

Leia [a pesquisa e as fontes](docs/PESQUISA.md), [o plano](docs/PLANO.md)
e [o estado da validação](docs/STATUS.md).

## Verificar e compartilhar

```sh
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

Testes de infraestrutura usam respostas simuladas; não medem qualidade da IA.
Para executar os notebooks com APIs reais e salvar saídas somente em `resultados/`:

```sh
uv run python scripts/executar_notebooks.py
```

O repositório já está inicializado em `main`. Crie um repositório vazio no GitHub
ou outro serviço e, substituindo a URL, execute:

```sh
git remote add origin https://github.com/SEU_USUARIO/farol-auto.git
git push -u origin main
```

`.env`, resultados, bancos e ambientes virtuais são ignorados. Antes de um novo
commit, limpe as saídas: `uv run python scripts/limpar_saidas.py`.
