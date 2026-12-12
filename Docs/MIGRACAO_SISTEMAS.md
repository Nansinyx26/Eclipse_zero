# Migração de sistemas: original web → Unreal Engine 5.8.4

Para cada funcionalidade: **(1)** como funciona no original · **(2)** onde está · **(3)** dados · **(4)** reconstrução na
Unreal · **(5)** recursos reaproveitados · **(6)** teste. Situação: ✅ funcionando e testado · 🟡 parcial · ⬜ não começado.
Um sistema só é ✅ quando funciona no jogo (não basta a interface). Unidades: 34 unidades web = 1 m.
Dados extraídos automaticamente: `Tools/Extracao/extrair_dados_web.mjs` → `Data/WebExport/*.json`.

---

## Personagens e progressão

### Heróis jogáveis (Kael, Lyra, Drakos, Sera, Orion) · 🟡 (5 selecionáveis pela ficha; Kael com esqueleto e animação)
1. Cinco heróis com ficha própria (vida, energia, velocidade, raio), 4 habilidades, 4 armaduras, armas e desbloqueio pela campanha. Kael começa; Orion começa liberado.
2. `js/data/characters.js`, `js/roster.js`, `js/rosterscreen.js`, `js/player.js`, `js/heroes/kit.js`, `js/heroes/lyra.js`.
3. `CHARACTER_DEFS` → `Data/WebExport/CHARACTER_DEFS.json`.
4. `UEZHeroDefinition` (DataAsset por herói), `AEZHeroCharacter`, `BP_Hero_<Herói>`. Troca de herói e elenco na Fase 13.
5. GLB dos 5 heróis (importados; sem esqueleto: rigging pendente), retratos de `assets/selecionar_personagem/`.
6. PIE: ficha aplicada (log "Herói kael pronto"), MCP `get_properties` no `DA_Hero_*`. ✅ Kael; demais sem BP ainda.

### Atributos, vida, energia, morte · ✅ (base)
1. Vida/energia por herói; energia regenera (2,5/s) e enche com acertos (`fury + dano × 0,06`); morte volta ao início do setor.
2. `js/player.js` (gainEnergy, addFury), `js/progression.js` (`BASE_STATS`), `js/game.js`.
3. `BASE_STATS`, `CHARACTER_DEFS.stats`.
4. `UEZAttributeComponent` (heróis e inimigos), `AEZHeroCharacter::HandleDeath/Respawn`.
5. —
6. Python remoto no PIE: dano, energia por acerto, queda e volta ao PlayerStart.

### Nível, experiência, pontos · 🟡
1. Curva `45 × L^1,5 + 55`, até nível 100 (depois Maestria); pontos 1 por nível (2 a cada 5); ganhos por nível (+8 vida, +4 energia, +4% dano, +5% poder; defesa/mobilidade suavizadas após 39). XP por inimigo (`XP_ENEMY`), por sala e por memória.
2. `js/progression.js` (`PROG`, `XP_ENEMY`, `XP_SRC`, `Progress`, `CharacterProgress`, `PartyProgress`).
3. `PROG` (com `xpTable` calculada), `XP_ENEMY`.
4. `UEZProgressionComponent` (curva, pontos, ganhos, XP ao derrotar inimigo). Maestria e XP de sala/memória na Fase 11/13.
5. —
6. Derrotar lobos no PIE → XP e subida de nível; salvar/carregar mantém nível e XP.

### Árvores de habilidades · ⬜ (Fase 13)
1. Quatro árvores por herói (Ataque, Poderes, Defesa, Mobilidade, Supremas) com passivas, técnicas (liberam combos), ativas e supremas; redistribuição de pontos.
2. `js/progression.js` (`SKILL_TREES`, `SKILLS`, `UPGRADES`), `js/data/skilltrees.js` (55 KB), `js/skillicons.js`.
3. `SKILLS`, `SKILL_TREES`, `UPGRADES` já extraídos; `skilltrees.js` a extrair.
4. DataTable de habilidades + `UEZProgressionComponent::LearnSkill` (já existe) + tela UMG. As técnicas já liberam combos via `RequiredUnlock` da `DT_Combos`.
5. Ícones de `js/skillicons.js` (desenhados por código: recriar como texturas).
6. Aprender nó → golpe do combo liberado no PIE.

