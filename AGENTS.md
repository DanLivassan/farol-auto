# Farol Auto

Laboratório em português, com notebooks como ponto de entrada. Leia README.md,
docs/RESEARCH.md, docs/PLAN.md e data/policy_terms.json antes de alterar regras.

- Use a API real da OpenAI e Langfuse; não implemente um modo offline.
- Use uv, Python 3.12 e comandos portáveis para Windows e Linux/macOS.
- Dados sintéticos com modelos reais de veículos; nunca declare preços simulados como FIPE.
- O gabarito só entra nos avaliadores, nunca no contexto do modelo ou nas ferramentas.
- Testes de código podem usar respostas simuladas, sem representar avaliação de IA real.
- Nunca versione .env, chaves, saídas dos notebooks ou resultados de execução.
- Cálculos e controles de liberação em Python. Nenhum pagamento real.
- Valide com uv run ruff check ., uv run ruff format --check . e uv run pytest.
- Não publique nem envie commits a um remoto sem pedido explícito.
