# Prompts da sessão (registro de origem dos pedidos)

Pedidos recebidos na conversa atual (sessões 12–13, 2026-11-22 a 2026-11-27). Os textos completos ficaram no histórico
da conversa; aqui fica o resumo de cada um com os requisitos que viraram tarefas (`TAREFAS_MESTRE.md`). Pedidos de
conversas anteriores estão resumidos em `ESTADO_ATUAL.md` e nos documentos de `Docs/sistemas/`.
Novos prompts: acrescentar no fim com o próximo número.

| ID | Data | Pedido (resumo) | Tarefas |
|---|---|---|---|
| P-01 | 22/11 | Kael definitivo com MetaHuman (pele clara, olhos azuis, cabelo cacheado preto com degradê, barba curta; armadura preta/prateada original; espada azul; 17 testes; LODs) | T-001, T-021, T-032 |
| P-02 | 22/11 | Cabelo do Kael: Broccoli Fade 2 (Fab) | T-001 |
| P-03 | 22/11 | Expansão do mundo ×4 (8 km), World Partition, PCG, HLOD, mapa mundial | T-007, T-05A |
| P-04 | 22/11 | Parallax no terreno | T-007 |
| P-05 | 22/11 | Fauna e flora; screenshots por região; regiões conectadas | T-007, T-051 |
| P-06 | 22/11 | Animações de espada criadas no projeto | T-002 |
| P-07 | 22/11 | Integração do pacote de 573 animações (manifesto, mapeamento, relatórios) | T-042, T-002 |
| P-08 | 22/11 | Testar no mundo 8 km | T-002 |
| P-09 | 22/11 | Lâmina e tempo (acerto pela lâmina) | T-003, T-043 |
| P-10 | 22/11 | Rastro azul Niagara | T-004 |
| P-11 | 22/11 | Sistema avançado de combate (fases, combos, esquivas, traces, identidade por classe, Niagara, GAS/Montages/Motion Warping) | T-003, T-043, T-044 |
| P-12 | 22/11 | Rastro na área e nos poderes do Kael | T-004, T-082 |
| P-13 | 22/11 | Aprimorar HUD | T-005 |
| P-14 | 22/11 | Poderes do Kael com mais efeitos azuis; Spline VFX e Good SKY | T-082, T-024 |
| P-15 | 22/11 | Esqueleto das mãos e dedos do Kael | T-032 |
| P-16 | 22/11 | HUD Premium (20 elementos, layouts por câmera, Android adiado) | T-080, T-081 |
| P-17 | 22/11 | Cidades seguras com NPCs femininas; cidade cyberpunk subterrânea; vegetação realista por bioma (PCG, otimização, testes) | T-033, T-055, T-052, T-053 |
| P-18 | 23/11 | Overgrown Factory para a cidade abandonada | T-056 |
| P-19 | 23/11 | Mapa de 20 km com praias nas bordas | T-054 |
| P-20 | 23/11 | Documentação Visual PC (Doc 01, 17 páginas) como referência permanente | todas; T-011, T-004, T-061, T-080 |
| P-21 | 23/11 | Documentação Complementar 02 (Blender + Unreal, castelos, sistema celeste) | T-050, T-059, T-012 |
| P-22 | 26/11 | Sistema completo de áudio (web → Unreal, Fab grátis, ElevenLabs sem gastos) | T-090 |
| P-23 | 26/11 | Clima dinâmico (WeatherManager, 14 estados, materiais, áudio, regiões) | T-070 |
| P-24 | 23/11 | Implementar todos os pacotes do Fab, prioridade vegetação e grama | T-051, T-052 |
| P-25 | 23/11 | Trocar árvores de polígono pelo pacote realista; tirar as antigas; colocar na floresta | T-051 |
| P-26 | 26/11 | Sistema avançado de árvores (AAA) e árvores com Nanite | T-053 |
| P-27 | 26/11 | Grama como as imagens de referência (folhas finas, densa, verde viva) | T-052 |
| P-28 | 26/11 | Armadura do Kael com mais polígonos e acabamento AAA, preservando o design | T-021 |
| P-29 | 26/11 | Idle com variações; sacar/guardar espada automático | T-040, T-041 |
| P-30 | 26/11 | Auditoria do elenco e classes do jogo web | T-030 |
| P-31 | 26/11 | Elenco completo com Sera (Maga Sacerdote), Drako, Lyra, Orion | T-031 |
| P-32 | 26/11 | Central de tarefas; Pacote 03 de texturas PBR; armadura de referência para o Meshy | T-010, T-020, T-022 |
| P-33 | 27/11 | Trocar a espada do Kael pela Azure Nightblade (Meshy GLB) e partículas azuis em volta, parada e em movimento | T-023, T-024 |
| P-34 | 27/11 | Peças da armadura do Kael em partes (`Sprites Amardura Kael.zip`: 5 GLB + 2 imagens das mãos) | T-021 |
| P-35 | 27/11 | Nanite Foliage, Nanite Assemblies, Nanite Skinning, PVE e Dynamic Wind: auditar o que existe na 5.8.4 instalada e implementar (C++/HLSL/Python/Blueprints; sem migrar versão) | T-051, T-053, T-058 |
| P-36 | 27/11 | Todos os NPCs humanos com MetaHuman (tutorial oficial da Epic "Build an Unreal Engine NPC using MetaHuman"), estrutura reutilizável, níveis de detalhe para multidões | T-033, T-037 |
| P-37 | 27/11 | Personagens jogáveis com MetaHuman no padrão do Kael (Drakos, Lyra, Orion, Sera + outros da auditoria): rosto próprio, armaduras em partes, armas e sockets, sacar/guardar, animações e VFX por classe, seleção de personagem, Character Creator, salvamento; `DOCUMENTACAO_PERSONAGENS_JOGAVEIS_METAHUMAN.md` | T-030, T-031, T-038 |