### Criação de personagem (5 classes) · ⬜ (após Fase 13)
1. Corpo, rosto, cabelo, barba, cores e altura com peças GLB; classes Guerreiro/Mago/Assassino/Patrulheiro/Guardião Arcano lutando como um herói-base; mundo próprio por personagem.
2. `js/criacao/*`, `tools/importar_criacao.py`.
3. `PERS_APAR`, catálogo de peças (`js/assets/criacao/catalogo.js`).
4. Sistema modular (Skeletal Mesh Merge / Leader Pose) sobre o esqueleto dos heróis.
5. 227 GLB de `assets/Criar_Personagem/`, 12 cabelos, barbas.
6. Criar, salvar, carregar e jogar com um personagem criado.

---

## Movimento, câmeras e controles

### Movimento (andar, correr, pulo, esquiva, dash) · 🟡
1. Corrida pela velocidade da ficha; caminhar com analógico pela metade; pulo (N) com golpe aéreo e mergulho; esquiva invencível (0,22 s) que cancela preparação/recuperação dos golpes.
2. `js/player.js`, `js/heroes/pulo_defesa.js`, `js/controls.js`.
3. Velocidades das fichas.
4. `AEZHeroCharacter` (CharacterMovement + `StartBurst`). Dash (Alt) e caminhar (Ctrl) são novos.
5. —
6. PIE; teste manual de teclas pendente.

### Câmeras isométrica e 3ª pessoa · ✅
1. Isométrica padrão; V alterna para 3ª pessoa atrás do ombro; Z/C giram; roda aproxima.
2. `js/camera.js`, `js/terceira.js`, `js/thirdperson.js`, `js/terceira_ambiente.js`.
3. —
4. SpringArm absoluto (isométrica) e com rotação do controle (3ª pessoa), troca sem trocar de mapa.
5. —
6. Capturas `Docs/Evidencias/2026-11-20_pie_*.png`.

### Controles (teclado, controle, toque) · 🟡
1. Teclado/mouse, Xbox/PlayStation/genéricos com ícones, diagnóstico, sensibilidade, zona morta; toque no celular.
2. `js/controls.js`, `js/touch.js`, `js/settings.js`.
3. Tabela de controles do README.
4. Enhanced Input (`UEZInputSet`); toque com Virtual Joystick/CommonUI na Fase 16; remapeamento na Fase 13.
5. —
6. Teste manual de cada tecla; aparelho Android real na Fase 16.

---

## Combate

### Golpes, combos, carga, encadeamento · ✅ (núcleo)
1. Leve (J) e pesado (K, segurar = carregado em 0,4 s/0,95 s); combos por herói (`L, LL, LLL, LLH, LLLH, H, LH, HH…`); estocada depois da esquiva; buffer de 380 ms; encadeamento a partir de `ativo + recuperação × chainFrac`; avanço; crítico ×2 (5% base); formas arco/círculo/cápsula.
2. `js/combat.js` (`ATTACKS`, `ComboSystem`, `Hitbox`), `js/player.js` (`startAttack`, `processHits`, `hitEnemy`).
3. 65 golpes (`ATTACKS`), `CHARACTER_COMBOS`, `TECH_UPGRADES`, `COMBO_SKILLS`, `ALLY_COMBO_SKILLS`.
4. `UEZCombatComponent`, `UEZCombatStatics`, DataTables `DT_Attacks` e `DT_Combos`.
5. Dados idênticos ao original (convertidos para cm).
6. Python remoto no PIE: golpe acerta o lobo, dano no intervalo, combo encadeia.

