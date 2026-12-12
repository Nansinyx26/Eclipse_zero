# Eclipse Zero · Fase 0 — Auditoria (prompt mestre v2.5)

Data: 2026-12-11. Prompt: `Docs/prompts/PROMPT_MESTRE_ECLIPSE_ZERO_v2.5.md`. Pedido: `pedidos/2026-12-11-fab-megascans-e-fase0.md`.
Etiquetas: `[VERIFICADO]` (visto, com caminho), `[INFERIDO]`, `[NÃO ENCONTRADO]`, `[NÃO VERIFICADO]`.

## 1. Resumo executivo
- **Controle de versão (2026-12-12):** Git local criado, com LFS e remoto `github.com/Nansinyx26/Eclipse_zero` (público, vazio).
  - `main` tem o commit de base: código, configs, scripts e docs.
  - A branch `feature/eclipse-zero-expansao-mundo` tem só este relatório e as evidências.
  - Ficam fora do Git: `Content/`, o plugin VolumetricSuperStorm, `Data/` e `SourceArt/` (ver `.gitignore`).
  - **Enviado em 2026-12-12** com a aprovação do usuário. O LFS foi conferido: os PNGs no GitHub têm o mesmo tamanho dos locais.
- Projeto **C++** (módulo único `EclipseZero`, 54 `.cpp`). O jogo abre o `L_Eclipse_Mundo` (2 km). Já existe o `L_Eclipse_Mundo_8k` (8,128 km de lado, World Partition), com relevo, rios e flora, mas **sem as cidades**.
- **Conflitos com o prompt:**
  - nível máximo fixo em **100** no código, contra cidades até o Lv 150;
  - **não existem Ilhas Celestes** no projeto;
  - **não existe DataAsset de FPS alvo**;
  - os nomes dos biomas do mapa artístico diferem dos nomes das regiões portadas do jogo web.
- O que dá para reaproveitar: save versionado (v6), portais e viagem rápida (`UEZTravelSubsystem`), clima de 14 estados, relógio, sistema celeste, fauna com IA, teleporte de debug (`ez.IrPara`) e os pacotes Fab já no `Content/`.
- **Baseline parcial (2026-12-11, 21:46–21:54):**
  - medido no log do editor, sem tocar nele:
    - abertura do editor: 20 s, com 6 avisos e 14 erros;
    - partida do PIE: 21,5 s, com 3 avisos e 0 erros;
    - memória do editor em PIE: 14,1 GB, com pico de 17,3 GB;
  - **FPS ainda não medido** (seção 5).

## 2. Inventário (a–r)
**a. Mapa e Landscape**
- O jogo abre o `L_Eclipse_Mundo` (2 km, Aurora/Velmora) `[VERIFICADO: ESTADO_ATUAL.md:255,408]`. Mapa padrão: `L_MenuPrincipal`; mapa inicial do editor: `L_Eclipse_Mundo` `[VERIFICADO: Config/DefaultEngine.ini:4-5]`.
- `L_Eclipse_Mundo_8k`:
  - 32 × 32 componentes de 127 quads de 2 m = 8.128 m de lado, 4.065² amostras;
  - ZScale 300; altura de −46 a +465 m;
  - camadas Grama, Floresta, Rocha, Sombrio, Areia e Neve no `M_Terreno_8k` `[VERIFICADO: Docs/sistemas/MUNDO_8K.md:32-51]`.
- O terreno do `L_Eclipse_Mundo` usa o `M_Terreno_Floresta`: procedural, com `LandscapeGrassOutput`, máscara de grama e clima `[VERIFICADO: Docs/sistemas/TERRENO_VEGETACAO_ESTRUTURAS.md:105-189]`.
- Resolução exata da paisagem de 2 km: `[NÃO VERIFICADO]` (editor em PIE).

