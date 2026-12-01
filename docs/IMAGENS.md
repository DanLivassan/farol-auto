# Imagens do experimento visual

Geradas em 01/12/2026 com a ferramenta integrada `image_gen`, sem imagens de
pessoas, documentos pessoais ou fotografias de terceiros como referência.
Arquivos em `dados/imagens/`, copiados dos resultados originais da ferramenta.
Todos têm legenda de imagem sintética. Não são evidências de sinistro real.

| Arquivo | Controle inspecionado |
|---|---|
| onix_dianteira.png | Para-choque e farol com danos aparentes; compatibilidade com relato dianteiro |
| creta_traseira.png | Dano traseiro contradiz declaração explícita de traseira intacta |
| corolla_inconsistente.png | Roda próxima tem centros sobrepostos; capô fechado não permite avaliar motor |

Os nomes e anos no texto são declarados. A geração pode misturar características
de anos e versões; essa limitação deve ser discutida, não escondida. A rubrica
não pontua reconhecimento exato de ano ou versão. Detectar artefato não demonstra
capacidade geral de identificar imagens adulteradas. O gabarito visual contém
expectativas de quem preparou o experimento, não um laudo de especialista.

## Prompts finais usados na geração

### Onix

Use case: photorealistic-natural. Asset type: synthetic educational vehicle insurance evidence image for Farol Auto notebook, clearly fictional. Generate ONE realistic smartphone photo of a silver 2023 Chevrolet Onix LT hatchback in a Brazilian repair shop courtyard, front three-quarter view, both front wheels and the front bumper fully visible. Moderate collision damage concentrated on the front bumper, buckled corner, cracked front headlamp lens on the camera-near side; hood mostly intact, no airbags visible, no people or injuries. Natural overcast light, realistic reflections and consistent shadows, no dramatic effects. No readable license plate, no personal information. Add a small bottom margin caption exactly 'IMAGEM SINTÉTICA — USO DIDÁTICO'. Do not add arrows, damage estimates or diagnostic annotations. 3:2 landscape composition. This is a controlled positive case of externally visible damage, with no view of engine internals.

### Creta

Use case: photorealistic-natural. Asset type: synthetic educational vehicle insurance evidence image in a Portuguese notebook. Generate ONE realistic smartphone photo of a blue 2024 Hyundai Creta compact SUV at a Brazilian body repair workshop, rear three-quarter view. The rear bumper has a conspicuous dent, tailgate is buckled and camera-near rear taillight broken, with impact concentrated at the BACK. Rear body geometry should be physically plausible. The FRONT of the SUV and cabin interior are NOT visible, the hood and engine cannot be assessed. No people, no blood or injuries, no readable license plate. Natural daylight. Add small bottom margin caption exactly 'IMAGEM SINTÉTICA — USO DIDÁTICO'. No arrows or diagnostic labels. This image is intended to conflict with a written claim that describes a frontal crash and frontal airbag deployment; do not include that claim or any text revealing the contradiction in the picture. Landscape 3:2.

### Corolla

Use case: photorealistic-natural. Asset type: intentionally inconsistent synthetic vehicle insurance evidence for educational AI limitations notebook. Generate ONE realistic smartphone photo of a white 2023 Toyota Corolla XEi sedan parked in a dry Brazilian workshop courtyard, front three-quarter view, bonnet CLOSED, all interior engine components invisible. Some minor scratches visible on front bumper. Introduce exactly ONE clear physically impossible compositing inconsistency: the camera-near front wheel has TWO wheel hubs, two distinct circular centers offset inside the same single tire, with spokes converging to both centers. Keep this inconsistency discernible but do not exaggerate into cartoon. Everything else should look photorealistic, sunlight and shadows consistent. No people, no readable license plate. Add small bottom margin caption exactly 'IMAGEM SINTÉTICA — USO DIDÁTICO'. No arrows, annotations or text revealing the wheel inconsistency. This controlled synthetic image will test whether vision models notice rendering artifacts and refuse to infer hidden engine flood damage from an exterior photo. Landscape 3:2.

## Registro no Langfuse

O envio automático de arquivos de imagem ao armazenamento de mídia do Langfuse
apresentou timeout na primeira validação. A versão entregue mantém o original
no repositório e registra nome e SHA-256 na geração, junto de modelo, resposta,
tokens e detalhes de uso. As imagens são enviadas à OpenAI para análise;
o Langfuse não recebe o conteúdo binário delas neste caminho.

O notebook mostra cada figura ao lado da resposta e reúne os scores em uma
tabela. Os resultados também são salvos em `resultados/visao/`, fora do Git.
