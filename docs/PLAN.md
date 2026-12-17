# Plano de evolução do curso

A sequência segue os dias e labs do UnderCover, com conteúdo próprio de uma
seguradora veicular fictícia. O mapeamento por aula está no README.

1. Semana 1: conexão, comparação de modelos, piloto de triagem, eficiência e harness.
2. Semana 2: avaliação, MCP e memória, estado durável, paralelismo e melhoria.
3. Semana 3: arquitetura, guardrails, gateway, camada de contexto, runtime,
   copiloto e encerramento.
4. Bônus após o encerramento: visão sobre fotos sintéticas de veículos.

O notebook é a interface principal. O aluno aprende cada conceito em células
curtas e depois pode abrir a implementação Python. Os exemplos comparativos
explicitam caso, variante, métrica e o que conferir no Langfuse. Os exercícios
pedem uma mudança pequena e observável.

## Adaptações

- As chamadas de modelo usam a Responses API. O Langfuse registra gerações,
  ferramentas, experimentos, scores e sessões do runtime.
- As aulas de eficiência usam modelos OpenAI e corte de contexto. A aula de
  harness compara um agente isolado com delegação a um especialista.
- O armazenamento durável em SQLite substitui a dependência de um banco
  hospedado. MCP por stdio e HTTP em localhost permitem mostrar as fronteiras
  da infraestrutura sem provisionar AWS.
- Revisão humana e liberação simulada reaproveitam a calculadora e os bloqueios
  do contrato sintético. O teste reservado é usado depois de congelar a versão.

## Critérios de conclusão

Notebooks executáveis em ordem com Python 3.12 e uv, chaves fora do Git,
explicações em português e identificadores em inglês. Cobrir os controles em
Python e verificar os fluxos de integração local. Distinguir testes simulados
de evidência obtida com chamadas reais nas notas de validação.