**b. World Partition**
- Ativo nos dois mapas: existem `L_Eclipse_Mundo_HLOD0_Instancing` e `L_Eclipse_Mundo_8k_HLOD0_Instancing` `[VERIFICADO: Content/EclipseZero/Maps/]`.
- O 8k tem 256 células de ~508 m `[VERIFICADO: MUNDO_8K.md:33]`.
- Alcance de carga: lido e alterado por `Tools/Mundo/streaming.py` (`UEZWorldLibrary::ConfigureStreaming`); o valor atual não foi lido `[NÃO VERIFICADO]`.
- **Data Layers: nenhuma em uso** `[NÃO ENCONTRADO: docs, Tools/ e Source/]`.
- HLOD: 77 reconstruídos `[VERIFICADO: ESTADO_ATUAL.md, seção 2026-11-29]`.

**c. Biomas**
- Doze regiões do jogo web portadas no 8k: Carmesin, Velmora, Asterion (montanha), Seraph (deserto), Lagoa, Obsidiano (cratera), Cidade Morta, Metrópole, Ruínas, Nexus Zero, Nexus e Aurora `[VERIFICADO: MUNDO_8K.md:12-25]`.
- **Ilhas Celestes: `[NÃO ENCONTRADO]`.** Não há ilhas flutuantes. O "sistema celeste" do projeto são 6 astros (`UEZCelestialSystem`, `Docs/sistemas/DOCUMENTACAO_SISTEMA_ORBITAL.md`), não ilhas. Ver pergunta 15.

**d. Progressão**
- `UEZProgressionComponent` `[VERIFICADO: Source/EclipseZero/Abilities/EZProgressionComponent.h]`:
  - `MaxLevel = 100` em `constexpr` (linha 20);
  - curva de XP fixa no código (linha 23);
  - delegates `FEZOnLevelUp(NewLevel, PointsGained)` e `FEZOnXPGained` (linhas 11-12, 58-59), que são o evento de "nível mudou".
- Níveis por zona: dados do web em `Data/WebExport/runtime/WORLD_ZONES.json` e `Docs/sistemas/MAPAS_E_REGIOES.md` `[VERIFICADO]`. DataAsset de região na UE: `[NÃO ENCONTRADO]`.

**e. Save**
- `UEZSaveGame` (USaveGame), `CurrentVersion = 6` `[VERIFICADO: SaveSystem/EZSaveGame.h:20]`.
- Campos: nível, XP, mapa, posição, itens, armas, relíquias, dia e hora, `ActivatedPortals` e outros (linhas 22-48).
- `UEZSaveSubsystem` (GameInstanceSubsystem), 5 espaços `EZ_Espaco_%d` `[VERIFICADO: EZSaveSubsystem.h:14-22]`.
- Código de migração de versões antigas: `[NÃO VERIFICADO]`.

**f. UI do mapa e fast travel**
- Mapa mundial: `[NÃO ENCONTRADO]`. Só há o radar na HUD (`UI/EZHUDWidget`).
- Viagem rápida:
  - `AEZPortal` + `UEZTravelSubsystem` (ativação, viagem, "Retorno à Aurora") + `UI/EZTravelWidget`;
  - portais ativados persistem no save `[VERIFICADO: Docs/sistemas/DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md, EZTravelSubsystem.h:76-83]`.

**g. Movimento**
- Andar, correr, pulo, esquiva e dash (`DashSpeed` 2400) `[VERIFICADO: Characters/EZHeroCharacter.h:2,92,342-349]`.
- Voo, planar e montaria: `[NÃO ENCONTRADO]`. Para as ilhas, o acesso será por portais e elevadores (pergunta 3).
- NavMesh: `[NÃO VERIFICADO]`.

**h. Clima e dia/noite**
- `UEZWeatherSubsystem` (14 estados, `MPC_Weather`, comandos `weather.*`) e `UEZWorldClockSubsystem` `[VERIFICADO: WorldSystem/]`.
- Também: vento (`UEZWindSubsystem`, `ez.Vento`), astros (`ez.celeste.*`) e pacote `GoodSkyV3`.
- Configuração de Sky Atmosphere e Volumetric Clouds: `[NÃO VERIFICADO]`.