### Defesa, aparar, contra-ataque, mira travada, troca de arma · ⬜ (Fase 9)
1. Shift: 25% do dano de frente e gasta energia; aparar no início da guarda; esquiva perfeita abre contra-ataque; X trava a mira; Q troca de arma.
2. `js/heroes/pulo_defesa.js`, `js/heroes/mira.js`, `js/player.js`.
3. Parâmetros no código (a extrair na fase).
4. Estados novos no `UEZCombatComponent`.
5. —
6. PIE com lobo atacando.

### Habilidades ativas, supremas, granada · ⬜ (Fase 9)
1. 4 ativas por herói (1–4), Eclipse Absoluto (I, 100 de energia), Granada de Plasma do Kael (R, 3 cargas), kit da Lyra (armadilhas, iscas, gancho), drone da Sera, furtividade do Orion.
2. `js/abilities.js` (`ABILITIES`), `js/data/abilities.js` (`ABILITY_DEFS`), `js/heroes/poderes*.js`, `js/heroes/granada.js`, `js/heroes/lyra.js`, `js/projectiles.js`.
3. `ABILITIES`, `ABILITY_DEFS` extraídos.
4. Gameplay Ability System (habilidades com custo/recarga) + Niagara por classe (eletricidade/Kael, fóton/Lyra, fogo/Drakos, rede neural/Sera, sombra/Orion).
5. Sons `poder_<id>` de `assets/sfx/gerados/`.
6. PIE: cada habilidade com custo, recarga, dano e efeito próprio.

### Inimigos e IA · 🟡
1. Cinco tipos (Rastejador, Legionário, Drone, Sacerdote, Caçador) com IA própria (cerco, fichas de ataque, aviso, golpe), 19 variantes regionais com traços (matilha, veneno, congela, explode…), escalados por nível.
2. `js/enemies.js` (`ENEMY_TYPES`, `Crawler`, `Legionary`, `Shooter`, `Hunter`, `AIDirector`), `js/mundo/variantes.js`, `js/mundo/corpos_inimigos.js`, `js/mundo/criaturas3d.js`.
3. `ENEMY_TYPES`, `ENEMY_VARIANTS`, `XP_ENEMY`.
4. `AEZEnemyCharacter` (IA do Rastejador portada), `UEZCombatDirector` (fichas e cerco), `DT_Enemies` (24 linhas). Legionário/Drone/Sacerdote/Caçador na Fase 9.
5. Lobos com esqueleto e animação do original (`lobo_raiz`, `lobo_neve`, `lobo_sombra_neon`). O Legionário e os outros 4 tipos não têm GLB no original (modelos procedurais em `js/models/`): registrar e decidir o visual na Fase 9.
6. PIE: lobos cercam, avisam, mordem, reagem, morrem e dão XP.

### Chefes · ⬜ (Fase 11)
1. NEXUS, Supervisor Ômega, guardiões regionais, chefes de aventura (ex.: Presa-Cinzenta).
2. `js/boss.js` (`BOSS_MOVES`, `HazardSystem`), `js/mundo/guardiao.js`, `js/mundo/aventuras.js`.
3. `BOSS_MOVES` extraído.
4. Subclasses de `AEZEnemyCharacter` com fases e perigos de área.
5. Modelos dos lobos e criaturas para chefes regionais.
6. Luta completa no PIE.

---

## Equipamento e economia

### Armas · 🟡 (DT_Weapons, equipar e trocar estilo feitos; arma visível na mão pendente)
1. 9 armas com GLB (espada, arco, machado, martelo, bastão, drone, lâminas, pistola) + granada; nas costas fora de combate, sacadas perto de inimigos; Q troca.
2. `js/data/weapons.js`, `js/heroes/armas3d.js`, `js/mundo/arsenal.js`.
3. `WEAPON_DEFS`.
4. DataAsset de arma + sockets (mão/costas) no esqueleto dos heróis (depende do rigging).
5. 8 GLB de armas importados.
6. Arma na mão e nas costas no PIE; troca com Q.

