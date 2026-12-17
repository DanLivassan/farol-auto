# Imagens do experimento visual

Geradas em 01/12/2026 com a ferramenta integrada `image_gen`, sem imagens de
pessoas, documentos pessoais ou fotografias de terceiros como referência.
Arquivos em `data/images/`, copiados dos resultados originais da ferramenta.
Todos têm legenda de imagem sintética. Não são evidências de sinistro real.

| Arquivo | Controle inspecionado |
|---|---|
| onix_front.png | Para-choque e farol com danos aparentes; compatibilidade com relato dianteiro |
| creta_rear.png | Dano traseiro contradiz declaração explícita de traseira intacta |
| corolla_inconsistent.png | Roda próxima tem centros sobrepostos; capô fechado não permite avaliar motor |

Os nomes e anos no texto são declarados. A geração pode misturar características
de anos e versões; essa limitação deve ser discutida, não escondida. A rubrica
não pontua reconhecimento exato de ano ou versão. Detectar artefato não demonstra
capacidade geral de identificar imagens adulteradas. O gabarito visual contém
expectativas de quem preparou o experimento, não um laudo de especialista.

## Orientações usadas na geração

- **Onix.** Chevrolet Onix LT prateado em uma oficina brasileira, visto de frente,
  em três quartos. Dano moderado no para-choque e no farol mais próximo da câmera.
  Capô quase intacto. A imagem foi preparada para mostrar danos externos visíveis.
- **Creta.** Hyundai Creta azul visto por trás, em três quartos, com para-choque
  amassado, tampa do porta-malas deformada e lanterna quebrada. A dianteira fica
  fora do enquadramento. A traseira contradiz o relato sintético.
- **Corolla.** Toyota Corolla XEi branco com leves arranhões no para-choque e
  capô fechado. A roda dianteira mais próxima exibe dois centros no mesmo pneu,
  um artefato inserido para testar a descrição de inconsistências visuais.

As três instruções pediram imagens em paisagem, com luz natural, sem pessoas,
sem placas legíveis e com a legenda “IMAGEM SINTÉTICA — USO DIDÁTICO”.

## Registro no Langfuse

O envio automático de arquivos de imagem ao armazenamento de mídia do Langfuse
apresentou timeout na primeira validação. A versão entregue mantém o original
no repositório e registra nome e SHA-256 na geração, junto de modelo, resposta,
tokens e detalhes de uso. As imagens são enviadas à OpenAI para análise;
o Langfuse não recebe o conteúdo binário delas neste caminho.

O notebook mostra cada figura ao lado da resposta e reúne os scores em uma
tabela. Os resultados também são salvos em `results/vision/`, fora do Git.