**i. Desempenho**
- DataAsset de FPS alvo: `[NÃO ENCONTRADO]`.
- Existem perfis Low a Ultra em `Config/DefaultScalability.ini`, trocados pelo menu GRÁFICOS `[VERIFICADO: Docs/sistemas/GRAFICOS_UNREAL.md:4,13]`.

**j. Plugins e renderização**
- `.uproject`: Water, NiagaraFluids, DynamicWind, ProceduralVegetationEditor, PythonScriptPlugin, MetaHuman, ModelContextProtocol e toolsets `[VERIFICADO: EclipseZero.uproject]`.
- Fab 0.0.24 vem com a engine (`Engine/Plugins/Fab/Fab.uplugin`, ativo por padrão).
- PCG `[INFERIDO: PCGToolset aparece no MCP]`.
- Renderização: Lumen (`r.DynamicGlobalIlluminationMethod=1`), VSM, Ray Tracing, **Substrate ligado**, Nanite Foliage, DX12 SM6 `[VERIFICADO: DefaultEngine.ini:12-27]`.
- Água fora da paisagem: os corpos d'água já usam `affects_landscape = False` `[VERIFICADO: MUNDO_8K.md:57]`. Em ilha flutuante: `[INFERIDO]` viável com Water Body Custom ou Lake; testar no blockout da 2.2.

**k. Ferramentas e referências**
- UE 5.8.4 em `C:\Program Files\Epic Games\UE_5.8`; Python 3.14; Blender 5.2 e 4.5 `[VERIFICADO: GUIA_GERAL.md:72-74]`.
- MCPs:
  - Unreal MCP OK `[VERIFICADO]`;
  - Blender MCP disponível na sessão `[VERIFICADO]`;
  - Fab toolset OK, mas **pede login** `[VERIFICADO: log LogFab EOS_InvalidAuth]`;
  - Meshy: há skill; MCP não conferido `[NÃO VERIFICADO]`.
- **As 10 imagens de referência** chegaram no chat, foram abertas e estão salvas em `Reference/` com os nomes do prompt `[VERIFICADO]`.

**l. Reuso × lacunas:** ver a seção 3.

**m. Caminhos PROTEGIDOS (somente leitura a partir de agora)**
- `Source/EclipseZero/Characters/*`
- `Source/EclipseZero/Combat/*`
- `Source/EclipseZero/Armor/*`
- `Source/EclipseZero/MetaHuman/*`
- `Source/EclipseZero/UI/EZMetaHumanCreatorWidget.*`
- `Content/EclipseZero/Characters/` (Criacao, Heroes, MetaHumans, Enemies)
- `Content/EclipseZero/Weapons/`
- `Tools/ArmorPipeline/`
- `DA_Hero_Kael_V2` e `BP_Hero_Kael`

**n. Tamanho e versionamento**
- Tamanhos: `Content` 59 GB, `Saved` 5,4 GB, `DerivedDataCache` 1,2 GB.
- Disco C: 91 GB livres de 931 GB `[VERIFICADO: du/df]`.
- O projeto não é repositório (sem `.git` nem Perforce) `[VERIFICADO]`, mas as ferramentas estão instaladas: Git 2.52.0 e Git LFS 3.7.1 `[VERIFICADO: git --version, git lfs version]`. Cópias em `C:/EclipseZero/EclipseZero_Unreal/Backups/` e `Saved/Checkpoints/`.
- Risco de conflito de merge: não se aplica sem VCS. O risco real é perder trabalho, com **várias sessões editando o mesmo projeto ao mesmo tempo**.

**o. Escala e a torre de 500 m**
- Mundo 8k: 8,128 km; terreno até 465 m, então a torre pode chegar a cerca de 965 m acima do nível do mar.
- Precisão: o LWC (coordenadas em double) é padrão na UE 5 e cobre o mapa `[INFERIDO]`.
- Riscos:
  - culling: o HLOD é obrigatório;
  - o alcance das VSM;
  - nuvens: a altitude padrão da camada de nuvens volumétricas costuma ficar acima de 500 m, então a torre só "atravessa" se a camada for baixada `[INFERIDO]`.
