# TAREFAS MESTRE — Eclipse Zero (central criada em 2026-11-27)

Painel principal. Estados: NÃO INICIADA · EM ANÁLISE · AGUARDANDO DEPENDÊNCIA · EM IMPLEMENTAÇÃO · EM TESTE ·
CONCLUÍDA E VALIDADA · BLOQUEADA · PENDENTE DE RECURSO. Só é "validada" com teste no jogo/editor e evidência.
Origem dos pedidos: `PROMPTS_SESSAO.md` (P-xx). Requisitos detalhados: `BACKLOG_COMPLETO.md`. Dependências:
`MAPA_DE_DEPENDENCIAS.md`. O que foi feito: `REGISTRO_DE_IMPLEMENTACAO.md`. Testes: `RELATORIO_DE_TESTES.md`.
**Cada detalhe de cada prompt (146 itens, estado e evidência): `CHECKLIST_DETALHADO.md`.**
Escopo atual: **somente Windows PC** (P-20/P-21). Ordem: Doc 01/02 (baseline → vertical slice → validação → expansão).

## Em andamento (ordem de execução)
| ID | Tarefa | Origem | Estado | Critério de conclusão |
|---|---|---|---|---|
| T-062 | Não cair do mapa: segurar o herói até o chão carregar (nascer, save, porta, renascer), resgate ao atravessar o chão/afundar/queda longa | P-40 | EM TESTE (`UEZFallGuardComponent` compilado) | teste no PIE: nascer, teleporte longe, sob o chão, oceano |
| T-052 | Grama como a referência (folhas finas individuais, densa, verde viva, Two Sided Foliage, vento, níveis Baixo–Ultra) | P-27 | EM ANÁLISE (Landscape Grass funcionando com gramas do Quarry/StyleHex; falta malha de folhas finas verdes) | primeiro plano com folhas individuais, sem chão aparecendo; fotos 1080p/1440p |

