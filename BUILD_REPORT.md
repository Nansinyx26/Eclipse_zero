# Build Report

| Data | Alvo | Resultado | Observações |
|---|---|---|---|
| 2026-11-20 | EclipseZeroEditor Win64 Development | ❌ bloqueado | `Unable to build while Live Coding is active` (editor aberto). O UHT processou as classes novas sem erro (12 arquivos gerados). Log: `Saved/build_editor.log` |
| 2026-11-20 | EclipseZeroEditor Win64 Development | ❌ C1083 | Includes `"Characters/..."` não encontrados (raiz do módulo fora do include path). Corrigido no `Build.cs` |
| 2026-11-20 | EclipseZeroEditor Win64 Development | ✅ 12,8 s | 0 erros; 1 aviso (MSVC 14.52 não é a versão preferida). `UnrealEditor-EclipseZero.dll` gerada |
| 2026-11-20 | EclipseZeroEditor Win64 Development | ✅ 20,1 s | Combate, inimigos, progressão, salvamento, HUD: 0 erros na primeira tentativa |
| 2026-11-20 | EclipseZeroEditor Win64 Development | ✅ 12,8 s | Renomeado `ReceiveHit` → `ReceiveCombatHit` |
| 2026-11-20 | EclipseZeroEditor Win64 Development | ✅ 17,8 s | Animação dos heróis (Single Node) |
| 2026-11-20 | EclipseZeroEditor Win64 Development | ✅ 17,5 s | Menu, inventário, salvamento v2, câmera |

