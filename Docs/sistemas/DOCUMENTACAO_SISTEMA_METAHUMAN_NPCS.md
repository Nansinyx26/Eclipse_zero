# Sistema de NPCs MetaHuman — auditoria, diagnóstico e plano

Pedido: prompt-mestre "SISTEMA COMPLETO DE NPCs METAHUMAN | ECLIPSE ZERO" (UE 5.8.4). O prompt exige auditoria e
relatório com diagnóstico e plano **antes** de qualquer mudança estrutural.

**Situação (2026-12-05): Etapa 1 (auditoria) concluída. Etapa 2 (protótipo: Bento) aprovada pelo usuário;
preparação sem editor feita (voz do Bento convertida, rota do lip sync decidida, §7). O resto da Etapa 2 precisa do
editor, que outra sessão está usando: aguardando a vez.**

## 0. Como a auditoria foi feita
- Sem abrir o editor (outra sessão usava a Unreal na mesma hora): só leitura de arquivos.
- Ferramenta reproduzível: `python -I Tools/Mundo/auditar_npcs_metahuman.py` → `Data/Mundo/auditoria_npcs_metahuman.json`
  (lista completa por personagem e por ator).
- Fontes lidas:
  - **Original**: `Data/WebExport/runtime` (WORLD_ZONES, CIDADE, BAIRRO, ROTINA), `dublagem/npcs/`,
    `js/assets/vozes_npcs.js`, `js/mundo/vozes.js`.
  - **Unreal**: pacotes de ator dos dois mapas (`Content/__ExternalActors__/…`, onde ficam o `NpcId` e a malha),
    `Source/EclipseZero/Characters/EZNpcCharacter.*`, `EclipseZero.uproject`, os `.uplugin` da engine e
    `Content/EclipseZero/Characters/MetaHumans`.
  - **Documentos**: `METAHUMAN_SISTEMA.md`, `KAEL_METAHUMAN.md`, `NPCS_FEMININOS.md`, `CIDADES_SEGURAS.md` e
    `CIDADES_PERIGOSAS.md`.
- **Não verificado: o tutorial da Epic** citado no prompt (dev.epicgames.com/…/LZ5o). A página só carrega com
  JavaScript, a busca automática trouxe só o título e o navegador interno bloqueou o site por permissão. O plano
  abaixo usa só o que está instalado na 5.8.4. Quando o usuário liberar o site ou colar o texto, o plano será
  conferido contra o tutorial.

## 1. Auditoria

### 1.1 NPCs do original (encontrados: 104 personagens)
- **104 personagens em 30 zonas**:
  - todos em `WORLD_ZONES`;
  - os 26 moradores de `CIDADE`/`BAIRRO` são os mesmos personagens, com o mesmo `persona.id`.
- **Modelos e aparência**:
  - o original desenha os NPCs com 3 modelos procedurais e variantes: `civil` 80, `ancia` 17, `cientista` 7;
  - só 9 têm um modelo próprio do Meshy;
  - 1 tem retrato (Bardo).
- **Agenda e conversas**: 12 têm agenda (`ROTINA`). Há conversas entre moradores (`CONVERSAS`) e resmungos (`RESMUNGOS`).
- **Dublagem** (gerada com ElevenLabs fora do jogo):
  - 91 personagens com voz própria: 596 falas, 57,4 min, 20 vozes;
  - **44 com voz feminina, 47 com voz masculina e 13 sem voz** (os "MERCADOR" genéricos e a Batedora da Barricada);
  - cada fala está em `dublagem/npcs/<id>/<FNV-1a do texto>.mp3`; a duração está no manifesto `vozes_npcs.js`.
  - Nenhuma fala foi importada na Unreal.
- **Gênero**: o original não tem campo de gênero. O sinal confiável é a voz.