- Tudo isso será medido no blockout da 2.1.

**p. Integração e código:** tabela na seção 4.

**q. Baseline:** seção 5.

**r. Debug**
- Comandos:
  - `ez.IrPara x y` (teleporte);
  - `weather.set`, `weather.auto`, `weather.lightning`, `weather.quality`;
  - `ez.celeste.*`;
  - `ez.Vento`;
  - `ez.Combate.MostrarLamina`.
- Scripts: `Tools/Testes/ir_para.py` (segura o herói até a célula carregar); `teste_jogo_pie.py:72` dá XP por Python.
- Comando de console para definir o nível: `[NÃO ENCONTRADO]`.

## 3. Reuso × lacunas
| Reusar | Lacuna (propor antes de criar) |
|---|---|
| Delegates `OnLevelUp`/`OnXPGained` | Nível máximo 150 (hoje `constexpr 100` em classe de progressão) |
| `UEZSaveGame` v6 + subsistema | Campos de desbloqueio por estrutura (v7 com padrão seguro) |
| `AEZPortal` + `UEZTravelSubsystem` (obeliscos) | Mapa mundial com marcadores |
| Clima, relógio, vento, astros | DataAsset de FPS alvo; Data Layers; NavMesh verificado |
| Fauna (`AEZFaunaCharacter`), `UEZCombatDirector` | Fauna voadora (sem voo no projeto) |
| Mundo 8k (relevo, rios, flora), Fab (Advanced Auto Material, Iceland, Quarry, Megaplants) | Cidades no 8k; Ilhas Celestes; comando para definir o nível |

## 4. Pontos de integração (tabela 12.2) e proposta de arquitetura
| Sistema | Existe? | Onde | Como integrar | Protegido? |
|---|---|---|---|---|
| Nível, XP e progressão | Sim | `Abilities/EZProgressionComponent.h` | Assinar `OnLevelUp`; o teto de 150 exige mudar `MaxLevel` (pergunta 16) | Não listado (componente do herói) |
| DataAssets de região e nível | Não (JSON do web) | `Data/WebExport/runtime/WORLD_ZONES.json` | `SafeCitiesTable` (DataTable) lendo esses dados | Não |
| Save | Sim, v6 | `SaveSystem/EZSaveGame.h`, `EZSaveSubsystem.h` | Campo novo `UnlockedStructures` com versão 7 e valor padrão vazio | Não |
| UI do mapa e marcadores | Só radar | `UI/EZHUDWidget` | Widget novo de mapa lendo os DataAssets | Não |
| Fast travel | Sim | `WorldSystem/EZPortal.h`, `EZTravelSubsystem.h` | Obelisco = `AEZPortal` com id novo, por dados | Não |
| Movimentação e habilidades | Sim (sem voo) | `Characters/EZHeroCharacter.h` | Só leitura; acesso às ilhas por portal ou elevador | **Sim** |
| Clima e dia/noite | Sim | `WorldSystem/EZWeatherSubsystem.h`, `EZWorldClock.h` | `MPC_Weather` nos materiais novos | Não |
| World Partition e Data Layers | WP sim; Data Layers não | `Tools/Mundo/streaming.py`, `UEZWorldLibrary` | Data Layers novas por estrutura e ilha | Não |
| IA, spawn e fauna | Sim | `Characters/EZFaunaCharacter.h`, `Combat/EZCombatDirector.h` | Spawn por DataAsset; sem mexer no combate | **Sim** (combate) |
| Cheats e debug | Parcial | `ez.IrPara`, `Tools/Testes/` | `ez.Nivel`, `ez.Desbloquear` e `ez.DataLayer` em código novo, fora de Shipping | Não |
| Combate, personagem, criador, armaduras | Sim | seção 2.m | Somente leitura | **Sim** |