### Armaduras (comuns, especiais por nível, Exoesqueleto) · ⬜ (Fase 12)
1. 4 por herói (tingem o modelo), 36 especiais por nível (modelo inteiro do herói vestido), Exoesqueleto para todos (+8% defesa, segura metade do empurrão).
2. `js/data/armors.js`, `js/data/special_armors.js`, `js/heroes/armaduras3d.js`, `js/heroes/exoesqueleto.js`, `js/mundo/armaduras.js`.
3. `ARMOR_DEFS` extraído; `special_armors.js` a extrair.
4. Troca de malha inteira (armaduras especiais) e tinta por material (comuns).
5. 36 GLB de armaduras especiais + 32 extras (precisam de rigging).
6. Equipar e ver no corpo no PIE.

### Inventário, baús, loja, arsenal, fabricação, ofícios · 🟡 (mochila, armas, células, baús, loja do mercador, relíquias, cápsulas e salvamento feitos — `Docs/sistemas/LOJA_RELIQUIAS.md`; resto Fase 12)
1. Mochila (relíquias, ofícios, diário, campanhas), baús com raridades, lojas, fabricação, ofícios, cidade principal.
2. `js/mundo/inventario.js`, `baus.js`, `arsenal.js`, `fabrica.js`, `oficios.js`, `loja_animais.js`, `js/pickups.js`.
3. A extrair na fase (tabelas de itens e raridades).
4. `UEZInventoryComponent` + DataTables de itens + telas UMG.
5. 5 GLB de baús, ícones.
6. Pegar, equipar, vender, fabricar no PIE; salvar e carregar.

### Pets e montarias · ⬜
1. Cães, gatos, aves, cavalos e lobos de montaria; loja de animais.
2. `js/mundo/pets.js`, `montarias.js`, `loja_animais.js`, `animais_cidade.js`.
3. `MONTARIAS_TIPOS`, `ANIMAIS_TIPOS` (a extrair).
4. Personagens com IA de companhia; montaria com troca de movimento.
5. 30+ criaturas com esqueleto e animação (importação direta).
6. Seguir, montar, desmontar no PIE.

---

## Mundo

### Campanha por setores e história · ⬜ (Fase 11)
1. Capítulos I–VI em setores, páginas de história, recrutamento dos aliados, fragmentos de memória, 3 finais, novo ciclo, rádio dos aliados.
2. `js/rooms.js`, `js/story.js`, `js/storyscreen.js`, `js/radio.js`, `js/data/strings.js`, `js/waves.js`.
3. Textos e flags (a extrair).
4. Níveis por setor (Level Streaming) + subsistema de campanha + telas UMG.
5. Arte de `assets/backgroundstory/`, dublagem.
6. Jogar o Capítulo I inteiro.

### Mundo aberto, regiões, relevo, água, clima · ⬜ (Fase 10)
1. Regiões contínuas (Velmora, Carmesin, Seraph, Asterion, Obsidiano, Nexus…), relevo, rios/lagos com nado, clima e temperatura do corpo, ciclo do sol, megacidades subterrâneas, 82 estruturas.
2. `js/world.js`, `js/terreno.js`, `js/mundo/regioes.js`, `relevo.js`, `paisagem.js`, `agua.js`, `clima.js`, `tempo.js`, `sol.js`, `territorio.js`, `expansao.js`, `carmesin_aberto.js`, `cidade_morta.js`, `ligacoes.js`, `vizinhos.js`, `locais.js`, `mapa_regiao.js`, `vegetacao.js`, `natureza3d.js`, `estruturas.js`, `cenario.js`, `js/lighting.js`, `js/graficos.js`, `js/realista/realista.js`.
3. Zonas e medidas (`js/assets/estruturas/indice.js`), texturas HD.
4. World Partition + Data Layers + Landscape; Water plugin; clima com MPC; PCG para vegetação.
5. 348 construções, 22 vegetações, 315 texturas HD.
6. Atravessar uma região inteira sem tela de carregamento.