| Zona | Nome | Estilo (tema do original) | Segurança | NPCs no original | Na Unreal | A criar | Com voz | Com rotina |
|---|---|---|---|---|---|---|---|---|
| `metro_centro` | Praça Central da Metrópole | cyberpunk | segura | 8 | 8 | 0 | 7 | 0 |
| `nexus_portao` | Portão de Nexus | cyberpunk | segura | 3 | 0 | 3 | 2 | 0 |
| `nexus_mercado` | Mercado Vertical | cyberpunk | perigosa | 3 | 0 | 3 | 3 | 0 |
| `metro_mercado` | Mercado Neon | cyberpunk | segura | 2 | 2 | 0 | 2 | 0 |
| `nexus_avenida` | Avenida Central | cyberpunk | perigosa | 1 | 0 | 1 | 1 | 0 |
| `nexus_metro` | Metrô Abandonado | cyberpunk | ? | 1 | 0 | 1 | 1 | 0 |
| `metro_pub` | Pulso Neon | cyberpunk | segura | 1 | 1 | 0 | 1 | 0 |
| `nz_santuario` | Santuário da Resistência | digital (Nexus Zero) | segura | 6 | 0 | 6 | 5 | 0 |
| `rc_cidadela` | Cidadela dos Sobreviventes | fantasia sombria | segura | 6 | 0 | 6 | 5 | 0 |
| `aurora` | Refúgio da Aurora | medieval-fantasia | segura | 14 | 14 | 0 | 14 | 0 |
| `mercado` | Mercado Afundado | medieval-fantasia | segura | 6 | 6 | 0 | 6 | 0 |
| `aurora_bairro` | Bairro da Muralha | medieval-fantasia | segura | 6 | 6 | 0 | 6 | 4 |
| `seraph_oasis` | Oásis de Seraph | medieval-fantasia | segura | 4 | 0 | 4 | 3 | 0 |
| `asterion_acampamento` | Acampamento da Encosta | medieval-fantasia | segura | 4 | 0 | 4 | 3 | 0 |
| `obsidiano_posto` | Posto da Borda | medieval-fantasia | segura | 4 | 0 | 4 | 3 | 0 |
| `velmora_clareira` | Clareira dos Sinais | medieval-fantasia | segura | 3 | 3 | 0 | 2 | 0 |
| `lagoa_cais` | Cais Luminoso | medieval-fantasia | segura | 3 | 0 | 3 | 2 | 0 |
| `velmora_pedramusgo` | Vilarejo de Pedramusgo | medieval-fantasia | segura | 3 | 3 | 0 | 2 | 0 |
| `velmora_moinho` | Vilarejo do Moinho | medieval-fantasia | segura | 3 | 3 | 0 | 2 | 0 |
| `praca` | Praça Carmesim | medieval-fantasia | perigosa | 2 | 2 | 0 | 2 | 0 |
| `velmora_lago` | Lago Escuro | medieval-fantasia | perigosa | 2 | 2 | 0 | 2 | 0 |
| `lagoa_ilha` | Ilha dos Cristais | medieval-fantasia | perigosa | 2 | 0 | 2 | 2 | 0 |
| `asterion_fortaleza` | Fortaleza da Vigília | medieval-fantasia | perigosa | 2 | 0 | 2 | 2 | 0 |
| `aurora_taverna` | Taverna do Javali Dourado | medieval-fantasia | segura | 2 | 2 | 0 | 2 | 2 |
| `aurora_hospedaria` | Hospedaria da Chama | medieval-fantasia | segura | 2 | 2 | 0 | 2 | 2 |
| `aurora_conselho` | Conselho da Aurora | medieval-fantasia | segura | 2 | 2 | 0 | 2 | 2 |
| `aurora_quartel` | Quartel da Guarda | medieval-fantasia | segura | 2 | 2 | 0 | 2 | 2 |
| `aurora_animais` | Viveiro dos Alves | medieval-fantasia | segura | 2 | 2 | 0 | 2 | 0 |
| `laboratorio` | Laboratório Esquecido | (tema carmesin) | perigosa | 1 | 1 | 0 | 1 | 0 |
| `cm_barricada` | Barricada da Estrada | pós-apocalíptico urbano | segura | 4 | 0 | 4 | 2 | 0 |
| **Total** | **30 zonas** | | | **104** | **61** | **43** | **91** | **12** |

Notas sobre a tabela:
- "Estilo" é a leitura do `theme` de cada zona no original, uma proposta para escolher roupa e aparência.
- "Segurança" vem das listas `CIDADES_SEGURAS.md` e `CIDADES_PERIGOSAS.md`.

| Estilo | morador | comércio | serviço | guarda | missão | Total |
|---|---|---|---|---|---|---|
| medieval-fantasia | 16 | 9 | 30 | 6 | 8 | 69 |
| cyberpunk | 6 | 4 | 7 | 0 | 2 | 19 |
| fantasia sombria (Ruínas Carmesins) | 0 | 1 | 3 | 1 | 1 | 6 |
| digital (Nexus Zero) | 0 | 1 | 4 | 0 | 1 | 6 |
| pós-apocalíptico urbano (Cidade Morta) | 1 | 1 | 0 | 1 | 1 | 4 |

A função vem dos dados do original (`merchant`, `quest`, `servicos`, `papel`). "Serviço" = ferreiro, curandeiro,
treinador, estalagem etc.

