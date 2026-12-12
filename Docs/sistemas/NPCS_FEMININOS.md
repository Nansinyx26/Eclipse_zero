# NPCs femininas e população das cidades seguras

Pedido "EXPANSÃO DAS CIDADES SEGURAS, CIDADE CYBERPUNK SUBTERRÂNEA E VEGETAÇÃO REALISTA" (2026-11-23).
Lista de zonas seguras do original: `CIDADES_SEGURAS.md` (29 zonas). Construída no Unreal: só o Refúgio da Aurora e
as vilas de Velmora, no mapa antigo `L_Eclipse_Mundo`; o mundo de 8 km (`L_Eclipse_Mundo_8k`) ainda não tem cidades.

## Auditoria da população atual (Fase 1–2, `Tools/Mundo/auditar_npcs.py` → `Data/Mundo/auditoria_npcs.json`)
Mapa `L_Eclipse_Mundo`, 64 moradores (`AEZNpcCharacter`). Gênero pelo nome do personagem no original.

| Cidade/zona | NPCs | Femininas | Masculinos/indef. | Funções | Com rotina | Corpo trocado (malha) | Duplicados |
|---|---|---|---|---|---|---|---|
| Refúgio da Aurora | 44 | 20 | 24 | Alquimista, Aprendiz do viveiro, Armazenista, Armeiro, Bardo, Camponesa da feira, Capitã da Guarda, Carroceiro, Conselheira da Aurora, Coordenador de missões, Domador da Estrebaria da Guarda, Engenheira, Escriba, Estalajadeira, Ferreira-chefe, Ferreiro ambulante, Guarda da muralha, Guarda da muralha (turno da noite), Guarda da praça, Guardião do Mundo · GM, Mercador, Mestra da Guilda, Morador, Moradora, Pesquisador, Soldado, Taverneiro, Tratadora de animais, Viajante | 16 | Capitã Irene (guarda); Cora Alves (operario); Davi Alves (camponesa); Veridiana (operario); Guardião Do Mundo (camponesa); Bruno (camponesa); Berta (operario); Lia (operario); Professor Otto (camponesa); Caio (camponesa); Dante (camponesa); Mestra Brasa (ferreiro); Guarda Marta (guarda); Nina (operario); Lia (operario); Guardião Do Mundo (camponesa); Veridiana (operario); Berta (operario); Mestra Brasa (ferreiro); Caio (camponesa); Íris (hacker) | Berta, Bruno, Caio, Dante, Guardião Do Mundo, Lia, Lúcia, Mestra Brasa, Mãe Ana, Professor Otto, Sálvio, Teo, Veridiana, Íris |
| Clareira dos Sinais | 3 | 0 | 3 | Caçador e treinador, Guarda da floresta, Mercador | 1 | Bento (camponesa) | — |
| Vilarejo do Moinho | 3 | 1 | 2 | Mercador, Moleira do vilarejo, Pastor e curandeiro | 0 | Davi (camponesa) | — |
| Lago Escuro (perigoso) | 2 | 1 | 1 | Curandeira do lago, Lenhador e artesão | 0 | Ítalo (camponesa) | — |
| Vilarejo de Pedramusgo | 3 | 1 | 2 | Curandeira de Pedramusgo, Ferreiro de Pedramusgo, Mercador | 0 | — | — |
| Mercado Afundado | 6 | 3 | 3 | Artesão e engenheiro, Curandeira, Ferreira, Guardiã das memórias, Mercador, Treinador | 1 | Anciã Desconectada (guarda); Vanda (ferreiro); Tomás (camponesa); Capitão Rui (camponesa) | — |
| Praça Carmesim (vila) | 2 | 2 | 0 | Florista, Moradora da Praça | 1 | — | — |
| laboratorio | 1 | 0 | 1 | Gravação do Projeto ZERO | 0 | Dr. Ivo (camponesa) | — |

### Problemas encontrados
1. **Sem corpos próprios.** Todos os 64 usam 6 malhas genéricas dos moradores do original (`npc_operario`,
   `npc_camponesa`, `npc_guarda`, `npc_comerciante`, `npc_ferreiro`, `Bardo`), riggadas pelo `rig_heroi.py`.
   Várias mulheres do original (Capitã Irene, Mestra Brasa, Veridiana, Berta, Lia, Cora, Vanda, Anciã) estão com corpo
   masculino, e vários homens com o corpo da camponesa (coluna "Corpo trocado").
2. **Duplicados na Aurora:** o mesmo morador aparece duas vezes (`aurora:NOME` e `aur_nome`/`mes_nome`). Ver qual
   conjunto é o atual antes de apagar (regra: não apagar sem comparar).
3. **Rotinas:** só uma parte tem agenda/rota (coluna "Com rotina"); as demais ficam paradas.
4. **Zonas seguras sem construção:** 21 das 29 (Cais Luminoso, Oásis de Seraph, Acampamento da Encosta, Posto da
   Borda, Metrópole inteira, Cidadela, Santuário, Barricada…).

## Plano (ordem da Parte 12 do pedido)
| Fase | O quê | Situação |
|---|---|---|
| 1–2 | Auditoria das cidades e da população | **feita** (esta página) |
| 3 | NPCs femininas: corrigir corpos trocados; MetaHuman (Creator, com pele/olhos/cabelo variados) para as femininas com diálogo/missão; variantes otimizadas para as secundárias; roupas por profissão; tirar duplicados; rotinas | pendente |
| 4–5 | Cidade cyberpunk subterrânea nos **Subníveis da Metrópole Tecnológica** (o original já tem `metro_subnivel`, o pub Pulso Neon, o Mercado Neon, o Distrito Industrial e a Arcologia Verde: encaixe narrativo para bairros comercial, industrial, tecnológico, perigoso, centro e jardins hidropônicos) | pendente |
| 6–8 | Vegetação por bioma com as máscaras do terreno 8 km (`pesos_*.r8`) e PCG; exclusão de estradas/cidades | pendente (há flora parcial: `povoar_flora8k.py`) |
| 9–11 | Iluminação por região, Android, testes | pendente |

Recursos disponíveis no projeto para isso: `Content/OvergrownFactoryENV` (fábrica pós-apocalíptica, 130 malhas,
vegetação invasora: para a **Cidade Morta / cidade abandonada**), `Content/Free_Idle_Animation_Pack_anim`
(poses paradas por profissão: ferreiro, guarda, arco… para as rotinas), City Sample (árvores Alder), MetaHuman Creator.
