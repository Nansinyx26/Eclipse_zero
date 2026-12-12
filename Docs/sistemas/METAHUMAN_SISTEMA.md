# MetaHuman no Eclipse Zero

Pedido da sessão 9: integrar o MetaHuman Creator (UE 5.8.4) pelo Unreal MCP e pela API Python oficial, com um
criador de personagem de jogo em runtime. **Situação (2026-11-21 18h40): dois MetaHumans de teste criados, editados
pelo toolset no MCP, com auto-rig, texturas, cabelos/pelos/roupa, montados no pipeline otimizado e testados no PIE com
as animações do jogo. Falta: criador em runtime, Animation Blueprint, perfil Android, uso como herói (seção 6).**

## 1. Verificação inicial (2026-11-21)
| Item | Resultado | Como foi conferido |
|---|---|---|
| Unreal Engine | 5.8.4, CL 58902052, build promovida | `Engine/Build/Build.version` |
| MetaHuman Creator (plugin `MetaHumanCharacter`) | Instalado na engine (beta, 1.0.0); **desligado no projeto** | `Engine/Plugins/MetaHuman/MetaHumanCharacter/*.uplugin`, `EclipseZero.uproject` |
| Demais plugins MetaHuman | SDK, CoreTech, Animator, AnimationTools, Crowd, LiveLink, CoreML, CalibrationProcessing instalados | `Engine/Plugins/MetaHuman/` |
| **MetaHuman Creator Core Data** | AUSENTE na 1ª verificação; **instalado pelo usuário** (5,8 GB em `Content/Optional`: TextureSynthesis, BodyTextures, Grooms, Clothing, Presets, Animation) | A engine exige `MetaHumanCharacter/Content/Optional/TextureSynthesis` e `/BodyTextures` (`FMetaHumanCharacterEditorModule::IsOptionalMetaHumanContentInstalled`); a pasta `Optional` não existe |
| MetaHumanGenerator Toolset | Instalado na engine (experimental, 7 ferramentas); **desligado no projeto** | `Engine/Plugins/Experimental/Toolsets/MetaHumanGenerator` |
| Registro do toolset no MCP | **Não registrado**: além de desligado, o `init_unreal.py` do toolset só registra se o Core Data existir (`MetaHumanGeneratorSubsystemWrapper.is_optional_content_installed()`) | código do plugin |
| All Toolsets | Instalado na engine (21 toolsets); desligado no projeto. **Não inclui o MetaHumanGenerator** | `AllToolsets.uplugin` |
| Unreal MCP | Ativo (`ModelContextProtocol` + `EditorToolset`, `AIModuleToolset`, `LiveCodingToolset`, `MCPClientToolset`) | `EclipseZero.uproject`, sessões anteriores |
| Python Editor Script Plugin | Ativo | `EclipseZero.uproject` |
| API Python do Creator | Presente: 19 exemplos e 14 testes em `MetaHumanCharacter/Content/Python` | leitura dos arquivos |

### Ferramentas do MetaHumanGenerator Toolset (lidas do código, não inventadas)
`create(asset_path)`, `begin_edit(object_path)`, `end_edit(session)`, `get_body_shape`/`set_body_shape`,
`get_skin_tone`/`set_skin_tone`, `get_eye_color`/`set_eye_color`.

### API Python (`unreal.MetaHumanCharacterEditorSubsystem`, pelos exemplos oficiais)
- Edição: `try_add_object_to_edit`, `is_object_added_for_editing`, `remove_object_to_edit`.
- Rosto: `get/set_face_model_coefficients`, `get_face_landmarks`, `translate_face_landmarks`, `commit_face_state`,
  `commit_head_model_settings`, `import_from_template/identity/face_dna`, `conform_to_target_meshes`.
- Corpo: `get/set_body_constraints`, `set_body_mesh`, `set_body_joints`, `commit_body_state`, `conform_body_to_target`.
- Pele, olhos, maquiagem: `commit_skin_settings`, `commit_eyes_settings`, `commit_makeup_settings`.
- Cabelos e roupas: `example_add_grooms.py`, `example_add_clothing.py` (coleção de pré-visualização / wardrobe).
- Rig e texturas (**serviço em nuvem**): `request_auto_rigging`, `request_texture_sources`.
- Montagem: `can_build_meta_human`, `build_meta_human` (pipeline `OPTIMIZED`/qualidade), `assemble_for_preview`,
  `spawn_meta_human_actor`, exportação (`example_export_tools.py`).

## 2. O que impede concluir (precisa do usuário)
1. **Instalar o MetaHuman Creator Core Data**: Epic Games Launcher → Biblioteca → UE 5.8 → Opções → marcar
   "MetaHuman Creator Core Data" → Aplicar. É um download da Epic; não dá para fazer por aqui.