**Os 43 a criar** existem no original e ainda não estão em nenhum mapa. Não são personagens inventados.
| Zona | Personagem | Papel | Função | Voz (falas) |
|---|---|---|---|---|
| `nexus_avenida` | TECA | Contato da Resistência | morador | teca (3) |
| `nexus_mercado` | OTTO | Ferreiro do Mercado Vertical | serviço | otto (6) |
| `nexus_mercado` | LUZ | Artesã de circuitos | serviço | luz (3) |
| `nexus_mercado` | BRUNO | Vendedor de rádios | morador | bruno (3) |
| `nexus_metro` | MOURA | Contrabandista | morador | moura (4) |
| `nexus_portao` | MERCADOR | — | comércio | — |
| `nexus_portao` | DESERTOR DE NEXUS | Ex-técnico da cúpula | missão | desertor (12) |
| `nexus_portao` | KIRA | Líder da Resistência | morador | kira (11) |
| `nz_santuario` | MERCADOR | — | comércio | — |
| `nz_santuario` | O ÚLTIMO ENGENHEIRO | Último engenheiro do NEXUS | missão | nz_engenheiro (10) |
| `nz_santuario` | ADA | Forjadora de código | serviço | nz_ada (7) |
| `nz_santuario` | ECO | Curandeira da memória | serviço | nz_eco (7) |
| `nz_santuario` | BIT | Artesão de núcleos | serviço | nz_bit (7) |
| `nz_santuario` | OREN | Mestre de armas | serviço | nz_oren (5) |
| `rc_cidadela` | MERCADOR | — | comércio | — |
| `rc_cidadela` | GUARDIÃ DA CIDADELA | Guardiã da Cidadela | missão | ruc_guardia (10) |
| `rc_cidadela` | TOR | Ferreiro da cidadela | serviço | ruc_tor (7) |
| `rc_cidadela` | SABÁ | Curandeira | serviço | ruc_saba (7) |
| `rc_cidadela` | MILO | Escriba e artesão | serviço | ruc_milo (7) |
| `rc_cidadela` | CAPITÃ YARA | Treinadora da Guarda | guarda | ruc_iara (5) |
| `asterion_acampamento` | MERCADOR | — | comércio | — |
| `asterion_acampamento` | ALPINISTA | Alpinista | missão | alpinista (11) |
| `asterion_acampamento` | SARGENTO BRAM | Treinador da Vigília | serviço | bram (7) |
| `asterion_acampamento` | SOFIA | Irmã de um alpinista | morador | sofia (5) |
| `asterion_fortaleza` | GUNNAR | Ferreiro da guarnição | serviço | gunnar (4) |
| `asterion_fortaleza` | NEVA | Artesã e curandeira | serviço | neva (8) |
| `lagoa_cais` | MERCADOR | — | comércio | — |
| `lagoa_cais` | PESCADORA | Pescadora | missão | pescadora (11) |
| `lagoa_cais` | VELHO ZÉ | Pescador | morador | ze (8) |
| `lagoa_ilha` | IARA | Curandeira da ilha | serviço | iara (7) |
| `lagoa_ilha` | DÉCIO | Técnico do farol | morador | decio (6) |
| `obsidiano_posto` | MERCADOR | — | comércio | — |
| `obsidiano_posto` | FORJADOR | Forjador | missão | forjador (11) |
| `obsidiano_posto` | MESTRA ÍGNEA | Mestra ferreira | serviço | ignea (12) |
| `obsidiano_posto` | CINZA | Curandeira e alquimista | serviço | cinza (7) |
| `seraph_oasis` | MERCADOR | — | comércio | — |
| `seraph_oasis` | NÔMADE | Nômade das dunas | missão | nomade (11) |
| `seraph_oasis` | SALMA | Caravaneira | morador | salma (9) |
| `seraph_oasis` | ABEL | Curandeiro do oásis | serviço | abel (9) |
| `cm_barricada` | MERCADOR | — | comércio | — |
| `cm_barricada` | BATEDORA DA BARRICADA | — | missão | — |
| `cm_barricada` | CABO MENDES | Vigia da barricada | guarda | cm_mendes (9) |
| `cm_barricada` | TONHÃO | Mecânico da barricada | morador | cm_tonho (6) |

Esses 43 dependem das zonas existirem nos mapas: nenhuma dessas zonas está construída (`CIDADES_SEGURAS.md`).

### 1.2 NPCs na Unreal hoje
**Atores e malhas**
- **86 atores `AEZNpcCharacter`**:
  - `L_Eclipse_Mundo` (o mapa que o jogo abre) tem 75;
  - `L_Eclipse_Mundo_8k` tem 11 (a Metrópole subterrânea).
- **Nenhum usa MetaHuman.** Todos usam 7 malhas genéricas do Meshy, riggadas pelo `rig_heroi.py`:

  | Malha | Atores |
  |---|---|
  | camponesa | 33 |
  | operário | 18 |
  | comerciante | 12 |
  | guarda | 8 |
  | ferreiro | 8 |
  | hacker | 6 |
  | Bardo | 1 |

