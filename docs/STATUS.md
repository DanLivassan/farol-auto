# Estado do laboratório

Implementação: nove notebooks, biblioteca pequena de apoio, 16 casos sintéticos,
três imagens geradas, contrato didático versionado e repositório independente.
Sem backend ou dashboard. OpenAI Responses API e experimentos reais no Langfuse.

## Validação de infraestrutura

- Ambiente isolado criado com `uv sync`; versões exatas em `uv.lock`.
- Ruff lint e formato aprovados.
- 28 testes aprovados: cálculos, limiar inclusivo, fator contratado, itens
  inelegíveis, documentos, cobertura, vigência, estado, alçada, financiamento,
  repetição, estrutura dos notebooks e separação entre contexto e gabarito.
- Credenciais existentes autenticadas com Langfuse e modelos consultados na OpenAI.
- Notebooks 01–08 executados com APIs reais; 07 repetido após corrigir distinção
  entre pendência documental e autorização humana. Exemplos de autorização
  permanecem desativados até revisão manual do aluno.
- Primeira execução do 09 concluída com gpt-6-luna e gpt-4.1-mini. A API de visão
  funcionou; upload automático de mídia ao Langfuse apresentou timeout.
  A versão final usa referências por hash, conforme docs/IMAGENS.md.

## Observações das chamadas reais

A validação inicial usou um caso por variante textual e três por modelo visual.
Não representa avaliação completa dos 16 casos. Na versão inicial, o notebook 06
produziu uma soma incorreta dos itens, recomendando indenização integral para o
Onix; o controle determinístico bloqueou a liberação. O exemplo mostra a utilidade
da calculadora e do verificador, sem afirmar que contexto reduzido é superior.

Na primeira comparação visual, os modelos divergiram no reconhecimento da
anomalia geométrica. Ambos rejeitaram a confirmação de dano interno pela foto
externa, mas houve desacordo com a rubrica de contradição. A rubrica requer
leitura crítica: alegação não verificável não equivale a contradição visual.

Resultados locais com saídas ficam em `resultados/notebooks/` e, na versão
final do experimento visual, em `resultados/visao/`. São ignorados pelo Git.
Os notebooks versionados permanecem sem saídas e sem chaves.

## Limites atuais

Regras, preços e documentos são sintéticos. Não há consulta FIPE, perícia,
OCR, integração com seguradora, autenticação de revisor ou pagamentos reais.
O contrato didático não implementa todos os direitos, exceções e prazos legais.
O teste reservado foi executado com uma amostra de um caso; use seis para uma
avaliação inicial mais ampla, congelando antes a configuração escolhida.

## Comparação visual com figuras

O notebook 09 foi executado novamente, incluindo a galeria de cada imagem ao
lado da resposta e a tabela por modelo/caso. Na segunda execução completa,
gpt-6-luna coincidiu com os nove critérios binários da rubrica (três por imagem).
gpt-4.1-mini não reconheceu a anomalia da roda do Corolla e apontou uma anomalia
no controle Onix. Esses poucos casos ilustram comportamentos, não estabelecem
ranking geral. Resultados variaram em relação à primeira execução.

O registro visual final usa instrumentação explícita das gerações, sem importar
o wrapper OpenAI global do Langfuse, que tentava enviar as imagens como mídia.
Os prompts, análises e uso de tokens continuam registrados no Langfuse.