2. **Entrar na conta Epic dentro do editor** (o Creator pede o login): o auto-rig e o download das texturas do rosto e
   do corpo usam o serviço em nuvem do MetaHuman; sem login a engine responde "User not logged in, please autorig
   before downloading source face textures". Sem rig o personagem não monta (`build_meta_human`).

## 3. Preparado (feito e conferido, 2026-11-21 18h06)
- `EclipseZero.uproject` habilita `MetaHumanCharacter`, `MetaHumanGenerator` e `AllToolsets` (cópia anterior em
  `Saved/EclipseZero.uproject.antes_metahuman`). Compilação do projeto com os plugins: ok (28 s).
- Editor reaberto: os 5 plugins carregados (`MetaHumanCharacter`, `MetaHumanGenerator`, `AllToolsets`,
  `MetaHumanSDK`, `MetaHumanCoreTech`); `MetaHumanCharacterEditorSubsystem` disponível no Python; classes
  `MetaHumanCharacter`, `MetaHumanCharacterEditorBuildParameters`, `MetaHumanCharacterAutoRiggingRequestParams`,
  `MetaHumanDefaultPipelineType` e `MetaHumanCharacterFactoryNew` presentes.
- `MetaHumanGeneratorSubsystemWrapper.is_optional_content_installed()` = **falso**. Log: "MetaHuman Optional Content
  folder not found. MetaHuman Creator plugin initialized with limited features" e "[MetaHumanGenerator] MetaHuman
  optional content not available, toolset not registered".
- MCP (`list_toolsets`): com o `AllToolsets`, passaram a aparecer UMG, Control Rig, Sequencer (5 toolsets),
  Niagara (5), PCG, StateTree, Physics, GAS (3), Dataflow, Plugin, ConfigSettings, AutomationTest, SemanticSearch,
  SlateInspector, GameplayTags, GameFeatures, WorldConditions, DataRegistry e Conversation. **O MetaHumanGenerator
  não aparece** (confirma o item 2.1).
- Pastas `Content/EclipseZero/Characters/MetaHumans/{Heroes,NPCs,Presets,Hair,Beards,Clothing,Armor,Materials,
  Blueprints,Animation}` criadas.
- Script de verificação: `Tools/Testes/metahuman_verificar.py` (subsistema, classes, conteúdo opcional, plugins).

## 3b. Depois do Core Data (18h20–18h40)
- Log: "[MetaHumanGenerator] Toolset registered successfully". `describe_toolset` no MCP:
  `metahuman_toolset.metahuman.MetaHumanToolset` com 8 ferramentas.
- **Login Epic:** o editor já tinha a conta conectada (log "LogMetaHumanAuth … User name"); nenhum login novo foi pedido.

## 3c. Personagens de teste (Content/EclipseZero/Characters/MetaHumans/Heroes)
| Etapa | Masculino (`MH_Teste_Masculino`) | Feminina (`MH_Teste_Feminino`) | Ferramenta |
|---|---|---|---|
| Criar o asset | ok | ok | MCP `create` |
| Corpo (altura, musculatura, gordura, masc./fem.) | 182 cm · 0,72 · 0,25 · 0 (lido de volta: igual) | 168 cm · 0,55 · 0,30 · 1 | MCP `begin_edit` → `set_body_shape` → `end_edit` |
| Pele (vermelhidão, claridade) | 0,58 · 0,38 | 0,45 · 0,20 | MCP `set_skin_tone` |
| Olhos (brilho, temperatura) | 0,35 · 0,95 (quentes) | 0,70 · 0,10 (frios) | MCP `set_eye_color` |
| Auto-rig do rosto (nuvem) | `JOINTS_AND_BLEND_SHAPES`, 97,8 s | 30,8 s | `request_auto_rigging` (`Tools/MetaHuman/mh_preparar.py`) |
| Texturas de alta resolução (nuvem) | rosto 9,6 s, corpo 3,8 s (2K) | 0,1 s / 6,2 s | `request_texture_sources` |
| Cabelos, pelos, roupa | Hair_S_Messy, Eyebrows_M_Natural, Eyelashes_S_Thin, Beard_S_Full, roupa padrão | Hair_S_LowPonytail, Eyebrows_M_Fine, Eyelashes_L_Curl, roupa padrão | `Tools/MetaHuman/mh_guarda_roupa.py` (guarda-roupa do Creator) |
| Montagem para jogo | `OPTIMIZED` + `HIGH`: BP, corpo, rosto, roupa, 4 grooms + bindings, 21 malhas de *hair cards*, 22 materiais, 40 texturas, 4 LODs | 3 grooms, 13 malhas de cards, 19 materiais, 35 texturas | `build_meta_human` (`Tools/MetaHuman/mh_montar.py`) |
| No mapa de teste (`L_Prototipo_Movimento`) | `BP_MH_Teste_Masculino` em (400, −150) | `BP_MH_Teste_Feminino` em (400, 150) | Python |
| PIE: animações do jogo | `MM_Idle_MH` tocando; rosto acompanha o corpo (cabeça 164 cm nos dois) | `MM_Attack_01_MH` tocando (cabeça 152 cm) | `Tools/MetaHuman/mh_teste_pie.py` |
| Capturas | `Docs/Evidencias/2026-11-21_metahuman_teste_sem_groom.png` e `2026-11-21_metahuman_teste_montado.png` | | |