**Problemas nos dados**
- **Duplicados:** 14 personagens têm 2 cópias no mesmo mapa (Aurora): `aur_berta`, `aur_brasa`, `aur_caio`,
  `aur_dante`, `aur_iris`, `aur_lia`, `aur_mae_ana`, `aur_otto`, `aur_salvio`, `aur_teo`, `aur_veridiana`,
  `mes_camponesa`, `mes_gm`, `mes_guarda`. Uma cópia vem da zona (`zona:NOME`) e a outra da persona.
- **Nos dois mapas:** 11 personagens da Metrópole estão nos dois mapas. Isso é esperado: a Metrópole foi montada nos dois.
- **Corpo de gênero trocado** (voz × corpo): 29 personagens. A camponesa é o único corpo feminino confirmado; 2 casos
  usam a malha `hacker`, cujo gênero não foi confirmado. Lista completa em `corpo_trocado` no JSON. Exemplos: Capitã
  Irene, Mestra Brasa, Veridiana e Kira (voz feminina, corpo masculino); Caio, Dante, Otto e Brutus (voz masculina,
  corpo da camponesa).

**O que `AEZNpcCharacter` já faz** (reaproveitar, não duplicar)
- Identidade e persona: id, nome, papel e personalidade.
- Diálogo: saudações, temas (pergunta → resposta) e rumores.
- Serviços: mercador, missão, região e nível.
- Agenda por hora com o relógio do mundo (`FEZRoutineStep`: trabalho, patrulha, sentar, dormir, conversar, fora).
- Conversas entre moradores com balão de fala, e resmungos quando acordado.
- Locomoção por blend space e poses sentado/deitado.

**O que falta nele**
- **Movimento:** anda em linha reta (`AddMovementInput`). O `AAIController` existe, mas sem `MoveTo` e sem NavMesh;
  **nenhum dos dois mapas tem NavMesh**.
- **Animação:** Single Node (troca seca, sem Animation Blueprint).
- **Rosto:** sem rosto animado, sem voz, sem lip sync.
- **Desempenho:** sem LOD de animação nem budget (tick todo quadro, sem `VisibilityBasedAnimTickOption`/URO).

### 1.3 Humanos hostis (são inimigos, não NPCs)
O §4 do prompt pede bandidos, mercenários, soldados inimigos, cultistas e caçadores. No original, os humanos hostis
são inimigos do sistema de combate (`ENEMY_TYPES`/`ENEMY_VARIANTS` → `AEZEnemyCharacter`):
- **Humanos pelo nome:**
  - Legionário de Ferro, com as variantes `executor` e `cavaleiro_rubro`;
  - Sacerdote do Eclipse;
  - Caçador da Legião, com a variante `atirador`.
- **Criaturas (ficam fora do MetaHuman, como manda o prompt):** golem, escorpião, medusa, lobos, drones etc.

Esses inimigos humanos ainda não têm modelo na Unreal. Convertê-los para MetaHuman é uma decisão separada, para
depois da Etapa 8.

### 1.4 MetaHuman no projeto
- **Creator:** MetaHuman Creator 5.8.4 (beta) ligado. Core Data instalado. Conta Epic conectada no editor (o auto-rig
  e as texturas são serviço em nuvem da Epic).
- **Personagens de teste:** `MH_Teste_Masculino` e `MH_Teste_Feminino`, montados `OPTIMIZED` + `HIGH` (4 LODs,
  ~265 MB cada).
- **Animações:** 27 animações redirecionadas para `metahuman_base_skel` (`MetaHumans/Animation`).
- **Catálogo:** `DA_MetaHumanCatalogo` (15 cabelos, 7 sobrancelhas, 8 barbas, 6 bigodes, 8 peles, 8 olhos) e
  64 `GroomBinding`.
- **Kael:** usa MetaHuman só no rosto e cabelo, sobre o corpo original (`AEZHeroCharacter`: `MetaHumanVisual` =
  ChildActor; modos corpo inteiro / `bMetaHumanHeadOnly`). Esse código é o modelo para os NPCs.
- **Disco:** `Content/EclipseZero/Characters/MetaHumans` = **8,6 GB**. 7,5 GB são as 29 cabeças de trabalho em
  `Presets/Geo` (~260 MB cada; candidatos do Kael e variantes do criador).
- **Core Data da engine** (`MetaHumanCharacter/Content/Optional`):
  - 29 presets (Ada … Zuri);
  - 1.387 assets de cabelo;
  - animações de modelo: `Expression_Loops`, `Facial_Poses`, `Technical_Loops` e locomoção `UEFNAnimPreset`;
  - **roupas: só a roupa padrão** (`DefaultGarment`, 227 assets).

