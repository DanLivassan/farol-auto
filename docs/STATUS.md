# Estado da validação

A trilha está organizada em três semanas, com 18 notebooks da preparação ao
encerramento e um bônus visual. O README mapeia os números aos dias e labs do
UnderCover. O runtime demonstra autenticação, despacho, checkpoint, revisão e
copiloto em localhost. Os notebooks usam a API da OpenAI e o projeto Langfuse
configurado quando executam inferência e experimentos.

```sh
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

O Ruff e os 34 testes passaram. Os testes cobrem cálculo, validação, ferramentas
MCP, persistência, papéis do runtime e retomada de aprovação ou devolução. As
respostas de modelo usadas pelo pytest são simuladas.

Foi verificada a autenticação da OpenAI e do Langfuse e foram executadas as
aulas 01, 05, 06, 09, 15 e 16 com as APIs configuradas. A aula 12 verificou a
política HTTP em localhost. Os resultados conferem o funcionamento do percurso
testado. Para medir a qualidade dos modelos, use as amostras da sua gravação e
consulte as traces e os experimentos. As saídas locais ficam fora do Git.

## Mesa de Sinistros

As etapas da aplicação estão registradas em branches numeradas conforme o
[plano](APPLICATION_PLAN.md). A versão de evidência visual passou no Ruff e
em 47 testes. No ensaio com APIs reais, a mesa gerou pareceres com dois modelos,
consultou o manual por MCP, enviou um sinistro ao runtime, registrou a devolução
do atendente, fez duas consultas ao copiloto e analisou uma imagem sintética.
O comando de avaliação também executou uma amostra por variante no Langfuse.