## Fila (por fase)
| ID | Tarefa | Origem | Estado | Depende de |
|---|---|---|---|---|
| T-011 | Baseline de desempenho PC (1440p ✅ GPU 5,7 ms; 1080p inválida, refazer com só um processo) | P-20 | EM TESTE | — |
| T-012 | Conexão Unreal MCP (recusava conexão; trabalho feito por Python remoto) | P-20, P-21 | EM ANÁLISE | — |
| T-020 | Pacote 03: 18 texturas PBR (medievais e cyberpunk), fichas em PDF e ZIP | P-32 | PENDENTE DE RECURSO (pacote/documento não encontrado no projeto nem na área de trabalho) | arquivos do usuário |
| T-021 | Armadura do Kael em alta densidade e **peças novas em partes** (`Data/Kael/Armadura_Partes`: colete de couro, casaco longo, calça tática, manoplas E/D — GLB ~14 MB cada; imagens das mãos): inspecionar no Blender, ajustar ao corpo/esqueleto do Kael, pesos, LODs; preservar a identidade preta/prateada com azul | P-28, P-34 | NÃO INICIADA (recursos recebidos) | — |
| T-022 | Armadura de referência só a armadura, para gerar no Meshy | P-32 | PENDENTE DE RECURSO (imagem/vídeo da armadura de referência) | arquivo do usuário |
| T-030 | Auditoria do elenco e classes do jogo web (todos os personagens, incl. Sera) → `DOCUMENTACAO_ELENCO_E_CLASSES.md` | P-30, P-31 | NÃO INICIADA | — |
| T-031 | Integrar Drakos, Lyra, Orion e Sera (Maga Sacerdote) com armas, animações, habilidades | P-31 | AGUARDANDO DEPENDÊNCIA | T-030 (referência visual dos 4 recebida em 27/11: `Docs/sistemas/REFERENCIA_VISUAL_ELENCO.md`) |
| T-038 | Personagens jogáveis MetaHuman no padrão do Kael: Drakos (martelo/machado), Lyra (arco), Orion (adagas), Sera (Maga Sacerdote, cajado) e outros da auditoria; rosto próprio, armaduras, sockets, animações, VFX por classe, seleção, Character Creator, save | P-37, P-31, P-38 | AGUARDANDO DEPENDÊNCIA | T-030 (referência visual recebida) |
| T-032 | Mãos e dedos do Kael (`kael_rig` só tem `hand_r`) | P-15 | NÃO INICIADA | — |
| T-033 | NPCs femininas em todas as cidades seguras; corrigir corpos trocados e moradores duplicados | P-17 | EM ANÁLISE (auditoria feita) | cidades no mundo 8 km |
| T-058 | Auditoria e uso de Nanite Foliage / Assemblies / Skinning / PVE / Dynamic Wind na 5.8.4 instalada | P-35 | EM IMPLEMENTAÇÃO (Nanite Foliage e Dynamic Wind funcionando e medidos; faltam Assemblies, protótipos incl. árvore mágica, grama/arbustos no vento do jogo) | — |
| T-037 | Sistema de NPCs MetaHuman (tutorial Epic): base reutilizável, rostos/roupas variados, LOD para multidões, rotinas | P-36 | NÃO INICIADA | T-033, T-030 |
| T-040 | Idles de todos os jogáveis: exploração com respiração/olhar/peso, variações por temporizador, personalidade por personagem, idle de combate, rosto MetaHuman | P-29, P-39 | NÃO INICIADA | — |
| T-041 | Sacar/guardar arma automático por personagem (sem guardar no meio do combo, cancela ao atacar, sockets reais, sem arma duplicada) | P-29, P-39 | NÃO INICIADA T-023 |
| T-054 | Mundo do tamanho de The Witcher 3: `L_Eclipse_Mundo_20k` (19,8 km de lado, 125,6 km² de terra; perfil `mundo=20k`) | P-19, P-41 | EM IMPLEMENTAÇÃO (relevo, pesos, rios, estradas e 1.758 blocos de flora gerados em `Data/Mundo20k`) | mapa criado, flora/fauna/água/início, teste no jogo e desempenho |
| T-063 | Horizonte de qualidade: HLOD refeito com a vegetação nova, alcance de carga medido/ajustado (`ez` ConfigureStreaming), distâncias de LOD | P-41 | EM IMPLEMENTAÇÃO (HLOD do 8 km em construção; alcance atual 768 m, célula 252 m) | fotos do horizonte antes/depois e 1440p |
| T-055 | Metrópole Tecnológica subterrânea (9 zonas do original sob a caverna, neon, vapor, estruturas e 68 torres do original, praça com coluna holo, porta superfície ↔ Praça Central) | P-17, P-41 | EM IMPLEMENTAÇÃO (v3 iluminada e testada: entrar/sair ok, fotos `Docs/Evidencias/Metropole/v3_*`; faltam moradores, metro_pub, Cofre Ômega, desempenho — `Docs/sistemas/METROPOLE_SUBTERRANEA.md`) | moradores e Cofre Ômega depois |
| T-042 | Pacote de 573 animações | P-11 | PENDENTE DE RECURSO (não está no disco nem no Fab) | arquivos do usuário |
| T-043 | Parry, ataque aéreo, esquiva direcional, motion warping, root motion | P-09, P-11 | NÃO INICIADA | — |
| T-044 | Niagara e áudio sincronizados por Animation Notify; faíscas no impacto | P-20 | NÃO INICIADA | T-004 |
| T-004 | Rastro da espada em Niagara (curvo, translúcido, sem placa sólida) | P-20 | EM ANÁLISE (hoje malha procedural translúcida) | — |
| T-050 | Vertical slice: planalto norte (Velmora + Aurora + cachoeira), castelo modular explorável (Blender), torre no horizonte, vila, Kael | P-20, P-21 | NÃO INICIADA | T-051, T-052, T-057, T-059 |
| T-053 | Sistema avançado de árvores (biblioteca de espécies, Nanite Foliage avaliado, vento, LODs, níveis de qualidade, área de demonstração) | P-26, P-25 | NÃO INICIADA | T-051 |
| T-056 | Cidade abandonada com Overgrown Factory | P-18 | NÃO INICIADA | T-050 |
| T-057 | Texturas PBR reais no terreno (Quarry, Coastal, Iceland); tirar o areal do centro de Velmora | P-20 | NÃO INICIADA | — |
| T-059 | Sistema celeste (planeta + luas, órbitas aparentes) | P-21 | NÃO INICIADA | — |
| T-05A | Reconstruir cidades no mundo 8 km | P-03 | NÃO INICIADA | T-050 |
| T-060 | Escalabilidade Low → Ultra (grama, árvores, sombras, clima) | P-20, P-27, P-26 | NÃO INICIADA | T-052, T-053 |
| T-061 | Borrão do Kael em movimento (motion blur/TSR) | P-20 | NÃO INICIADA | — |
| T-070 | Clima dinâmico (14 estados, nuvens, luz, neblina, chuva/tempestade/raios, neve, poeira, vento, terreno molhado/poças/neve, regiões por bioma, abrigo, qualidade 0–3, comandos `weather.*`) | P-23 | EM IMPLEMENTAÇÃO (8/21 itens validados com fotos; faltam vegetação/construções na MPC, trovão, Data Asset, save, benchmark — `Docs/sistemas/DOC_CLIMA_DINAMICO.md`) | relógio do mundo (existe) |
| T-080 | HUD Premium (20 itens, layouts terceira pessoa/isométrico) | P-16, P-20 | EM ANÁLISE (HUD do original portada) | T-082 |
| T-081 | Menu: Créditos; "Continuar" só com save | P-20 | NÃO INICIADA | — |
| T-082 | Sistema de poderes do Kael (habilidades ativas do original) | P-14 | NÃO INICIADA | — |
| T-090 | Sistema de áudio completo (inventário do web, migração, AudioManager, classes/submixes, Fab grátis, ElevenLabs sem gastar créditos) | P-22 | NÃO INICIADA | — |
| T-100 | Builds Windows Development/Shipping e relatório | P-20 | NÃO INICIADA | fases anteriores |

