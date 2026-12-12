# Tabela de paridade: Eclipse Zero web × Unreal

Critério: só é ✅ quando o **comportamento** funciona e foi testado (não basta a aparência).
Situação: ✅ migrado e testado · 🟡 parcial · ⬜ não iniciado. Dados do original em `Data/WebExport/` (estáticos) e
`Data/WebExport/runtime/` (lidos do jogo rodando: `Tools/Extracao/extrair_runtime_web.mjs`).
Detalhe de cada sistema (como funciona, onde, dados, reconstrução, recursos, teste): `Docs/MIGRACAO_SISTEMAS.md`.

## Telas e menus
| Funcionalidade original | Comportamento original | Implementação na Unreal | Recursos necessários | Situação | Resultado dos testes |
|---|---|---|---|---|---|
| Tela inicial / menu principal | Jogar, mundo aberto, personagens, configurações, salvamentos | `UEZMainMenuWidget`, `L_MenuPrincipal` | UMG | 🟡 Novo jogo, Continuar, Sair | ✅ PIE (menu, Continuar) |
| Elenco (seleção de herói) | 5 heróis, desbloqueio por capítulo, prévia 360° | Elenco no menu | Retratos, prévia 3D | 🟡 seleção + bloqueio; sem prévia 3D | ✅ PIE (Kael/Orion, bloqueados) |
| Criação de personagem | 33 campos, peças GLB, prévia 3D com giro/zoom/poses, 5 classes, nome validado | Criador UMG + personagem modular | 227 GLB da criação, 26 cabelos, 17 barbas, esqueleto comum | ⬜ | — |
| Lista de personagens da conta | Jogar, editar, excluir, criar | Tela de perfis + `SaveGame` por personagem | — | ⬜ | — |
| Menu de pausa | Continuar, câmera, mundo aberto, salvar, configurações, sair | Widget de pausa | UMG | ⬜ | — |
| Configurações | Gráficos, áudio, idioma, controles (diagnóstico, sensibilidade, zona morta, vibração), falas | `GameUserSettings` + telas | UMG, Scalability | ⬜ | — |
| Salvamentos (5 espaços) | Lista, carregar, apagar, reserva automática | `UEZSaveSubsystem` (5 espaços + reserva) + tela | UMG | 🟡 lógica pronta; tela só F5/F9 | ✅ PIE (salvar/carregar) |
| HUD | Vida, energia, fúria, combo, habilidades com recarga, retrato, arma, avisos, mapa | `UEZHUDWidget` | Retratos, ícones | 🟡 vida, energia, XP, nível, golpe, mensagens | ✅ PIE |
| Árvore de habilidades (Tab) | 4–5 árvores por herói, pontos, redistribuição | Tela + `UEZProgressionComponent::LearnSkill` | `SKILLS`, `skilltrees.js` | ⬜ (lógica de pontos pronta) | — |
| Mochila (B) | Relíquias, ofícios, diário, campanhas | `UEZInventoryWidget` | Ícones | 🟡 células, armas, cápsulas, relíquias | ✅ PIE |
| Arsenal / equipamento | Armas e armaduras por herói, prévia vestida | Tela de equipamento | GLB armas/armaduras | 🟡 equipar arma | ✅ PIE (troca de estilo) |
| Loja / mercadores | Comprar e vender (itens, pets, montarias) | `UEZShopWidget` + `EZRelics` (estoque `mulberry32` do original) | `WORLD_ATRIB`, raridades | 🟡 relíquias e cápsulas (sem pets/montarias/reputação) | ✅ PIE (comprar, vender, salvar) |
| Fabricação / ofícios | Receitas, materiais, ofícios | Sistema de receitas | Tabelas | ⬜ | — |
| Mapa mundial (M) | Regiões, cidades, marcadores, descoberta, posição, viagem | Mapa UMG sobre o mundo World Partition | `WORLD_REGIONS`, arte do mapa | ⬜ | — |
| Diário de missões (Y) | Missões ativas, objetivos | Tela de missões | `QuestSystem` | ⬜ | — |
| Telas de história | Páginas dos capítulos, recrutamento, finais | Telas UMG + sequências | Arte de `backgroundstory/` | ⬜ | — |
| Tela de queda | Volta ao início do setor | Volta ao PlayerStart | — | 🟡 texto "VOCÊ CAIU" + volta | ✅ PIE |
| Controles de toque | Joystick, botões de golpe/esquiva/poderes, AURORA, 3D | UMG mobile + Enhanced Input | — | ⬜ | — |