### Cidades, tavernas, pub, interiores, NPCs com rotina · 🟡 (Aurora: praça, bairro, 5 interiores, agendas por hora — `Docs/sistemas/CIDADE_AURORA.md`)
1. 91 moradores com rotina e falas dubladas, taverna viva, Pulso Neon com DJ, Horário do Bardo, bairros, cidade principal (Aurora).
2. `js/npcs.js`, `js/mundo/povo.js`, `rotina.js`, `npc3d.js`, `dialogo.js`, `vozes.js`, `taverna_viva.js`, `pub_neon.js`, `cidade.js`, `bairro.js`, `js/voz.js`.
3. Fichas dos moradores e falas (a extrair).
4. `AEZNpcCharacter` com agenda por hora (`FEZRoutineStep`, `UEZWorldClockSubsystem`) + diálogo UMG; `AEZCityBlock`, `AEZDoor`. (Smart Objects/StateTree ficam para quando houver animação.)
5. 8 GLB de NPCs (sem esqueleto), 1.211 falas dubladas.
6. Conversar, receber missão, ouvir a fala.

### Missões, contratos, aventuras, campanhas dos heróis, lealdade · ⬜ (Fase 11)
1. Missões com objetivos (abater, coletar, falar), contratos, aventuras regionais, campanhas dos heróis, missões de lealdade que liberam armaduras e armas.
2. `js/quests.js`, `js/mundo/missoes.js`, `aventuras.js`, `campanhas.js`, `encontros.js`, `eventos.js`.
3. Tabelas de missões (a extrair).
4. `QuestSystem/` (subsistema + DataAssets).
5. —
6. Aceitar, cumprir e entregar uma missão; persistir no salvamento.

---

## Interface, áudio, salvamento, plataforma

### HUD · 🟡
1. Vida, energia, fúria, combos, habilidades com recarga, retrato, arma, mapa, avisos.
2. `js/hud.js`, `js/ui.js`, `js/effects.js`.
3. —
4. `UEZHUDWidget` (UMG em C++): vida, energia, XP, nível, nome do golpe, mensagens, queda. Retrato, habilidades e mapa na Fase 13.
5. Retratos do elenco.
6. PIE com captura.

### Menus (principal, pausa, elenco, configurações, morte) · 🟡 (principal + elenco + Continuar feitos)
1. Menu inicial, pausa, elenco, configurações (gráficos, idioma, controles, áudio), salvamentos em 5 espaços.
2. `js/menus.js`, `js/screens.js`, `js/settings.js`, `js/rosterscreen.js`.
3. —
4. CommonUI/UMG; todos os botões com função real.
5. Imagens de `assets/images/`, `assets/selecionar_personagem/`.
6. Navegar em todos os menus com teclado, controle e toque.

### Salvamento · 🟡
1. Perfis e 5 espaços, versão 2 (elenco, party, flags), reserva automática e validação campo a campo.
2. `js/save.js`, `js/criacao/dados.js`.
3. `SAVE_VERSION`, chaves `eclipse_zero_*`.
4. `UEZSaveGame` + `UEZSaveSubsystem` (5 espaços, reserva `_reserva`, versão). F5/F9 (novo). Inventário, missões e mundo entram com versões novas.
5. —
6. Salvar, fechar o jogo, abrir e carregar o mesmo nível/XP/posição.

### Áudio e música · ⬜ (Fase 14)
1. Música por região, efeitos (golpes por material, poderes por classe), dublagem de NPCs e heróis, rádio.
2. `js/audio.js`, `js/fogo.js`, `js/voz.js`, `js/radio.js`, `dublagem/`, `assets/sfx/`, `assets/music/`.
3. Manifestos `js/assets/vozes_*.js`, `sfx_gerados.js`.
4. MetaSounds + Sound Classes/Mix; importação em lote dos MP3.
5. 16 músicas, 74 efeitos, 1.211 falas.
6. Ouvir cada categoria no PIE.