## Concluídas e validadas (resumo; detalhes no REGISTRO)
| ID | Tarefa | Evidência |
|---|---|---|
| T-023 | Espada do Kael → Azure Nightblade (mão/costas alinhadas pela guarda, janela do corte remedida, acerto pela lâmina testado) | `Docs/Evidencias/Espada/`, `TESTES_COMBATE.md` |
| T-024 | Partículas azuis em volta da espada, parada e em golpe (Spline VFX Magic ao longo da lâmina) | `Docs/Evidencias/Espada/aura_azul_*.png` |
| T-051 | Árvores realistas no mundo 8 km (sem low-poly), folhas (Nanite Foliage), vento (Dynamic Wind), 60 fps em 1440p na floresta | `Docs/Evidencias/Mundo8k/bioma_*.png`, `floresta_realista_3_pie_folhas.png`, `Docs/sistemas/DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md` |
| T-001 | Kael MetaHuman definitivo (pele clara, olhos azuis, Broccoli Fade 2 preto) | `Docs/Evidencias/Kael_Rosto/kael_def_tres.png` |
| T-002 | Animações de captura (Paragon) e combos do Kael | `Docs/Evidencias/Combate/combos_8k.png` |
| T-003 | Acerto pela lâmina (amostrador 120 Hz) e tempo do golpe | `Docs/Evidencias/Combate/lamina_acertos.png` |
| T-005 | HUD do original portada (vitais, radar, combo) | `Docs/Evidencias/HUD/` |
| T-006 | Grama da paisagem gerando no jogo (Landscape Grass Type) | `Docs/Evidencias/Mundo8k/grama_velmora6_jogador.png` |
| T-007 | Mundo de 8 km (relevo, água, caminhos, fauna) | `Docs/sistemas/MUNDO_8K.md` |