| P-38 | 27/11 | Imagem de referência dos jogáveis: Drako, Lyra, Orion e Sera (composição com quatro) | T-031, T-038 (`Docs/sistemas/REFERENCIA_VISUAL_ELENCO.md`) |
| P-39 | 27/11 | Idles completos de todos os jogáveis (exploração, variações, personalidade, combate), sacar/guardar arma sem quebrar combos, rosto MetaHuman, cabelo/roupas; `DOCUMENTACAO_IDLE_E_ANIMACOES_PERSONAGENS.md` | T-040, T-041 |
| P-40 | 27/11 | Arrumar problemas de cair do mapa | T-062 |
| P-41 | 27/11 | Mundo do tamanho de The Witcher 3; visão do horizonte de qualidade; cidade subterrânea cyberpunk | T-054, T-063, T-055 |
Reenvio em 27/11: P-22, P-23, P-26, P-30, P-31, P-32, P-35 e P-36 foram colados de novo juntos; sem requisitos novos.

## Conflitos registrados
- P-19 (mapa 20 km) × Doc 02 §9.2 (não expandir antes do vertical slice): o usuário decidiu **vertical slice primeiro**.
- P-31 cita "Drako": no jogo web o nome é **Drakos**. A referência visual dos quatro (com a Sera) chegou em P-38.
- P-38 rotula Drako como **Guardião Arcano** e com dois martelos; P-31/P-37 pedem para não convertê-lo automaticamente
  e falam em martelo e machado: decidir pela auditoria do web (T-030).
- P-25 (tirar árvores antigas) × regra "preservar originais": os arquivos do kit original ficam no projeto; só saem do
  mapa de 8 km.
- P-32 cita o Pacote 03 (PDF/ZIP de texturas): não encontrado no projeto nem na área de trabalho.
- P-41 (mundo do tamanho de The Witcher 3) muda a decisão anterior "vertical slice primeiro": feito como mapa NOVO
  `L_Eclipse_Mundo_20k` (~19,8 km, ~126 km² de terra); o mundo de 8 km fica intacto.
