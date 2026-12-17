# Plano de implementação da aplicação Farol Auto

O curso mantém os notebooks como ponto de entrada. Depois de praticar uma
técnica no lab, o aluno vê a mesma técnica entrar na **Mesa de Sinistros do
Farol Auto**, uma aplicação web para o atendente. Cada etapa entrega uma
versão que pode ser aberta no navegador e demonstrada na gravação.

O produto começa em [First Models](../notebooks/01_first_models.ipynb) e segue
a sequência dos labs do [README](../README.md). O alvo é uma aplicação de
demonstração funcional, com APIs reais da OpenAI e do Langfuse e casos
sintéticos. Cálculos, autorização e liberação simulada ficam em Python.
O teste reservado e o gabarito ficam restritos às avaliações.

## Estrutura proposta

- `notebooks/` mantém os experimentos, explicações e exercícios.
- `farol/` concentra os esquemas, regras e integrações reaproveitados pela
  aplicação. Se uma função está dentro de um helper didático, extraia a parte
  comum com teste de regressão na etapa que passar a usá-la.
- `app/` concentrará rotas, telas e serviços de aplicação. A proposta inicial é
  FastAPI com HTML renderizado no servidor, uma única aplicação Python rodando
  com uv. Assim, a primeira tela chega na mesma etapa que a primeira chamada
  ao modelo. A API e o runtime ganham fronteiras próprias quando o curso
  chegar a gateway e sessões.
- `tests/` verifica regras, rotas e mudanças de estado. CI roda sem credenciais.
  As chamadas reais são demonstradas separadamente no projeto Langfuse do curso.

O código de todas as aulas já está disponível no laboratório. Cada versão da
aplicação habilita apenas as capacidades entregues até aquela etapa. Os nomes
de arquivos, código, branches e commits ficam em inglês. Os textos das telas
e as explicações para a gravação ficam em português.

## Etapas e entregas

### Semana 1 · Do primeiro parecer ao agente

| Lab | Branch e commit principal | Entrega para o atendente | Aceite para o PR |
|---|---|---|---|
| 01 · First Models | `feat/01-first-models` · `feat: add first claim assessment screen` | Tela para selecionar um caso sintético e executar um parecer estruturado com OpenAI. Exibe decisão sugerida, justificativa, pendências, cláusulas e referência da trace. Cada execução usa o modelo selecionado. | Dois modelos podem analisar o mesmo caso em execuções separadas. A tela mostra carregamento, falha de API e resultado, e uma chamada real aparece no Langfuse. |
| 02 · Piloto | `feat/02-claims-desk` · `feat: build the claims desk and payout calculator` | Fila de casos, detalhe da apólice, documentos e orçamento. Calculadora de indenização condicional com memória de cálculo. | Um caso parcial e um integral exibem a conta em centavos, franquia e limite quando aplicáveis. O parecer da IA e o cálculo aparecem identificados na tela. |
| 03 · Eficiência | `feat/03-model-efficiency` · `feat: expose tokens latency and context profiles` | Comparação de contexto completo e reduzido. Cada execução exibe modelo, tokens, latência e custo estimado quando houver tarifa configurada. | As variantes usam o mesmo caso e a mesma versão do prompt. O atendente consegue abrir ambas as traces e rastrear as métricas. |
| 04 · Harness | `feat/04-agent-harness` · `feat: add bounded claim tools and evidence delegation` | Agente consulta apólice, documentos e calculadora. Adiciona especialista de evidências e exibe a sequência de ferramentas. | Ferramentas, argumentos e rodadas são validados em Python. A trace mostra quando houve consulta e quem produziu a síntese. |

### Semana 2 · Medição, estado e evolução

| Lab | Branch e commit principal | Entrega para o atendente | Aceite para o PR |
|---|---|---|---|
| 05 · Avaliações | `feat/05-agent-evaluations` · `feat: compare claim agent variants in Langfuse` | Comando de avaliação separado da fila, comparação entre baseline e calculadora e link para o experimento. | As variantes usam a mesma amostra. A avaliação registra decisão, valor e falsos aceites. O teste verifica que as chamadas ao agente e às ferramentas recebem apenas os dados do caso. |
| 06 · RAG, MCP e memória | `feat/06-mcp-retrieval` · `feat: retrieve operations guidance through MCP` | O agente consulta o manual via MCP e o atendente vê as orientações recuperadas e as cláusulas citadas. | Uma consulta recupera a fonte esperada e outra retorna vazio. A origem das evidências fica visível na tela e na trace. |
| 07 · Estado durável | `feat/07-durable-human-review` · `feat: persist decisions and require human review` | LangGraph e SQLite guardam o progresso. O atendente pode aprovar ou devolver pareceres que aguardam revisão. Registra liberação simulada conforme o contrato. | Reiniciar o serviço preserva o caso pendente. Repetir o comando produz uma única liberação simulada. As regras de financiamento e de alçada são verificadas em Python. |
| 08 · Paralelismo | `feat/08-parallel-dispatch` · `feat: dispatch claims with bounded concurrency` | Execução em lote com progresso por caso, concorrência limitada e reprocessamento de falhas individuais. | A concorrência respeita o limite. Repetir um lote reaproveita casos concluídos, e uma falha individual preserva o resultado dos demais. |
| 09 · Melhoria | `feat/09-prompt-versioning` · `feat: review and activate versioned agent prompts` | O improver sugere instruções a partir de métricas agregadas. A pessoa revisora pode comparar, ativar e reverter a versão. | A ativação exige ação humana e registra a versão usada em cada parecer. Um teste reservado mede a versão congelada, quando a etapa for gravada. |

### Semana 3 · Operação do produto e entrega