### 1.5 Plugins da 5.8.4 (instalados na engine)
Nenhum precisa ser comprado.
| Plugin | Estado | No projeto | Uso no sistema |
|---|---|---|---|
| MetaHuman Creator (`MetaHumanCharacter`) | beta | **ligado** | criar/montar as bases |
| MetaHuman Animator (inclui `MetaHumanSpeech2Face`) | estável (5.0.0) | desligado | rosto a partir do áudio, no editor (offline) |
| Streaming Audio Driven Animation | **beta** | desligado | lip sync em tempo real a partir do áudio |
| MetaHuman Crowd | **experimental** (Mass, MassCrowd, Mover, ChaosOutfit) | desligado | multidões (avaliar só no fim) |
| Animation Budget Allocator | estável | desligado | orçamento de animação por quadro |
| Significance Manager | estável | desligado | prioridade por distância/visibilidade |
| StateTree / GameplayStateTree | estável | desligado | comportamento (rotina, patrulha, conversa) |
| Smart Objects | estável | desligado | bancos, balcões, bancadas |
| Pose Search (Motion Matching) | estável | desligado | locomoção natural (opcional) |
| GameplayBehaviors | — | ligado | — |

## 2. Diagnóstico por item do prompt
| § | Pedido | Hoje | Falta |
|---|---|---|---|
| 2 | MetaHuman como padrão | 0 NPCs | bases montadas, componente de aparência no NPC |
| 3 | Variedade (rosto, pele, idade, altura, cabelo, roupa) | 7 malhas genéricas para 86 atores, 29 com corpo trocado | variação por parâmetros (rosto/pele/olhos/cabelo/altura) sobre poucas bases; **roupas por profissão/região: o Core Data só tem a roupa padrão** (maior lacuna) |
| 4 | NPCs por região | 61 personagens em 2 mapas; 43 sem zona construída | aparência por estilo (medieval, cyberpunk, sombrio, digital, pós-apocalíptico); hostis humanos são inimigos (§1.3) |
| 5 | Animações naturais | Single Node: locomoção + sentar/deitar | ABP reutilizável (máquina de estados, idles variados, gestos, conversa, trabalho, reações); rosto (piscar, olhar) |
| 6 | Rosto, diálogo, lip sync | texto + balão; nenhuma voz importada | importar as 596 falas, tocar a voz certa (FNV-1a), lip sync (Speech2Face ou Streaming ADA), expressões |
| 7 | IA e rotinas | agenda por hora (12 com rotina), linha reta | NavMesh nos mapas, `MoveTo`, StateTree, Smart Objects, guardas reagindo a ameaça |
| 8 | Otimização (LOD alto/médio/baixo/fora) | nada | §3.3 abaixo |
| 9 | Arquitetura reutilizável | classe C++ com dados da persona | componente de aparência + Data Assets; reaproveitar `AEZNpcCharacter` (não criar outra classe de NPC) |
| 10 | Integração com o mundo | posições do original; sem navegação | NavMesh, colisão, portas (`AEZDoor` existe), horário (relógio existe) |
| 11 | Compatibilidade 5.8.4 | Creator beta funcionando | plugins da tabela 1.5 a ligar por etapa; tutorial da Epic a conferir |
| 12 | Testes | — | critérios do §5 abaixo |

## 3. Plano e arquitetura proposta

### 3.1 Arquitetura (reaproveita o que existe)
- **`AEZNpcCharacter` continua sendo o NPC.** Ganha um componente novo, por exemplo `UEZNpcAppearanceComponent`, que
  monta o MetaHuman a partir de um Data Asset de aparência:
  - mesma técnica do Kael (ChildActor com o BP montado, ou componentes de corpo, rosto e grooms);
  - modos corpo inteiro ou só cabeça;
  - os dados de persona, diálogo e agenda que os scripts já gravam ficam como estão.
- **Dados:** `DA_EZ_NPC_Appearance` (Data Asset por NPC ou por arquétipo):
  - base MetaHuman;
  - parâmetros de rosto, pele, olhos e cabelo;
  - groom e roupa;
  - altura;
  - perfil de LOD.

  Tabela `DT_EZ_NPC_Profiles` gerada do original pelo script de auditoria (id, nome, região, estilo, função,
  gênero da voz, voz, agenda).
- **Animação:**
  - `ABP_EZ_NPC` no `metahuman_base_skel`: locomoção, idles por profissão (Free Idle Animation Pack, 235 assets),
    sentar/deitar, gestos de conversa, slot para montagens de trabalho;
  - rosto com o ABP de rosto do MetaHuman, mais os loops de expressão do Core Data.
