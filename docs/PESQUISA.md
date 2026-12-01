# Pesquisa: regulação de sinistros auto no Brasil

Consulta: 1 de dezembro de 2026. Fontes institucionais e contratuais abaixo.
Esta síntese orienta o experimento; o produto fictício simplifica regras e não
representa aconselhamento jurídico nem um contrato comercial.

## O que acontece até a liberação

1. Aviso: reunir ocorrência, data, veículo, envolvidos e relato.
2. Cobertura: confrontar evento, vigência e condições da apólice.
3. Evidências: verificar documentos exigidos, vistoria, fotos e orçamento.
4. Regulação: apurar circunstâncias e verificar cobertura.
5. Liquidação: determinar prejuízo indenizável, modalidade, franquia e limites.
6. Liberação: resolver pendências e confirmar destinatário e autorizações.

A Porto apresenta aviso, vistoria e autorização do conserto. No reparo coberto,
a franquia pode ser paga pelo segurado à oficina. Na indenização integral,
a base depende do contratado; não se deve presumir 100% da FIPE para todos.
[Fluxo da Porto](https://www.portoseguro.com.br/faqs/como-funciona-o-sinistro-de-carros).

O exame de peças e mão de obra, coberturas, restrições e indenização deve seguir
a edição contratual aplicável. A seleção de itens elegíveis nesta base já vem
marcada pelo vistoriador fictício: o modelo não está realizando perícia real.
[Exemplo de condições da Porto, edição de 2025](https://www.portoseguro.com.br/content/dam/documentos/condicoes_gerais/seguro_auto/2025/Porto-Seguro-CG133.pdf).

## Parâmetros que não devem virar constantes universais

A documentação regulatória do grupo automóvel contempla modalidade, tabela,
fator de ajuste, percentual de caracterização integral, franquia e rede de
reparação. Logo, nosso desenho armazena esses valores por apólice.
[Anexo IX da Circular Susep 710/2024](https://www2.susep.gov.br/safe/scripts/bnweb/bnmapi.exe?router=upload%2F31432).

O limiar de 75%, ausência de franquia na integral e alçada de R$ 10.000 são
escolhas explícitas deste produto didático, com um caso de limiar de 70%.
A alçada não é obrigação legal nem prática universal de seguradoras.
A identificação do revisor no notebook não equivale a controle de acesso.

## Prazos e atualização das fontes

A Lei 15.040/2024 entrou em vigor em 11/12/2025. Sua disciplina distingue
manifestação sobre cobertura e pagamento. A Susep informou, em agosto de 2026,
prazos gerais de até 30 dias para regulação e, reconhecida a cobertura, até
30 dias para liquidação/pagamento. Contagem, documentos e suspensões têm
condições; não representar tudo como um contador genérico de 30 dias.
O laboratório ainda não implementa contagem de prazo regulatório.
[Lei 15.040/2024, especialmente arts. 86–87](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/lei/l15040.htm),
[Susep: vigência](https://www.gov.br/susep/pt-br/central-de-conteudos/noticias/2025/dezembro/lei-do-contrato-de-seguro-entra-em-vigor-trazendo-mais-clareza-e-seguranca-juridica-ao-mercado),
[Susep: regras de 2026](https://www.gov.br/susep/pt-br/central-de-conteudos/noticias/2026/agosto/nova-norma-do-cnsp-estabelece-regras-gerais-para-contratos-de-seguros-de-danos).

## IA: aplicações e limites

A Allianz descreve avaliação de danos por fotos com IA; a AXA descreve uso
de IA no encaminhamento de prováveis perdas totais. São relatos dos próprios
operadores, não demonstração de acurácia para nosso modelo ou para o Brasil.
[Allianz](https://www.allianz.com/en/mediacenter/news/business/it/230822_Allianz-Are-we-still-talking-about-AI-as-a-tool-of-the-future.result.html/7.html),
[AXA](https://www.axaconnect.co.uk/siteassets/commercial-lines/commercial-claims/commercial-motor/axa-commercial---enhancing-efficiency-in-total-loss-claims.pdf).

Aplicações no laboratório: extração de fatos de transcrições, consulta contratual,
identificação de pendências, recomendação e descrição do que é visualmente
observável. Cálculos e bloqueios de liberação ficam em Python. A imagem não
comprova custo, dano interno, causalidade ou fraude. Detectar um artefato em
imagem sintética não valida um detector de fraude em fotografias reais.

O art. 20 da LGPD prevê revisão de decisões tomadas unicamente por tratamento
automatizado que afetem interesses do titular, e informações sobre critérios e
procedimentos. No laboratório há revisão humana como escolha de projeto e
somente dados sintéticos.
[LGPD](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm).

## Documentação técnica

- [OpenAI: saídas estruturadas](https://developers.openai.com/api/docs/guides/structured-outputs).
- [Langfuse: experimentos e avaliadores](https://langfuse.com/docs/evaluation/get-started/offline).
- [Langfuse: instrumentação](https://langfuse.com/docs/observability/sdk/instrumentation).