**Proposta (12.3), para aprovação:**
- Criar o plugin de projeto `Plugins/EclipseWorldExpansion/` com `EnabledByDefault: true`. Plugin de projeto ativo por padrão **não exige editar o `.uproject`** `[INFERIDO: regra da engine para plugins em Plugins/; confirmar no 1º build]`.
- O plugin terá:
  - um módulo Runtime com `UEZWorldExpansionSubsystem` (WorldSubsystem) que assina `OnLevelUp`;
  - `UEZWorldExpansionSettings` (DeveloperSettings) com `bEnableWorldExpansion`;
  - os DataAssets `CastleConfig`, `CelestialIslandsConfig` e `SafeCitiesTable`.
- Conteúdo novo em `Content/EclipseZero/Expansion/`.
- Alternativa, se preferir: uma pasta nova `Source/EclipseZero/WorldExpansion/` no módulo atual.

## 5. Baseline
Evidência: `docs/eclipse-zero/evidencias/FASE_0/baseline_log_editor.txt`, extraída de `Saved/Logs/EclipseZero.log` sem tocar no editor.

**Medido em 2026-12-11** `[VERIFICADO]`:

| Medição | Resultado |
|---|---|
| Abertura do editor (log aberto → `Engine is initialized`) | 20 s (21:45:59 → 21:46:19); o `L_Eclipse_Mundo` (World Partition) carrega em seguida |
| Avisos e erros na abertura | **6 avisos, 14 erros** (detalhe abaixo) |
| Partida do PIE no `L_Eclipse_Mundo` | **21,5 s** ("Tempo inicial total de reprodução no editor", PIE de outra sessão às 21:52:48) |
| Avisos e erros na partida do PIE (+30 s, sem o MCP) | **3 avisos, 0 erros** |
| Memória do editor em PIE (`memreport -full`, 21:54) | 14,1 GB físicos (pico de 17,3 GB), 23,6 GB virtuais; o PC tinha 3,7 GB livres de 32,7 GB |

Detalhe dos avisos e erros na abertura:
- 14 × `LogAutomationTest: Error: Condition failed`, todos no mesmo instante da inicialização (00:46:14.480). A origem não foi identificada `[NÃO VERIFICADO]`.
- 2 × `LogConsoleManager`: `r.Shadow.Virtual.Enable` do Scalability foi ignorado porque a configuração do projeto tem prioridade.
- 2 × `LogSlateStyle`: estilo `MetaHumanAuthenticationMenu` ausente.
- 1 × `LogTextureGraph`.
- 1 × aviso de licença do MCP.

Detalhe da partida do PIE:
- 2 × `LogCharacterMovement` "Max iterations 8 hit" no `BP_Enemy_LoboRaiz` (pico de quadro na partida);
- 1 × `LogSlate` (cache de fontes).

Erros que **não são do jogo**: `LogModelContextProtocol` "Call to unknown method server/discover" a cada conexão de cliente MCP.

**Não medido `[NÃO VERIFICADO]`:**
- **FPS e tempo de quadro.**
  - O editor está em PIE com outra sessão (prédios HD, fotos e `memreport`).
  - Um jogo standalone ao mesmo tempo não cabe na RAM: restavam 2,6 GB livres, o editor ocupava 13,8 GB, e o jogo precisa de 7,8 a 9,4 GB pelos benchmarks de novembro. Isso poderia derrubar o editor compartilhado.
  - O script pronto fica em `docs/eclipse-zero/evidencias/FASE_0/baseline_fase0.sh` (método do `Tools/Testes/bench_clima.sh`).
  - Rodar com o editor fechado ou sem PIE ativo:
    1. `bash docs/eclipse-zero/evidencias/FASE_0/baseline_fase0.sh nascimento ""`
    2. `bash docs/eclipse-zero/evidencias/FASE_0/baseline_fase0.sh campo ",ez.IrPara 12889 -19420 160"`
  - O script não grava save: o autoteste `-EZAutoTest` (`EZPlayerController.cpp:68-90`) **não é usado**, porque soma 150 de XP e grava no espaço 0. O hash dos `.sav` está na evidência para conferir depois.