- **IA:** `AAIController` + StateTree (as atividades de `FEZRoutineStep` viram estados) + Smart Objects + NavMesh.
- **Pastas:** `Content/EclipseZero/Characters/NPCs/{Core,Appearance,Animation,AI,Dialogue,Audio,Medieval,Cyberpunk,
  Hostile,Quest,Shops,Guards}`. As bases MetaHuman ficam em `Characters/MetaHumans`, como hoje. Cada pasta só é criada
  quando houver conteúdo de verdade nela.

### 3.2 Variedade sem estourar o disco
- **Bases poucas, variação por parâmetro.**
  - Montar 6 a 8 bases (feminina/masculina × idade × biotipo), não uma por NPC: cada base `HIGH` ocupa ~265 MB.
  - Cada NPC varia em cima da base: deformações de rosto (morphs, pipeline já começado em
    `mh_variantes_rosto.py`), cor de pele, olhos e cabelo (material), groom entre os 1.387 do Core Data, altura e
    acessórios.
  - Regra do prompt: nada de rosto repetido entre NPCs próximos. O protótipo mede quantas combinações ficam realmente
    diferentes.
- **Roupas** (decisão do usuário):
  - (a) roupa padrão do MetaHuman com cores por região (pouca variedade);
  - (b) modo "só cabeça", como no Kael: rosto/cabelo MetaHuman sobre os corpos do Meshy, que já vestem a roupa da
    profissão. Exige corrigir o gênero dos 29 corpos e só existe 1 corpo feminino;
  - (c) roupas novas modeladas no Blender e ajustadas ao corpo MetaHuman (melhor resultado, mais trabalho);
  - (d) roupas grátis do Fab (exige login do usuário, nenhuma compra).
  - Recomendação: protótipo com (a) e (b) lado a lado para o usuário escolher; (c) depois, por região.
- **Corpos trocados:** passam a usar o gênero da voz do original.

### 3.3 Níveis de qualidade (§8)
| Nível | Quando | Malha/cabelo | Rosto | Animação/IA |
|---|---|---|---|---|
| Alto | até ~15 m, ou em diálogo/missão | LOD0–1; cabelo em fios na qualidade Alta, cards nas outras | ABP de rosto + RigLogic, piscar, olhar, lip sync | tick todo quadro |
| Médio | 15–40 m | LOD2; hair cards | rosto parado (sem RigLogic) | animação a cada 2–3 quadros (URO); IA 4×/s |
| Baixo | 40–100 m | LOD3; cabelo em malha | desligado | Animation Budget Allocator; IA 1×/s |
| Fora | > 100 m, fora de vista ou em outra área (interior) | escondido / `bAway` (já existe) | — | sem tick; agenda calculada só ao voltar (`SnapToSchedule` já existe) |

- **Mecanismo:**
  - Significance Manager ordena os NPCs; o componente aplica o nível;
  - LOD de groom e `ForcedLOD` do rosto por nível;
  - montagem `OPTIMIZED` nas bases.
- **Nanite e multidão:**
  - Nanite em malha com esqueleto não está garantido na 5.8.4: só avaliar;
  - MetaHuman Crowd (experimental) só se a contagem pedir.

### 3.4 Diálogo e lip sync (§6)
- **Importar a dublagem** do original: 596 mp3 → WAV pelo ffmpeg (já instalado), em `Data/Audio/VO`, fora do Content
  → SoundWaves em `/Game/EclipseZero/Audio/VO/NPCs/<id>/`.
- **Tocar a voz certa:** a fala é achada pelo FNV-1a do texto, como no `js/mundo/vozes.js`.
- **Lip sync — rota escolhida (conferida na engine em 2026-12-05): Speech2Face offline.**
  - **Speech2Face** (MetaHuman Animator): o exemplo oficial `MetaHumanAnimator/Content/Python/process_audio_performance.py`
    cria um `MetaHumanPerformance` a partir de um SoundWave (humor Auto/Neutro/Feliz/…; rosto inteiro ou só a boca;
    movimento de cabeça) e `export_performance.py` exporta a animação. Automatizável para as 596 falas; no jogo é só
    uma animação de rosto tocando junto com a voz (custo baixo).
  - **Streaming ADA** (beta): na 5.8.4 é só uma interface C++ de baixo nível (`ISpeechAnimationSolver`, sem componente
    pronto); quem usa é a fonte de Live Link local do MetaHuman (microfone/captura). Fica para fala dinâmica no futuro.
- **Expressões:** os loops de expressão do Core Data, escolhidos pela personalidade e pelo momento da conversa.
- **Sem voz:** os 13 personagens sem voz ficam em texto. Gerar vozes novas usaria o ElevenLabs (serviço pago do
  usuário): só com autorização.

### 3.5 IA e rotinas (§7)
- **Navegação:**
  - criar NavMesh nos mapas (nenhum tem hoje);
  - trocar a linha reta por `MoveTo`;
  - manter a agenda por hora que já existe.