| Lab | Branch e commit principal | Entrega para o atendente | Aceite para o PR |
|---|---|---|---|
| 10 · Arquitetura | `feat/10-runtime-foundation` · `feat: prepare the application runtime for staging` | Modo de execução da aplicação com configuração de ambiente, health check e armazenamento persistente. Documenta o ambiente de homologação. | A aplicação sobe em instalação limpa, responde ao health check e mantém o estado após reiniciar. |
| 11 · Guardrails | `feat/11-input-guardrails` · `feat: route suspicious claim inputs to human review` | Entradas sinalizadas ficam visíveis em revisão manual, com razão registrada. | Exercitar um relato comum, uma citação legítima e um documento com instrução indevida. Casos sinalizados seguem a revisão; os controles determinísticos permanecem no fluxo. |
| 12 · Gateway | `feat/12-gateway-policy` · `feat: enforce operator and agent permissions` | Autenticação para operações do atendente e do agente, com autorização por rota e lista de ferramentas. | A API distingue credencial inválida e escopo insuficiente. Testes cobrem acesso direto aos endpoints de revisão e às ferramentas. |
| 13 · Contexto | `feat/13-context-and-memory` · `feat: persist scoped handler notes and context sources` | O atendente registra notas explícitas do cliente. A ficha mostra a origem da memória e do contexto institucional. | Outro cliente não recebe a nota. A memória reaparece após reiniciar e não altera os cálculos ou as cláusulas aplicáveis. |
| 14 · Sessões | `feat/14-runtime-sessions` · `feat: restore claim sessions across runtime restarts` | Runtime com sessão e checkpoint correlacionados à trace. | Retomar uma sessão após reiniciar o runtime e localizar a trace pelo identificador da sessão. |
| 15 · Runtime integrado | `feat/15-integrated-review` · `feat: connect the desk to authenticated runtime review` | A mesa usa o runtime para enviar, recuperar, aprovar e devolver pareceres. | Demonstrar o percurso da fila à devolução ou liberação simulada via runtime autenticado. |
| 16 · Copiloto | `feat/16-handler-copilot` · `feat: add a read-only claims copilot` | Painel de conversa por caso, com fontes e memória pertinente ao atendimento. | Perguntas sucessivas mantêm contexto dentro da sessão. A interface mostra as fontes consultadas e a política impede operações de decisão ou liberação pelo copiloto. |
| 17 · Encerramento | `chore/17-course-handover` · `docs: document staging handover and teardown` | Manual de operação, demonstração de ponta a ponta e procedimento de encerramento do ambiente. | Outra pessoa sobe a aplicação, reproduz o fluxo final e identifica arquivos e traces que permanecem após encerrar. |
| 18 · Bônus visual | `feat/18-visual-evidence` · `feat: add visual evidence review to the claims desk` | Área de evidência visual sintética na ficha, com observações, contradições e próximos documentos a pedir. | Conferir lado a lado imagem, relato e observações. As regras de cobertura, cálculo e liberação continuam no fluxo determinístico. |

A entrega web começa localmente para a gravação. A etapa 10 prepara a operação
em homologação. Publicação da aplicação em infraestrutura externa fica como
uma decisão de implantação, separada do envio de código ao Git.

## Fluxo de branches, commits e merges

1. **Preservar a base.** No início da implementação, verificar a divergência
   real com `origin/main`. Há alterações locais do laboratório em `main`.
   Preservá-las em `chore/00-course-baseline`, revisar o que será incluído,
   validar o sigilo dos arquivos e criar commits separados para a trilha
   (`chore: establish the notebook course baseline`) e o plano
   (`docs: plan staged application delivery`). Subir a branch, abrir PR e
   integrá-la à `main` antes do primeiro recurso web.
2. **Iniciar pela main integrada.** Atualizar a partir de `origin/main` após o
   merge anterior. Criar a branch prevista e implementar o fluxo da etapa.
   Manter commits pequenos e coerentes. Usar `feat:`, `fix:`, `test:`
   ou `docs:` de acordo com a mudança. Agrupar os testes de regressão com
   a alteração que eles protegem.
3. **Validar e enviar.** Rodar as verificações locais, conferir o conteúdo
   versionado e publicar a branch em `origin`. Abrir PR para `main` com
   link do lab, descrição da mudança na aplicação, roteiro de demonstração,
   comandos executados e evidência de chamada real quando mudar a integração.
4. **Fazer merge após os checks.** Usar merge commit no PR para preservar os
   commits da etapa no histórico da `main`. Registrar a versão integrada
   para gravação com uma tag anotada como `course-01-first-models`, publicada
   depois do merge. Se o repositório tiver política de merge incompatível,
   registrar o ajuste antes de iniciar a sequência.
5. **Avançar em série.** A etapa seguinte começa a partir da versão integrada.
   Cada tag identifica a versão estável que pode ser aberta para gravar ou
   refazer a aula. Correções posteriores entram por PR a partir da `main`.

## Verificações antes de cada merge

```sh
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

- Abrir a aplicação a partir das instruções do PR e percorrer o aceite da etapa.
  Rodar o lab correspondente com APIs reais quando a mudança afetar o
  comportamento que o lab demonstra.
- Conferir o diff staged e os arquivos rastreados. Versionar o exemplo de
  configuração, com valores fictícios ou vazios. Excluir `.env`, chaves,
  saídas dos notebooks, bancos e resultados de execução.
- Registrar no PR se a validação usou testes simulados ou chamadas reais e
  quais cenários foram exercitados. A avaliação de qualidade fica no Langfuse
  do curso; o PR pode apontar para a execução.
- Verificar o fluxo inicial de sinistro nas etapas seguintes. Quando houver
  migração de estado, testar com dados criados na etapa anterior.