- **Verificação de regressão 13.5:**

  | Item | Situação |
  |---|---|
  | O editor abre | ✔ (log acima) |
  | O PIE inicia | ✔ (log acima) |
  | O personagem se move, o combate básico funciona, o criador abre | `[NÃO VERIFICADO]`: exige controlar o PIE de outra sessão; há scripts prontos (`Tools/Testes/teste_jogo_pie.py estado/golpe/combo`, `teste_menu.py`) |
  | Um save antigo carrega | `[NÃO VERIFICADO]`: a etapa `carregar` usa o F9 sobre o espaço 0 do usuário |

Medições históricas `[VERIFICADO nos docs]`, até haver o FPS de hoje:
- Jogo a ~45 fps (game thread 22 ms, GPU 15 ms), medido com `Tools/Testes/perfil_quadro.py` (CsvProfile) `[GRAFICOS_UNREAL.md:22]`.
- PIE a ~3792×2200 `[TERRENO_VEGETACAO_ESTRUTURAS.md:163-167]`:
  - arredores da Aurora: GPU 15,5 ms, game thread 23,6 ms;
  - floresta de Velmora: GPU 20,5 ms, game thread 25,8 ms.
- Standalone a 1440p na floresta de Velmora do `L_Eclipse_Mundo_8k` (2026-11-28) `[Saved/Profiling/bench_clima.txt]`:

  | Clima | Mediana do quadro | GPU | RAM |
  |---|---|---|---|
  | `dense_fog` | 21,4 ms | 17,2 ms | 7,8 GB |
  | `thunderstorm` | 64,0 ms | 62,4 ms | 9,4 GB |
  | `blizzard` | 96,5 ms | 94,2 ms | 8,7 GB |

- Aviso "Video memory has been exhausted" no PIE (ESTADO_ATUAL).
- Comandos de teste conhecidos:
  - `python -I Tools/UnrealRemote/ez_remote.py <script>`;
  - `Tools/Testes/pie.py estado`;
  - `perfil_quadro.py`.
- Standalone: o comando `UnrealEditor.exe EclipseZero.uproject <mapa> -game -windowed -ResX -ResY -csvCaptureFrames=N -ExecCmds=...` foi usado em 2026-11-28 pelo `Tools/Testes/bench_clima.sh` `[VERIFICADO: Saved/Profiling/bench_clima.txt]`; hoje não rodou (motivo acima).
- Cena de referência proposta: praça da Aurora no `L_Eclipse_Mundo` (o ponto de foto `9130 -18052`, ESTADO_ATUAL.md:30).
- Medir quando o editor estiver livre, com a janela em foco: fora de foco o PIE cai para ~3 fps.

## 6. Riscos
| Risco | Impacto | Prob. | Mitigação |
|---|---|---|---|
| Sem VCS + várias sessões no mesmo projeto | Alto | Alta | `git init` com LFS (pergunta 14); uma sessão por vez no editor |
| RAM de 32 GB: o editor em PIE usa de 14 a 17 GB e o standalone de 8 a 9 GB | Alto | Alta | Medir e testar uma coisa por vez; nunca jogo standalone com o editor em PIE |
| Disco com 91 GB livres | Alto | Alta | Orçamento de download do Fab; limpar DDC e `Saved/` antigos |
| Nível máximo 100 × Lv 150 | Alto | Certa | Decisão do usuário (pergunta 16) |
| Ilhas Celestes inexistentes | Médio | Certa | Fase 2.2 cria do zero (pergunta 15) |
| VRAM já no limite (12 GB) | Alto | Alta | Orçamentos da seção 8; texturas 2K/1K (decisão de 2026-12-05) |
| Torre de 500 m (sombras, culling, nuvens) | Médio | Média | Blockout primeiro, HLOD, medir |
| Substrate + materiais de terceiros (Fab) | Médio | Média | Compilar e medir cada pacote antes de usar no mundo |