- **Comportamento:**
  - StateTree com os estados de `FEZRoutineStep`: patrulha, trabalho, sentar, dormir, conversar, casa;
  - guardas: vigiar, patrulhar e reagir a inimigo perto (o código de combate já detecta inimigos);
  - Smart Objects nos bancos, balcões e bancadas dos interiores.

### 3.6 Etapas (§13), uma de cada vez, com critério de pronto
| Etapa | O que | Pronto quando |
|---|---|---|
| 2 Protótipo | 1 NPC completo: **Bento, o taverneiro** (`aur_bento`: voz masculina "roger", 8 falas dubladas, agenda, diálogo, interior da taverna, sem duplicata). Base montada no Creator; componente de aparência; ABP; voz importada; lip sync pelas 2 rotas; o ator Meshy dele fica escondido, não apagado | foto e vídeo no jogo, fala com lip sync, custo medido (ms de CPU/GPU, memória, disco) |
| 3 Sistema central | componente + Data Assets + `DT_EZ_NPC_Profiles` + plugins da tabela 1.5 ligados | 2º NPC montado só por dados |
| 4 Aparência | 6–8 bases + variações + roupas pela decisão do §3.2 | 10 NPCs lado a lado sem repetição visível |
| 5 Animações | ABP com idles por profissão, gestos, sentar, trabalho, reações; rosto | sem NPC parado como estátua |
| 6 IA | NavMesh, StateTree, Smart Objects, guardas | rotina de 24 h no jogo sem atravessar paredes |
| 7 Diálogos | 596 falas importadas, lip sync, expressões | todos os 91 com voz falando com a boca certa |
| 8 População | converter os 61 que já existem (resolvendo os 14 duplicados e os 29 corpos trocados, sem apagar) e criar os 43 quando as zonas existirem | contagem por zona = original |
| 9 Otimização | níveis da §3.3 | Aurora com todos os NPCs a 60 fps na RTX 5070 (qualidade Alta) |
| 10 Testes finais | §5 em várias regiões | relatório com números |

## 4. Riscos e custos
- **Custo em dinheiro: nenhum.** Nada pago é necessário. Vozes novas (ElevenLabs) e roupas do Fab dependem do usuário.
- **Plugins:** Creator e Streaming ADA são beta; MetaHuman Crowd é experimental. Pode haver mudança de comportamento.
  Por isso vai protótipo antes da conversão.
- **Disco:** cada base `HIGH` ocupa ~265 MB. Por isso poucas bases e variação por parâmetro. As 29 cabeças de
  `Presets/Geo` (7,5 GB) não são apagadas.
- **Serviço em nuvem:** o auto-rig e as texturas do Creator exigem a conta Epic no editor (hoje conectada). Se cair, é
  ação do usuário.
- **Desempenho:**
  - a game thread já está em ~15 ms (ESTADO_ATUAL), no limite dos 60 fps;
  - a Aurora tem 75 NPCs: os níveis da §3.3 são obrigatórios antes de trocar todos;
  - medir no protótipo.
- **Navegação:** criar NavMesh muda os mapas (estrutural). Fazer na Etapa 6, com teste.
- **Tutorial da Epic** não conferido (§0).

## 5. Testes obrigatórios do §12 (critérios de cada etapa)
1. **NPC masculino:** Bento (Etapa 2).
2. **NPC feminino:** Capitã Irene (voz "sarah", guarda com agenda).
3. **Comerciante.**
4. **Guarda:** Guarda Rui (patrulha).
5. **NPC de diálogo.**
6. **NPC com rotina.**
7. **NPC com animação facial.**
8. **Grupo simultâneo:** a praça da Aurora com todos.

Medir em cada um: aparência, animações, movimento, navegação, diálogo, lip sync, troca de LOD, memória e FPS, sempre
com foto e números do jogo real (não só "Blueprint criado").

## 6. Decisões pendentes do usuário
1. Aprovar a Etapa 2 com o Bento (ou indicar outro NPC). → **APROVADO (2026-11-28): Bento com MetaHuman, depois da pavimentação das cidades.**
2. Roupas: (a), (b), (c) ou (d) do §3.2. O protótipo pode mostrar (a) e (b) lado a lado.
3. Liberar dev.epicgames.com no navegador interno ou colar o texto do tutorial.
4. Duplicados da Aurora: qual cópia fica (`zona:NOME` ou a persona). Nada será apagado sem essa resposta.

## 7. Etapa 2 — protótipo do Bento (`aur_bento`)
Aprovada pelo usuário em 2026-12-05 ("Aprovar com o Bento").

**Ficha do original**
- Taverneiro da Taverna do Javali Dourado; "barrigudo e risonho; serve primeiro e pergunta depois" (pista de
  aparência para a base: corpo mais pesado, rosto de meia-idade, expressão alegre).