## Jogo
| Funcionalidade original | Comportamento original | Implementação na Unreal | Recursos necessários | Situação | Resultado dos testes |
|---|---|---|---|---|---|
| Movimento, pulo, esquiva | Ficha por herói; esquiva invencível 0,22 s | `AEZHeroCharacter` | — | ✅ | ✅ PIE (funções) · ⬜ teclas físicas |
| Câmera isométrica / 3ª pessoa | V alterna, Z/C giram, roda aproxima | SpringArm | — | ✅ | ✅ PIE |
| Golpes e combos | 65 golpes, combos por herói, carga, buffer | `UEZCombatComponent`, `DT_Attacks`, `DT_Combos` | — | ✅ corpo a corpo | ✅ PIE |
| Projéteis | Flechas, tiros, orbes, lâminas fantasmas | `AEZProjectile` | `js/projectiles.js` | ⬜ | — |
| Defesa, aparar, contra-ataque | Shift, 25% de dano, aparar no início | Combate | — | ⬜ | — |
| Habilidades 1–4, suprema, granada | Custo, recarga, efeitos por classe | GAS + Niagara | `ABILITIES`, `ABILITY_DEFS` | ⬜ | — |
| Inimigos (5 tipos + 19 variantes) | IA própria, traços | `AEZEnemyCharacter`, `DT_Enemies` | GLB lobos/criaturas | 🟡 IA do Rastejador (lobos) | ✅ PIE |
| Chefes | 11 chefes regionais + NEXUS | Subclasses de inimigo | `BOSS_MOVES` | ⬜ | — |
| XP, nível, pontos | `PROG` | `UEZProgressionComponent` | — | ✅ | ✅ PIE |
| Heróis jogáveis | 5 com kit próprio | `DA_Hero_*` | GLB + rigging | 🟡 5 jogáveis; só Kael animado | ✅ PIE |
| Classes do personagem criado | Lutam como o herói-base | `PERS_CLASSES` → ficha | — | ⬜ | — |
| Armas visíveis (mão/costas, sacar/guardar) | Encaixes por arma | Soquetes no esqueleto | `DT_Weapons` (comprimento/empunhadura) | ⬜ | — |
| Armaduras visíveis | 4 por herói + 36 especiais + Exoesqueleto | Troca de malha/material | 68 GLB (rigging) | ⬜ | — |
| Peças do conjunto (capuz, luvas, botas, calças, capa) | Criação: 7 peças vestidas | Personagem modular | GLB da criação | ⬜ | — |
| Almas / recompensas | Por inimigo | Inventário | — | ✅ | ✅ PIE |
| Salvamento | Perfis, espaços, reserva, validação | `UEZSaveSubsystem` v2 | — | 🟡 herói, progressão, inventário | ✅ PIE (sessão nova) |