## 7. Dependências entre fases
0 → 1 (mapa 4x: decidir se é o `L_Eclipse_Mundo_8k`) → 2 (cidades nos platôs do 8k) → 2.1 (precisa da cidade de Lv 150 e do teto de nível) e 2.2 (independe da 2.1; precisa só da 1) → 3 (estradas e obeliscos; o 8k já tem 18 caminhos) → 4 → 5 (rios e lagos do 8k) → 6 (Metrópole subterrânea já existe no 8k) → 7.

## 8. Orçamentos técnicos (PROPOSTOS — valem só depois de aprovados)
| Item | Proposta |
|---|---|
| Módulo de castelo (Nanite) | até 1,5 M tri por módulo; colisão simples ≤ 2 mil tri |
| Prop sem Nanite | LOD0 ≤ 50 mil tri, 3 LODs |
| Texturas | 2K para estruturas principais, 1K para props (decisão de 2026-12-05); 4K só no Kael |
| Draw calls na vista do castelo | ≤ 4.000 com HLOD |
| VRAM do conteúdo novo por região | ≤ 1,5 GB |
| Hitch de streaming | ≤ 50 ms por célula |
| Estruturas ao redor do castelo | **300** (instancing/PCG) |

## 9. Plano por fase (resumo)
| Fase | Funcionando no jogo ao final | Verificação (13.1) | Reverter |
|---|---|---|---|
| 1 | 8k como mapa do jogo, carregando por streaming | N1 + N2 | Voltar o mapa padrão para `L_Eclipse_Mundo` |
| 2 | 15 cidades com zona segura e dados (`SafeCitiesTable`) | N1 + N2 | Data Layers das cidades desligadas |
| 2.1 | Castelo na cidade de Lv 150 (blockout → arte), com desbloqueio e save | N1 + N2 | `bEnableWorldExpansion` |
| 2.2 | Arquipélago com rota de acesso, uma Data Layer por ilha | N1 + N2 | Data Layers / flag |
| 3–6 | Estradas e obeliscos, vilas, água e fauna, cidade subterrânea | N1 + N2 | Flag / Data Layers |
| 7 | Build empacotada de ponta a ponta | N3 | — |

## 10. Perguntas em aberto
1–13: as do prompt (seção 11). Respostas parciais desta auditoria:
- (1) as imagens estão em `Reference/`;
- (3) não há voo, planar nem montaria;
- (4) Blender MCP sim, Meshy não conferido;
- (5) a água em ilhas é provavelmente viável, a testar;
- (9) o projeto tem C++, e a proposta está na seção 4;
- (10) há teleporte, mas não há comando de nível;
- (11) não há DataAsset de FPS;
- (13) o baseline ficou para quando o editor estiver livre.

Novas:
14. **Controle de versão:** respondida em 2026-12-12 com o repositório `Nansinyx26/Eclipse_zero`.
    - Falta decidir o `Content/`. O repositório é **público**:
      - o conteúdo do Fab/Marketplace não pode ser redistribuído;
      - o LFS gratuito do GitHub dá ~10 GiB, e o `Content/EclipseZero` sozinho tem 18 GB.
    - Opções:
      - (a) só código e docs no público, como está hoje;
      - (b) tornar o repositório privado e pôr o conteúdo próprio no LFS, com plano pago;
      - (c) conteúdo só nos backups locais.
15. **Ilhas Celestes "já existentes":** não existem no projeto. Crio do zero na 2.2? O "sistema celeste" atual (astros) fica como está?
16. **Nível máximo 150:** o `MaxLevel` está fixo em 100 no componente de progressão. Posso mudar para 150, ou levar para dados?
17. **Mapa 4x da Fase 1:** é o `L_Eclipse_Mundo_8k`, já criado (lado ×4, área ×16)? Ou outra expansão?
18. **Nomes dos biomas:** o mapa artístico usa Floresta Sombria, Deserto de Sáhr, Montanhas de Gelo e Cratera Infernal; o projeto usa Velmora, Seraph, Asterion e Obsidiano (do jogo web). Quais valem?
