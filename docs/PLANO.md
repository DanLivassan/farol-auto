# Evolução do laboratório

1. Entender domínio e base sintética: 16 casos, seis reservados e contrato explícito.
2. Estabelecer calculadora verificável em centavos, sem decisão de cobertura embutida.
3. Chamar OpenAI com saída estruturada e tracing Langfuse.
4. Comparar v1/v2 no mesmo conjunto e investigar decisão, valor e referências.
5. Disponibilizar ferramentas ao agente com limite de rodadas.
6. Testar recuperação lexical, medindo perda de contexto versus economia.
7. Persistir parecer imutável, exigir revisão na alçada e impedir pagamento duplicado.
8. Introduzir texto malicioso e medir uma configuração congelada no teste reservado.
9. Adicionar imagens sintéticas e comparar capacidades e limites visuais por modelo.

Cada notebook explica objetivo, hipótese e interpretação. APIs reais, sem modo
offline. API, dashboard, OCR, embeddings e operação comercial ficam para depois.

Critérios: notebooks válidos e sem saídas no Git; dados internamente coerentes;
gabarito ausente do contexto; teste de cálculos, limiar, financiamento e alçada;
integração real OpenAI/Langfuse; imagens presentes e rastreáveis; repositório
independente e sem segredos rastreados. Registrar resultados em STATUS.md.