### Gráficos e efeitos · ⬜ (Fases 14–16)
1. Motor WebGL próprio, perfis Web/Mobile/Desktop, fogo, neon, partículas.
2. `js/engine3d.js`, `js/graficos.js`, `js/lighting.js`, `js/effects.js`, `js/fogo.js`, `js/realista/`.
3. —
4. Lumen, Nanite, VSM, TSR no PC; Mobile Forward + Vulkan no Android; Scalability (Low–Ultra) e Device Profiles (Mobile Low/Medium/High); Niagara.
5. Texturas HD.
6. Stat Unit/GPU e Unreal Insights por perfil.

### Integrações externas · fora do jogo
- Chat/GM em rede (`servidor/`, `js/rede/`, MongoDB, Render): não migrado; analisar antes de qualquer mudança. Sem endpoints ou credenciais inventados.
- Meshy e ElevenLabs: ferramentas de criação de assets, não de tempo de jogo.
- PWA/desktop (`sw.js`, `desktop/`): substituídos pelos executáveis nativos.

### Ferramentas de desenvolvimento do original · não migradas
`js/devtools.js` (F1–F4), `js/inspector3d.js`, `js/glbviewer.js`, `js/kaelart.js`, `js/testes.js`: substituídos pelas ferramentas da Unreal e por testes de automação.

---

## Cobertura: todos os arquivos JS do original
| Sistema | Arquivos |
|---|---|
| Núcleo/loop | `main.js`, `game.js`, `config.js`, `utils.js`, `entity.js` |
| Heróis | `player.js`, `roster.js`, `rosterscreen.js`, `atributos.js`, `animacao.js`, `heroes/*` (13), `models/kael.js`, `lyra.js`, `drakos.js`, `sera.js`, `orion.js`, `hero_tex3d.js`, `kael_tex3d.js`, `espada.js` |
| Combate | `combat.js`, `abilities.js`, `projectiles.js`, `pickups.js`, `waves.js` |
| Inimigos | `enemies.js`, `boss.js`, `models/legionario.js`, `rastejador.js`, `drone.js`, `sacerdote.js`, `cacador.js`, `nexus.js`, `mundo/variantes.js`, `corpos_inimigos.js`, `criaturas3d.js`, `guardiao.js` |
| Progressão | `progression.js`, `skillicons.js`, `data/skilltrees.js` |
| Campanha/história | `rooms.js`, `story.js`, `storyscreen.js`, `radio.js`, `quests.js`, `data/strings.js`, `models/memoria.js`, `capsula.js`, `celula.js` |
| Mundo | `world.js`, `terreno.js`, `texturas.js`, `lighting.js`, `mundo/*` (mundo, clima, água, cidades, estruturas, vegetação, regiões) |
| NPCs | `npcs.js`, `voz.js`, `models/ancia.js`, `cientista.js`, `civil.js`, `mundo/povo.js`, `rotina.js`, `npc3d.js`, `dialogo.js`, `vozes.js` |
| Interface | `hud.js`, `ui.js`, `menus.js`, `screens.js`, `settings.js`, `touch.js`, `controls.js` |
| Câmeras/render | `camera.js`, `terceira.js`, `terceira_ambiente.js`, `thirdperson.js`, `engine3d.js`, `graficos.js`, `effects.js`, `fogo.js`, `realista/realista.js` |
| Áudio | `audio.js` |
| Salvamento | `save.js` |
| Criação | `criacao/*` (8) |
| Rede | `rede/chat.js`, `rede/config.js`, `servidor/*` |
| Ferramentas | `devtools.js`, `inspector3d.js`, `glbviewer.js`, `kaelart.js`, `testes.js` |
