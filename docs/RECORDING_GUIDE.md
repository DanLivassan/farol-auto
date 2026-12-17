# Guia de gravação

Abra os notebooks numerados na ordem do README. Mantenha um projeto Langfuse
do curso aberto em outra aba e a visualização do Git sem o arquivo de
credenciais. Aplique os filtros de nome ou sessão antes de gravar a comparação.

| Bloco | Demonstração | Pausa para explicar |
|---|---|---|
| Preparação e primeiros modelos | Autentique a OpenAI e o Langfuse. Execute a comparação e abra uma geração. | Diferença entre a entrada, o esquema de saída e a resposta esperada do avaliador. |
| Piloto e eficiência | Mostre a fila, a conta manual de um reparo e a tabela de tokens dos modelos. | Razão de cada parcela da conta e efeito de reduzir cláusulas. |
| Harness e avaliação | Abra uma ferramenta na trace e compare baseline e calculadora em Experiments. | Contrato da função, round trip por `call_id`, falso aceite, falsa recusa e erro em reais. |
| MCP e revisão | Liste ferramentas MCP, busque no manual e reabra um checkpoint interrompido. | Evidência recuperada, autoridade do contrato e decisão do revisor. |
| Paralelismo e melhoria | Compare o tempo de lotes e leia a proposta de prompt antes de ativá-la. | Limite de concorrência, métricas agregadas e teste reservado. |
| Arquitetura e guardrails | Mostre as fronteiras, um falso alerta e os códigos HTTP da política. | Identidade, autorização e validação do negócio em camadas próprias. |
| Contexto e runtime | Reabra o serviço e consulte uma sessão já gravada. Mostre a devolução de um caso. | Memória do cliente, checkpoint operacional, sessão e trace do Langfuse. |
| Copiloto e entrega | Faça duas perguntas na mesma sessão, confira as fontes e pare o serviço. | Escopo de consulta, histórico e ciclo de vida das saídas. |

Na gravação da melhoria, use o conjunto de desenvolvimento até decidir a
versão. Rode o reservado apenas quando quiser medir a configuração congelada.
Ao mostrar um parecer bloqueado ou uma classificação inesperada, mantenha a
trace e compare evidência, decisão e cálculo. A divergência faz parte da aula.

## Correspondência de ferramentas

O UnderCover separa labs e builds do produto. Nesta versão, o piloto e a
entrega ao atendente são demonstrados em notebooks. O dia de modelos abertos
vira uma comparação de modelos e contexto na OpenAI. A aula de harness
mostra o loop explícito e uma delegação controlada. A semana de implantação
ensina as fronteiras com runtime HTTP, política local, MCP e SQLite. Ela não
exige contas ou provisionamento em AWS e Supabase.

## Referências técnicas

- [Responses API e function calling](https://developers.openai.com/api/docs/guides/function-calling)
- [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
- [Experimentos no Langfuse](https://langfuse.com/docs/evaluation/experiments/experiments-via-sdk)
- [SDK Python do MCP](https://py.sdk.modelcontextprotocol.io/v1/)
- [Interrupções no LangGraph](https://docs.langchain.com/oss/python/langgraph/interrupts)