## Mundo
| Funcionalidade original | Comportamento original | Implementação na Unreal | Recursos necessários | Situação | Resultado dos testes |
|---|---|---|---|---|---|
| 11 regiões, 141 zonas | Zonas contínuas por região, níveis, temas, acampamentos, baús, terminais | `L_Eclipse_Mundo` (World Partition); `Tools/Mundo/construir_regiao.py` gera as zonas a partir de `WORLD_ZONES` | `runtime/WORLD_ZONES.json`, texturas HD | 🟡 Velmora: 25 zonas, 140 estruturas, 252 lobos, 6.109 plantas do kit original, 11 moradores, 27 baús, terreno de floresta; faltam relevo, água, Esporo/Caçador | ✅ PIE: início na Clareira, conversa, baú |
| 4 faixas e cidades | Aurora, Metrópole, Cidadela, Santuário | Cidades navegáveis com interiores (`construir_cidade.py`, `AEZCityBlock`, `AEZDoor`) | `runtime/CIDADE.json`, `BAIRRO.json`, kit de arquitetura | 🟡 Aurora: praça (8 distritos, torre, Chama, mercado), Bairro da Muralha (7 prédios do kit), 5 interiores; serviços dos distritos ⬜; demais cidades ⬜ | ✅ PIE: andar, entrar/sair da taverna e do quartel, casa fechada, loja do Sálvio |
| Estruturas por zona | 64 zonas com estruturas posicionadas | Colocação automática pelos dados | `runtime/ESTRUTURAS_ZONAS.json` + `ESTRUTURAS_INDICE` | 🟡 Velmora (25 de 64 zonas) | ✅ captura `2026-11-20_velmora_clareira.png` |
| Masmorras (11) e tesouros (16) | Andares, chefe, tesouros | Níveis instanciados (portal permitido) | `WORLD_MASMORRAS`, `WORLD_TESOUROS` | ⬜ | — |
| Relevo, rios, lagos, nado | Altura contínua, água com nado | Landscape + Water | — | ⬜ | — |
| Dia e noite | Relógio 0–24 (dia de 10 min), fases, sol | `UEZWorldClockSubsystem` + sol + HUD + salvamento v5 | `WORLD_TEMPO` | 🟡 relógio, fases, sol, virada do dia; tingimento e luzes noturnas ⬜ | ✅ PIE (hora salva e restaurada) |
| Clima e temperatura do corpo | Chuva, neve, frio/calor | Sistema de clima | `clima.js` | ⬜ | — |
| Vegetação | Mata do kit de natureza (proporções de `natureza3d.js`) | `AEZVegetationScatter` (HISM, semente por zona) | `assets/models/natureza` | 🟡 florestas de Velmora | ✅ captura `2026-11-20_velmora_dialogo_bento.png` |
| NPCs com rotina e falas | 91 moradores, 596 falas dubladas | `AEZNpcCharacter` (persona, temas, rumores, agenda por hora `ROTINA`, conversas em balão, resmungo dormindo) + `UEZDialogueWidget` (E/F) | 8 GLB (rigging), 1.211 MP3 | 🟡 Velmora (11) + Aurora (30, 12 com agenda); 7 modelos com esqueleto, andar e poses sentado/deitado; sem gestos e sem dublagem | ✅ PIE: agendas às 3 h, 9 h, 16h36, 20 h; sentados e deitados (`2026-11-21_moradores_*.png`) |
| Missões, contratos, aventuras, campanhas, lealdade | Objetivos e recompensas | `QuestSystem` | Tabelas (a extrair) | ⬜ | — |
| Taverna viva, pub Pulso Neon | Interiores, bardo, DJ | Interiores com NPCs | GLB de móveis/utensílios | 🟡 taverna com mobília, Bento, Cosme cantando às 20 h e moradores à noite; fregueses e cantiga ⬜; pub ⬜ | ✅ PIE `2026-11-21_aurora_taverna_noite.png` |
| Pets e montarias | Seguir, montar | Personagens com IA | 30+ criaturas animadas | ⬜ | — |
| Teletransporte (T) | Volta à cidade | Viagem rápida | — | ⬜ | — |
| Mapa mundial | Ver regiões e viajar | Mapa UMG | `WORLD_REGIONS` (posição/raio) | ⬜ | — |

## Plataformas e qualidade
| Funcionalidade | Situação | Teste |
|---|---|---|
| Build Windows Development | ⬜ (ganchos de teste automático escritos) | — |
| Build Windows Shipping | ⬜ | — |
| Android APK/AAB | ⬜ | — (aparelho real obrigatório) |
| Perfis gráficos Low–Ultra, Mobile Low/Medium/High | ⬜ | — |

## Testes obrigatórios do adendo (1–18)
| # | Teste | Situação |
|---|---|---|
| 1–7 | Criar personagem, rosto, cabelo, barba, cores, classe, confirmar | ⬜ |
| 8 | Entrar no mapa | ✅ (protótipo; o mundo de verdade ⬜) |
| 9–10 | Explorar cidade, entrar em edifícios | ✅ PIE (Aurora: praça, bairro, taverna, quartel; teclas físicas ⬜) |
| 11 | Interagir com NPCs | ✅ PIE (Bento, Velmora) |
| 12 | Comprar nas lojas | 🟡 PIE: mercadores de Velmora e da Aurora (Sálvio); lojas dos distritos ⬜ |
| 13–14 | Mapa mundial, viajar | ⬜ |
| 15 | Equipar armas e armaduras | 🟡 armas (lógica) |
| 16–18 | Salvar, fechar, reabrir, dados preservados | ✅ PIE (herói, progressão, inventário) |