## Testes
| Data | Teste | Resultado |
|---|---|---|
| 2026-11-20 | Conexão MCP, consulta de atores, Content Browser, criação de pastas | ✅ |
| 2026-11-20 | Abertura do projeto com EditorToolset | ✅ 21 toolsets |
| 2026-11-20 | Classes C++ carregadas no editor (MCP `search_subclasses`) | ✅ 5 classes `EZ*` |
| 2026-11-20 | Importação Interchange: 5 heróis + 8 armas + 1 prédio | ✅ 0 erros (`Saved/importar_herois.log`, `Saved/criar_mapa.log`) |
| 2026-11-20 | Ficha DA_Hero_Kael e BP_Hero_Kael (MCP `get_properties`) | ✅ valores do `characters.js` |
| 2026-11-20 | PIE, câmera isométrica | ✅ log "Herói kael pronto (câmera isométrica, corrida 691 cm/s)" · `Docs/Evidencias/2026-11-20_pie_isometrica.png` |
| 2026-11-20 | PIE, câmera 3ª pessoa + orientação do modelo | ✅ costas do Kael, prédio de 18 m · `Docs/Evidencias/2026-11-20_pie_terceira_pessoa.png` |
| 2026-11-20 | Controles (teclado/controle) | ⬜ não testado (precisa de teste manual) |
| 2026-11-20 | DataTables: golpes, combos, inimigos | ✅ 65 / 66 / 24 linhas, iguais às esperadas |
| 2026-11-20 | Lobo de Raiz importado com esqueleto e animações | ✅ 15 animações, 94 cm de altura |
| 2026-11-20 | IA dos lobos (cerco, aviso, bote, recuo) | ✅ PIE: 9 de dano por mordida, estados mudando |
| 2026-11-20 | Golpe leve e combo L→LL | ✅ 10/11 de dano, dois alvos no arco, 20 no combo |
| 2026-11-20 | Morte e volta do herói | ✅ log "O herói caiu", volta com vida cheia |
| 2026-11-20 | XP ao derrotar, subida de nível | ✅ +14 por lobo; 542 XP → nível 3, 2 pontos, vida 116 |
| 2026-11-20 | Salvar/carregar (mesma sessão e sessão nova) | ✅ nível, XP, vida e posição restaurados |
| 2026-11-20 | HUD em jogo | ✅ `Docs/Evidencias/2026-11-20_pie_combate_hud.png` |
| 2026-11-20 | Kael com esqueleto e animação-base | ✅ ossos medidos no PIE; `2026-11-20_kael_esqueleto_tps.png` |
| 2026-11-20 | Menu principal → escolher herói → mundo | ✅ Orion entra com ficha (80 de vida) e armas; `2026-11-20_menu_herois.png` |
| 2026-11-20 | Desbloqueio do elenco | ✅ Kael e Orion livres; Lyra/Drakos/Sera bloqueados pelos capítulos 1–3 |
| 2026-11-20 | Equipar arma troca estilo | ✅ Pistola Oculta → combos `orion_pistol` |
| 2026-11-20 | Almas dos inimigos | ✅ 3 lobos → 4 almas (1–2 cada) |
| 2026-11-20 | Continuar (sessão nova pelo menu) | ✅ herói, arma equipada, almas, XP restaurados |
| 2026-11-20 | Mochila (B) | ✅ `2026-11-20_mochila_orion.png` |
| 2026-11-20 | Extração em tempo de execução do jogo original (Edge sem janela) | ✅ 21 tabelas (141 zonas, criador, cidade) |
| 2026-11-21 | Velmora povoada | ✅ 6.109 plantas, 11 moradores, 27 baús, terreno |
| 2026-11-21 | Conversar com morador (E) | ✅ aviso "[E] Conversar com BENTO", saudação e tema do original; `2026-11-20_velmora_dialogo_bento.png` |
| 2026-11-21 | Abrir baú | ✅ velmora_clareira_0: +27 células, +64 XP (valores do original); salvo |
| 2026-11-20 | Loja do mercador (Clareira) | ✅ estoque do dia: Servo nv9 39 · Placa Rara nv10 189 · Núcleo nv11 45 · Bateria Rara nv12 216 células; comprar −39/−189, cápsula −30, vender +16 (40%); `2026-11-20_velmora_loja_mercador.png` |
| 2026-11-20 | Cápsula de reparo | ✅ vida 10% → 50% (cura 40%) |
| 2026-11-20 | Equipar relíquia | ✅ nível 1: Servo nv9 recusado (exige 5); nível 7: Placa Rara nv10 aceita (exige 6), dano ×1,24, vida máx. 169,3 |
| 2026-11-20 | Salvar → parar/iniciar PIE → carregar (relíquias) | ✅ células 58, relíquia e equipada, cápsulas, nível 7 e itens "(vendida)" do mercador restaurados |
| 2026-11-21 | Compilação (EZCityBlock, EZDoor, relógio, rotina, salvamento v5) | ✅ Build.bat EclipseZeroEditor: 20,7 s e 5,8 s, sem erros |
| 2026-11-21 | Construir Aurora (`construir_cidade.py`) | ✅ 43 blocos, 128 modelos, 12 portas, 30 moradores, 60 luzes, 0 erros |
| 2026-11-21 | Praça e bairro | ✅ `2026-11-21_aurora_praca_dia_iso.png`, `2026-11-21_aurora_bairro_entardecer.png` |
| 2026-11-21 | Entrar/sair (taverna, quartel) e casa fechada | ✅ porta leva ao interior e volta à rua; Dona Célia responde à porta |
| 2026-11-21 | Interiores | ✅ `2026-11-21_aurora_taverna_noite.png` (3ª pessoa), `2026-11-21_aurora_taverna_iso.png` |
| 2026-11-21 | Rotina por hora | ✅ 3 h: Bento/Nina/Helena/Dídimo fora, Rui dormindo; 9 h: Rui na ronda, Marta dormindo; 16h36: Nina e Jorge no poço; 20 h: taverna cheia, Cosme cantando |
| 2026-11-21 | Conversar no interior / loja na praça | ✅ Bento (saudação do original); Sálvio abre a loja |
| 2026-11-21 | Hora no salvamento (v5) | ✅ salvo às 15 h, mudado para 3 h, carregado → 15 h |
| 2026-11-21 | Rigging dos 7 moradores (Blender) | ✅ 23 ossos, 0 vértices sem peso, poses sentado e deitado em cada um |
| 2026-11-21 | Retarget dos moradores | ✅ 7 × 18 animações; poses importadas; miniatura da pose sentada conferida |
| 2026-11-21 | Compilação (animação dos moradores) | ✅ Build.bat: 13,8 s, sem erros |
| 2026-11-21 | Moradores animados no PIE | ✅ 30/30 na Aurora e 11/11 em Velmora com esqueleto; taverna às 20h10 com 5 sentados (`2026-11-21_moradores_taverna_sentados.png`); 3 guardas deitados às 23 h (`2026-11-21_moradores_quartel_dormindo.png`); Rui e Nina andando a 140 cm/s às 10 h (`2026-11-21_moradores_bairro_dia.png`) |
| 2026-11-21 | MetaHuman: plugins + Core Data | ✅ 5 plugins carregados; toolset MetaHumanGenerator registrado (8 ferramentas no MCP) |
| 2026-11-21 | MetaHuman: criar e editar pelo MCP | ✅ 2 personagens; corpo/pele/olhos gravados e lidos de volta |
| 2026-11-21 | MetaHuman: auto-rig e texturas (nuvem) | ✅ 97,8 s e 30,8 s; texturas 2K; `can_build_meta_human` = verdadeiro |
| 2026-11-21 | MetaHuman: montagem OPTIMIZED/HIGH | ✅ "Montagem … concluída com sucesso" ×4 (com e sem grooms) |
| 2026-11-21 | MetaHuman no PIE com animações do jogo | ✅ `MM_Idle_MH`/`MM_Attack_01_MH` tocando, rosto acompanha; `2026-11-21_metahuman_teste_montado.png` |
| 2026-11-21 | Compilação (criador MetaHuman em runtime) | ✅ Build.bat: 33,7 s, sem erros |
| 2026-11-21 | Criador MetaHuman: bases neutras, bindings e catálogo | ✅ 2 bases remontadas; 64 bindings (2 rostos); `DA_MetaHumanCatalogo` com 15/7/8/6 grooms, paletas, 7 traços, 5 poses. Morphs e tela: não testados |
| 2026-11-21 | Kael MetaHuman: criar, esculpir, montar | ✅ MCP `create`/corpo/pele/olhos; preset Mateo; montagem OPTIMIZED/HIGH (`BP_MHC_Kael_Veyron`) |
| 2026-11-21 | Kael: armadura `kael_n1` no esqueleto do MetaHuman | ✅ Blender → FBX → `SKM_Kael_Armadura_n1` (mesmo `metahuman_base_skel`), segue o corpo no PIE |
| 2026-11-21 | Compilação (herói MetaHuman, arma, armadura, GameMode) | ✅ Build.bat ×4 sem erros (1 erro C4458 corrigido) |
| 2026-11-21 | Kael MetaHuman no PIE | ✅ corrida 691, esquiva, dash, pulo, golpes, morte/renascer, câmeras, HUD, F5/F9, espada mão/costas; `L_Eclipse_Mundo` (`2026-11-21_kael_mh_*.png`) |
| 2026-11-21 | Kael: só rosto/cabelo do MetaHuman no corpo original | ✅ corpo `kael_rig` intacto, cabeça MH no osso `head`, espada recalibrada, colo escondido pelo morph `EZ_esconder_colo` (`2026-11-21_kael_cabeca_mh_*.png`) |
| 2026-11-20 | Região Velmora no mundo aberto | ✅ 25 zonas, 140 estruturas, 252 lobos, PIE com captura `2026-11-20_velmora_clareira.png` |