## 3d. Animações (compatibilidade com o Eclipse Zero)
- O corpo montado usa `metahuman_base_skel` (o mesmo para todos os MetaHumans montados); o rosto, `Face_Archetype_Skeleton`
  com `ABP_Face` (RigLogic). O corpo vem **sem** Animation Blueprint.
- `Tools/MetaHuman/mh_animacoes.py`: IK Rig automático do corpo (29 cadeias, inclusive dedos) + `RTG_Mannequin_MetaHuman`
  a partir do `IK_Mannequin` dos heróis → 27 animações em `MetaHumans/Animation` (parado/andar/correr e direções, pulo,
  queda, esquiva, 4 golpes, dano, morte, blend space). São as mesmas animações-base do Kael e dos moradores
  (do manequim UE5: substituição temporária, ver RIGGING_ANIMACAO.md).

## 3e. Tamanho (para Android)
Cada personagem montado em `HIGH`: ~265 MB na pasta dele; partes comuns 279 MB; o asset do personagem (dados do
Creator, só do editor) 140 MB. Para Android: montar em `LOW` (e `OPTIMIZED`), *hair cards* em vez de fios.

## 4. Relação com o criador do original
O criador do jogo original (33 campos, peças GLB já encaixadas nos 4 corpos) continua sendo reconstruído com as peças
originais (`CRIADOR_PERSONAGEM.md`), como pede o adendo. O MetaHuman entra como trilha separada e só substitui algo
depois de validado (pedido do usuário).

## 5. Problemas encontrados
- O comentário do exemplo oficial de auto-rig cita `JOINTS_AND_BLENDSHAPES`; o enum real é `JOINTS_AND_BLEND_SHAPES`.
- `build_meta_human` pelo Python levanta exceção com mensagens de erro de assets comuns (Control Rig do painel facial
  "Cannot break link…", mapeamento ARKit "esqueleto… não é igual"), mas o log diz "Montagem … concluída com sucesso" e
  os assets saem completos. Tratado como aviso; na remontagem com grooms não apareceu.
- A melanina do cabelo (`Melanin` em `get_instance_parameters`) não foi encontrada pelo nome: a cor do cabelo ficou a
  padrão. Pendente.
- A penugem do rosto (Peachfuzz) foi aceita no guarda-roupa, mas o componente `Fuzz` ficou vazio na montagem `HIGH`.

## 3f. Criador em runtime (sessão 10)
- Bases remontadas com olhos claros e pele clara (`mh_base_neutra.py`), para os multiplicadores de cor da paleta
  funcionarem do claro ao escuro.
- `mh_catalogo.py bindings <Hair|Eyebrows|Beards|Mustaches>`: 64 `GroomBindingAsset` (grooms do Core Data, já com cards)
  para o rosto de cada base em `.../MetaHumans/{Hair,Beards}/Bindings/<base>/`.
- `mh_catalogo.py catalogo`: `Presets/DA_MetaHumanCatalogo` (2 bases, 15 cabelos com "Careca", 7 sobrancelhas,
  8 barbas e 6 bigodes com "Sem", 8 tons de pele, 8 cores de olhos, 6 cores de cabelo, 8 de roupa, 7 traços, 5 poses).
- **Falta:** gravar os morphs `EZ_<traço>` nos rostos montados (`EZMetaHumanLibrary.bake_morph_from_variant`) e testar
  a tela pelo botão "PERSONAGEM METAHUMAN" do menu. O Kael (herói) está em `KAEL_METAHUMAN.md`.

## 6. Pendente (não feito)
- **Criador em runtime com MetaHuman** (item 5 do pedido): o Creator é ferramenta de editor; no jogo, a personalização
  terá de usar o que a montagem entrega (parâmetros dos materiais de pele/olhos/cabelo, troca de grooms e roupas
  montados, morph targets/curvas do rosto). Ainda não feito; precisa de um conjunto pré-montado de peças.
- Animation Blueprint do corpo (locomoção e combate com transições), expressões faciais, equipamento/armaduras no
  MetaHuman, montagem `LOW` para Android e o perfil gráfico mobile, limite de ossos/GPU skinning no aparelho.
- Usar um MetaHuman como herói jogável (hoje o `AEZHeroCharacter` usa a malha da ficha + Single Node).