- Voz "roger" (masculina).
- Rotina: 0–7 h fora de vista; 7–24 h trabalho no balcão da taverna.

### Feito sem editor
- **Voz:** `python -I Tools/Audio/preparar_voz_npc.py aur_bento` (serve para qualquer morador, ou `todos`).
  - As 8 falas da ficha (2 saudações, 1 tema, 2 rumores, 3 fixas) foram casadas pelo FNV-1a com os mp3 do original e
    convertidas para WAV mono 48 kHz em `Data/Audio/VO/NPCs/aur_bento/`.
  - A tabela `falas.json` traz código, tipo, texto e duração (52,9 s no total). O original não foi tocado.
- **Montagem do MetaHuman no NPC:** mesmo padrão do herói (`AEZHeroCharacter::SetupMetaHuman`): ChildActor com o BP
  montado; animação Single Node no componente `Body` do MetaHuman; colisão desligada no MetaHuman (a cápsula do NPC
  cuida); a malha do Meshy fica escondida, não apagada.

### Feito no editor (2026-12-06, janela combinada com as outras sessões, sem PIE)
- **Checkpoint:** `Saved/Checkpoints/2026-12-06_antes_npc_bento/` (`.uproject`, `EZNpcCharacter.*`, pacote do ator do Bento).
- **Rosto escolhido pelo usuário: preset "Jorge"** (folha das 15 miniaturas oficiais dos presets masculinos, extraídas
  dos `.uasset` do Core Data sem abrir outro mapa: `Docs/Evidencias/NPCs_MetaHuman/presets_masculinos.png`).
- **Voz:** `Tools/Audio/importar_voz_npc.py aur_bento` → 8 SoundWaves em `/Game/EclipseZero/Audio/VO/NPCs/aur_bento/`
  (`SW_aur_bento_<código>`, 2,8 MB).
- **Lip sync:** `Tools/MetaHuman/mh_fala_rosto.py aur_bento <código>` → 8 animações de rosto (Speech2Face, humor
  automático, rosto inteiro + cabeça) em `/Game/EclipseZero/Animations/NPCs/aur_bento/Fala/` (`A_aur_bento_fala_<código>`).
  - Cada fala leva ~7 s para processar; a duração da animação bate com o áudio (2,40 s × 2,46 s … 10,63 s × 10,68 s).
  - O MetaHuman Animator já estava carregado: não precisou mudar o `.uproject`.
  - Disco: 14 MB de animações para 52,9 s de fala (~0,27 MB/s). As 57 min do original dariam ~0,9 GB, e as
    `PF_*` (performances, só do editor) somam outro tanto.
- **MetaHuman do Bento:**
  - `Tools/MetaHuman/mh_npc_criar.py aur_bento Jorge Bento` (cópia do preset; o original não é tocado);
  - `mh_preparar.py` (auto-rig + texturas na nuvem, 1 min 42 s);
  - `Tools/MetaHuman/mh_npc_montar.py aur_bento Bento HIGH` (OPTIMIZED, 5 min 47 s). Salva só os pacotes do NPC e
    das partes comuns, ao contrário do `mh_montar.py`, que salva todos os sujos do editor.
  - Resultado: `/Game/EclipseZero/Characters/MetaHumans/NPCs/aur_bento/Montado/MHC_NPC_Bento/BP_MHC_NPC_Bento` (corpo,
    rosto, roupa padrão, cabelo `Hair_S_HairLoss`, sobrancelhas, cílios).
  - Disco: 394 MB no total, dos quais 138 MB são o asset do Creator, que é só do editor.
- **Foto no editor:** `Tools/MetaHuman/mh_npc_foto.py` (ator temporário 500 m acima do início, câmera do lado do sol;
  `limpar` no fim). Resultado: rosto redondo e pesado, entradas no cabelo, corpo com barriga e roupa padrão
  (`Docs/Evidencias/NPCs_MetaHuman/bento_editor_folha.png`). Expressão neutra: ainda sem animação.

### Falta (na fila do editor: muralhas → prédios → compilação do Bento)
1. C++ (rascunho pronto): `AEZNpcCharacter` com `MetaHumanBlueprint`, `MetaHumanLocomotion`, `VoiceFolder`,
   `FaceAnimFolder`, `SpeakLine`; 4 linhas no `UEZDialogueWidget`. Compilação com o editor fechado (avisar as sessões).
2. `Tools/Mundo/npc_metahuman_ligar.py aur_bento <BP>` no `L_Eclipse_Mundo`.
3. PIE na taverna: aparência, rotina (7–24 h no balcão), diálogo com voz e lip sync; fotos; medir CPU/GPU e memória.
