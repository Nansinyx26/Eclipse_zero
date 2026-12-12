# Kael Veyron · MetaHuman

Situação em 2026-11-21: **Kael com rosto e cabelo do MetaHuman no corpo original** é o padrão do jogo.

> **Correção do usuário (2026-11-21):** o MetaHuman é **só para o rosto e o cabelo**. O corpo, o casaco, as proporções
> e as animações continuam os do Kael original (`kael_rig`, do `kael_meshy.glb`). A primeira versão (corpo inteiro do
> MetaHuman vestindo a armadura `kael_n1`) ficou torta e foi descartada; os assets dela (`MetaHuman/Armaduras/`,
> `vestir_metahuman.py`) ficam só como experimento, sem uso no jogo.

## 0. Como está agora (modo "só cabeça")
- `DA_Hero_Kael_MH` = `DA_Hero_Kael` (corpo `kael_rig`, animações `Retarget/Kael`, atributos) + `MetaHumanBlueprint`
  + `bMetaHumanHeadOnly` (`Tools/MetaHuman/mh_heroi_kael.py`).
- `AEZHeroCharacter::SetupMetaHumanHead`: esconde a cabeça original (`HideBoneByName("head")`), mostra só o rosto do
  MetaHuman (com cabelo, sobrancelhas e cílios presos a ele) e o prende ao osso `head` do corpo original. Alinhamento
  pela pose de referência dos dois esqueletos; escala automática (altura da junta da cabeça do corpo / a do MetaHuman);
  ajuste fino em `MetaHumanHeadOffset`/`MetaHumanHeadScale`.
- Espada: encaixes recalculados para o `kael_rig` (só tem a mão: dedos pelo antebraço; costas no `spine_03`).
- Testado no PIE: corpo original intacto, rosto/cabelo do MetaHuman, espada na mão após golpe e nas costas fora do
  combate, corrida 691 cm/s (`2026-11-21_kael_cabeca_mh_*.png`).
- Colo coberto: morph `EZ_esconder_colo` gravado no rosto (`Tools/MetaHuman/mh_colo.py`,
  `EZMetaHumanLibrary::BakeCollapseBelowBone`): os vértices abaixo de `neck_01` são recolhidos para o eixo do pescoço,
  dentro da gola; nada é apagado (o rig facial fica intacto). O herói liga o morph. **Remontar o MetaHuman apaga o
  morph: rodar `mh_colo.py` de novo.** Evidência: `2026-11-21_kael_cabeca_mh_colo_coberto.png`.
- Falta: cicatriz na bochecha esquerda.

### Sessão 11 (2026-11-22): auditoria e correções pedidas pelo usuário
| Pedido | Feito | Ferramenta |
|---|---|---|
| Auditoria dos recursos | `Tools/Testes/auditar_kael.py` (BP, ficha, malha, esqueleto, rosto, grooms, materiais, arma, câmera, render) | — |
| Cabeça "pulando"/ataques quebrando | a cabeça estava presa ao osso `head`, que é escondido: osso escondido não passa a animação → no golpe pesado a cabeça ficava no ar. Agora presa a `neck_01` (`MetaHumanAttachBone`) | C++ |
| Deslizando sem animação de andar (Kael e NPCs) | o blend space é 2D (X direção, Y velocidade); o código passava a velocidade no X → pose parada. Corrigido (direção + velocidade, passo acelera acima de 600) | C++ |
| Rosto novo, mais jovem | base trocada para o preset **Kelvin** (backup do anterior: `MHC_Kael_Veyron_Mateo`), pele clara, textura de rosto 3 (mais jovem) | `mh_trocar_base.py`, MCP, `mh_jovem_olhos.py` |
| Olhos azuis | íris azul claro + saturação 1,6 + tom azul | `mh_jovem_olhos.py` |
| Cabelo maior, cheio, moderno | `Hair_S_SideSweptFringe` (franja lateral) com fios 0,016 cm e raiz 1,6; preto | `mh_guarda_roupa.py`, `mh_densidade_cabelo.py`, `mh_cor_cabelo.py` |

**Depois de remontar o MetaHuman, rodar de novo:** `mh_cor_cabelo.py`, `mh_colo.py`, `mh_densidade_cabelo.py`
(a montagem recria os grooms, os materiais e o rosto).

### Sessão 12 (2026-11-22): rosto definitivo pela imagem de referência — **aprovado pelo usuário** (base Victor)
Referência do usuário (ficha com frente, 3/4, perfil, costas e 5 expressões): `Docs/Referencias/Kael/kael_ficha_rosto.webp`
(recortes `kael_frente.png`, `kael_34.png`, `kael_perfil.png`). Kael adulto (28–32), mediterrâneo, mandíbula forte,
sobrancelhas grossas e baixas, barba curta cheia com bigode, cabelo castanho-escuro médio, volumoso e bagunçado caindo
na testa, olhos castanho-esverdeados, cicatriz na bochecha. **Substitui** o pedido anterior "olho azul / mais jovem".

| Etapa | Feito | Ferramenta |
|---|---|---|
| Base | 13 presets masculinos fotografados com a mesma câmera e medidos contra a foto (erro dos contornos, px): **Victor 6,2**, Jorge 6,6, Orlando 8,8, Mateo 9,0, Trey 9,6 … Bo 13,8. Victor escolhido (mandíbula larga e quadrada, queixo forte; Jorge tem rosto redondo). Backup do Mateo esculpido: `MHC_Kael_Veyron_MateoRef` | `mh_referencia.py foto/comparar`, `mh_trocar_base.py`, `mh_copiar_pele_olhos.py` |
| Pelos | `Beard_S_Full`, `Mustache_S_Full`, `Eyebrows_M_FlatThick`, `Eyelashes_S_Thin`; cabelo: `Hair_M_Layered` **rejeitado** (cortina lisa partida ao meio); `Hair_M_BobMessy` também rejeitado ("chanel" liso); **`Hair_S_SideSweptFringe`** (franja bagunçada na testa; escolhido pelas miniaturas oficiais do Core Data comparadas com a foto), fios 0,016 cm, raiz 1,6; barba engrossada (0,012 cm, raiz 1,4). Fotos `Docs/Evidencias/Kael_Rosto/kael_corte_*` | `mh_guarda_roupa.py`, `mh_densidade_cabelo.py` |
| Cores | pele vermelhidão 0,42 / escuridão 0,36 (oliva); íris temperatura 0,55 / brilho 0,28 (castanho-esverdeada); pelos melanina 0,92, vermelhidão 0,18 | MCP `metahuman_toolset`, `mh_cor_cabelo.py` |
| Traços pela imagem | contornos do rosto detectados **na própria imagem** (`track_face_landmarks_from_image`: pálpebras, lábios, filtro, sulcos nasolabiais), alinhados por semelhança a um render da cabeça atual com câmera conhecida; cada landmark de escultura projetado na câmera recebe o deslocamento referência−render convertido em cm e é esculpido em várias rodadas até chegar ao alvo (29 landmarks; resíduo 0,173 → 0,041 cm) | `mh_referencia.py pontos/exportar/foto/comparar/ajustar` |
| Forma (fora dos contornos) | mandíbula 0,35 cm para fora, queixo 0,45 à frente, arco da sobrancelha 0,35 à frente e mais baixo, ponte do nariz, maçãs altas (`escultura_referencia.json`); feito junto com os contornos: 53 landmarks, resíduo 0,24 → 0,041 cm | `mh_referencia.py ajustar` |
| Estúdio | `L_Estudio_Retrato`: fundo preto, exposição manual, luz principal quente, preenchimento frio, recorte; no PIE a câmera e as luzes vão para a cabeça do herói do jogo | `mh_estudio.py` |
| Expressões | animações do Core Data (`Expression_Loops/*B`, masculinas): raiva, tristeza, alegria, surpresa, medo (= preocupação) | `mh_estudio.py jogo_expressoes` |

Backups: `MHC_Kael_Veyron_AntesRef` (Mateo + pelos/cores, antes dos traços), `_ConformTeste`, `_Esculpido1`, `_Alargado`
(tentativas descartadas, ver abaixo).

O que **não** funcionou (não repetir):
- `conform_to_target_meshes` (HEAD_ONLY, malha = cabeça atual, termo 2D = contornos da referência): o termo 2D entra no
  solver do corpo e o rosto é refeito a partir dele; com peso 2D 0,2 (padrão) ou 5 o erro ficou igual (9,66 px).
  Funciona de verdade só com uma malha 3D da cabeça da referência (Mesh to MetaHuman); não há chave do Meshy no ambiente.
- `export_geometry` exporta a malha do **último rig montado**, não o estado esculpido: para medir escultura sem montar,
  comparar os landmarks (`get_face_landmarks`), não um render da cabeça exportada.
- Alargar o contorno por faixa de altura (10–15 %) deu bochechas caídas: a largura medida na referência inclui a barba.
- Trocar o groom do cabelo com o PIE rodando (`set_groom_asset`) apaga o cabelo; trocar pelo guarda-roupa e remontar.
- `SceneCapture` no mundo do editor não renderiza grooms; no PIE renderiza, mas só no quadro seguinte a um giro
  (girar e fotografar em chamadas separadas).
- A cor do couro cabeludo vem "assada" em `Face/Baked/T_Head_*_BC_VT` com a melanina de instância do cabelo (0,80,
  castanho-médio); os parâmetros de instância (`get_instance_parameters`) só aparecem na coleção de pré-visualização da
  sessão e **não persistem** quando gravados por Python. Sob luz quente parece amarelado onde o cabelo abre.

### Kael v2 · corpo inteiro (2026-12-04, pedido "rosto, cabelo e corpo idênticos + armadura no corpo novo")
Referências únicas (usuário: "analise só esses"): ficha em wireframe, imagem da mão do MetaHuman com esqueleto e uma
imagem do Creator (camisa de compressão, cinto, cargo, coturno). Pedidos no caminho: "manter cabelo preto",
"colocar armadura nova". Fase 0 e decisões: `Saved/ArmorPipeline/00_discovery.md`.
| Etapa | Feito | Ferramenta |
|---|---|---|
| Cópia (original intacto) | `MHC_Kael_Veyron_Corpo` (rosto Victor aprovado, olhos azuis) | `duplicate_asset` |
| Cabelo | `WI_Hair_M_FauxMohawk` (topo espetado, laterais curtas), **preto** (melanina 1,0, `hairDye` branco) | `mh_guarda_roupa.py`, **`mh_tingir_pelos.py`** |
| Barba | `Beard_S_Full` + `Mustache_S_Full` engrossadas (0,013 cm, raiz 1,5) | `mh_densidade_cabelo.py` |
| Corpo | 187 cm, musculatura 1,0, gordura 0,08; ombro a ombro 47, peito 118, cintura 79, bíceps 42, pescoço 44, antebraço 33,5 | **`mh_medidas_corpo.py`** + **auto-rig de novo** (`mh_preparar.py rig texturas`) |
| Roupa padrão | removida (`Outfits=-`): o pipeline OPTIMIZED apagava o tronco sob ela | `mh_guarda_roupa.py` |
| Mão | 108 ossos por mão; punho fechado limpo | `Tools/ArmorPipeline/teste_mao.py`, `Docs/Evidencias/Kael_Rosto/kael_v2_mao_punho.png` |
| Armadura | Fantasy Armor (peitoral + ombreiras + tassetes) 1.499.484 · fantasy_pants 1.499.872 · Botas Alta-Fenda (par) 2.999.784 · Armored Gauntlet (par) 2.999.128 · Manto do Abismo Rachado 30.963 — **100 % dos triângulos**, pesos do corpo, Nanite, material com veias #2A3FFF (`EmissiveIntensity` 0,6, `VeiasLimiar` 0,2) | `Tools/ArmorPipeline/` (abaixo) |
| Camadas (2026-12-05) | **Subarmadura Tecno** (camisa, 1.499.684, vestida com os braços abaixados até a linha das mangas e desfeita para a pose A) por baixo; **Tassete Asa-de-Corvo** (par, 2.999.744, giro 15°) no braço por cima da camisa e por baixo do peitoral; peitoral/calça/manoplas refeitos colidindo com corpo + camisa (+ Tassete no peitoral) — opção `camadas_abaixo` | `vestir_exportar.py`, `encaixe_kael.json` |
| Elmo (2026-12-05) | **Elmo Corvo-Rachado** (1.499.490) preso só ao osso `head` (`osso_unico`), giro −90°, z 1,55–2,00 m; cabelo escondido com o elmo | foto `Docs/Evidencias/Kael_Rosto/kael_v2_elmo_final.png` |
| Teste no PIE | as 5 peças: parado, costas, andando (`MF_Unarmed_Walk_Fwd_MH`) e golpe (`MM_Attack_01_MH`) — acompanham o corpo | `Docs/Evidencias/Kael_Rosto/kael_v2_armadura_folha.png` |

Pipeline da armadura (`Tools/ArmorPipeline/`): `encaixe_kael.json` (escala/posição por peça) → `vestir_previa.py`
(fotos) → `vestir_exportar.py` (solda só duplicados exatos, colisão suave por campo 3D, pesos do corpo, FBX com raiz
`Armature`) → `conferir_vestido.py` (pose A + pose de teste no Blender) → `ue_importar_peca.py` (SkeletalMesh no
`metahuman_base_skel`, texturas, `M_EZ_ArmaduraMeshy`, Nanite) → `ue_armadura_estudio.py` (componentes no ator do
estúdio + leader pose no PIE). Assets: `/Game/EclipseZero/Characters/Heroes/Kael/Armaduras/<peça>/`.
**Kael v2 no jogo (2026-12-05):** ficha `Data/Heroes/DA_Hero_Kael_V2` (cópia da `_MH` com corpo inteiro, `ArmorPieces` = 7 peças,
`HelmetMesh` = elmo, `HelmetAnim` = `Characters/Heroes/Kael/Animacoes/A_KaelV2_Elmo` (1,13 s, gerada por
`Tools/ArmorPipeline/anim_capacete.py`, IK de dois ossos), animações de corpo `*_MH`). `BP_Hero_Kael` usa a v2 e o
`AEZGameMode` prefere `DA_Hero_<Nome>_V2`; antigas: `?Hero=Kael_MH` (só cabeça) e `?Hero=Kael_Classico`.
C++: `UEZHeroDefinition::ArmorPieces/HelmetMesh/HelmetAnim/HelmetSwapFraction/HelmetHidesGrooms`; `AEZHeroCharacter::SetupArmorPieces`
(um componente por peça, leader pose no corpo; corpo escondido debaixo), `ToggleHelmet` (**tecla H**: toca a animação e troca o
elmo a 45%, escondendo Hair/Fuzz), `IsAnimCompatible` (animação de outro esqueleto é ignorada — antes desmontava o corpo).
Testes: `Tools/ArmorPipeline/teste_kael_v2_jogo.py aplicar|elmo|estado`; fotos `Docs/Evidencias/Kael_Rosto/kael_v2_no_jogo_*.png`.
**Pendente no jogo:** animações próprias do Kael (poderes A_Kael_poder_*, sacar/guardar espada) ainda são do `kael_rig` — no v2
ficam desligadas até serem redirecionadas para `metahuman_base_skel`; encaixe da espada na mão/costas do corpo MetaHuman a calibrar.

**Luvas e elmo (2026-12-06, testado no PIE do `L_Eclipse_Mundo`):**
- **Elmo só surge** (pedido "só ele surgindo já tá bom"): `HelmetAnim` vazio na ficha → `ToggleHelmet` chama `BeginHelmetForm`
  direto (materializa do pescoço para cima em `HelmetFormSeconds` = 0,8 s; animação do corpo continua a de parado).
  `HelmetEvaporateFx` = `VFX/Kael/NS_Kael_Elmo_Evaporar` (estava vazio). Script `Tools/ArmorPipeline/ue_elmo_sem_anim.py
  usar|voltar` (backup `Saved/Backups/elmo_sem_anim_2026-12-06/`). Fotos `Docs/Evidencias/Kael_Elmo/elmo_jogo_folha.png`.
- **Luvas = mão do MetaHuman + luva** (escolha do usuário): a mão da manopla Meshy não coincide com a mão do corpo (dedos ~4 cm
  maiores e girados; indicador/polegar presos a `hand_*`). `Tools/ArmorPipeline/luva_mh.py previa|exportar` (Blender):
  `Armored_Gauntlet_fix` = mesma malha (2.999.128 triângulos) com cor de vértice R=0 depois do pulso (31,8 % ocultos; MI com pai
  `M_EZ_ArmaduraMeshy_MantoMascara`); peça nova `Luvas_MetaHuman` = mão do corpo (20.224 triângulos, pesos do MetaHuman, +1,5 mm,
  6 cm sob o bracelete) com couro escuro + veias azuis assadas (2048, normal DirectX). `ue_luvas_mh.py usar|voltar` troca na
  ficha (8 peças; backup `Saved/Backups/luvas_mh_2026-12-06/`). Fotos `Docs/Evidencias/Kael_Luvas/` (`luva_mh_aberta_punho.png`
  no Blender; `luvas_jogo_C_zoom.png` = mão fechada no cabo da espada no jogo).

**Depois de cada montagem do MetaHuman:** rodar de novo `mh_tingir_pelos.py <Grooms> FFFFFF 1.0` e `mh_densidade_cabelo.py`.
Escala de comprimento do cabelo (`set_hair_length_scale`) quase não muda o groom: não usar.
Membros: `"seg": [osso_cima, osso_baixo:ponta]` (eixo da peça por PCA, giro escolhido por `busca_membro.py`) e
`"pose": {"maos": ["l", "r"]}` (encaixe com mão/dedos retos, desfeito por `desfazer_skin`). Manto: `"juntar_ossos"` passa os
pesos de pernas/braços para pelve/clavículas. Texturas nomeadas pelo papel no material (cor, metal/rugosidade, normal).
**Falta:** tecido simulado (Chaos Cloth) no manto (a perna atravessa a aba da frente ao andar); subarmadura e elmo
(opcionais); uns pontinhos de pele junto aos dedos dos pés; o herói do jogo ainda é `DA_Hero_Kael_MH` (só cabeça) — trocar exige slots de
armadura no C++ (hoje só um `ArmorMesh`) e redirecionar as animações próprias do Kael para `metahuman_base_skel`.

### Ficha definitiva (2026-11-22, especificação "CRIAÇÃO DEFINITIVA DO KAEL VEYRON")
Referência: ficha do usuário (olhos azuis, pele clara, cabelo preto cacheado com degradê baixo, barba curta escura,
armadura preta/prateada com cristal azul, espada longa azul). Aplicado: groom **MetaHuman Broccoli Fade 2** (Fab,
`/Game/Fab/MetaHuman_Broccoli_Fade_2`, item `WI_Hair_TEKATI_Broccoli_Fade_no2`; `mh_guarda_roupa.py` aceita caminho
completo), pelos pretos (melanina 1,0, vermelhidão 0,05), pele clara (`mh_pele_olhos.py`: u 0,36 → 0,20), olhos azuis
(íris azul, saturação 1,25, sem brilho exagerado). Fotos no jogo: `Docs/Evidencias/Kael_Rosto/kael_def_tres.png`.
Armadura: o corpo continua o GLB original do Kael (casaco-armadura preto e prateado, gola alta) e a espada original com
cristal azul; os conjuntos `kael_n1..n7` (armaduras do original) ainda não foram vestidos no corpo do jogo.

As seções abaixo descrevem a criação do MetaHuman (continua valendo) e a tentativa do corpo inteiro (descartada).

## 1. Auditoria do original (só leitura)

| Recurso | Arquivo no projeto web | Uso aqui |
|---|---|---|
| Ficha de personagem | `assets/images/kael_ficha.jpg` (frente, costas, detalhes, expressões, espada, paleta) | Referência de rosto, cabelo, corpo e espada |
| Rosto | `assets/selecionar_personagem/rosto_kael.jpeg`, `assets/images/kael_frente.jpg` | Referência do rosto |
| Modelo 3D | `assets/modelos/kael_meshy.glb` (1,90 m, casaco, sem esqueleto) | Já usado no Kael antigo (`kael_rig`); não serve para Mesh to MetaHuman (cabeça com cabelo fundido, malha de baixa qualidade) |
| Armaduras | `assets/modelos/armaduras/kael/kael_n1..n7.glb` (+ PNG); `kael_n1` = casaco longo da ficha | `kael_n1` vestida no MetaHuman (seção 4) |
| Espada Tempestade Nula | `assets/armas/eclipse/kael_espada_oficial.glb` | Malha original, na mão e nas costas |
| História | README: Unidade ZERO, casaco negro, marca azul no pulso esquerdo, espada Tempestade Nula | — |

Traços lidos das referências: homem jovem, magro e atlético; cabelo preto curto e bagunçado caindo na testa; olhos
azuis; pele clara; sobrancelhas grossas e retas; mandíbula marcada; **sem barba**; cicatriz na bochecha esquerda.

## 2. Criação (MetaHuman Creator na Unreal 5.8.4)

| Etapa | Como | Resultado |
|---|---|---|
| Asset | MCP: `MetaHumanToolset.create` | `Content/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron` |
| Base do rosto | 8 presets masculinos do Core Data comparados lado a lado (`Tools/MetaHuman/mh_candidatos.py`, só geometria, sem nuvem). **Mateo** é o mais próximo (rosto jovem, estreito, maçãs marcadas, nariz reto). O rosto padrão do `create` era redondo demais | Asset recriado como cópia do preset Mateo |
| Corpo, pele, olhos | MCP: `set_body_shape` (182 cm, masculino 0,1, gordura 0,2, músculo 0,62), `set_skin_tone` (claridade 0,14, vermelhidão 0,4), `set_eye_color` (frio 0,08, claro 0,82) | — |
| Rosto | `Tools/MetaHuman/mh_esculpir.py ... kael` (landmarks + `commit_face_state`): mandíbula +12%, queixo à frente, maçãs altas, nariz e boca mais estreitos, sobrancelhas baixas | Movimento máx. 0,6 cm (o solver do Creator limita) |
| Cabelo e pelos | `mh_guarda_roupa.py` com `set_single_slot_selection`: Hair_S_Messy, Eyebrows_M_Thick, Eyelashes_S_Thin, Peachfuzz; **Beard e Mustache removidos** (o Mateo vem com barba por fazer) | Strands + cards + helmet (LODs) |
| Cor do cabelo | `mh_cor_cabelo.py`: melanina 1,0 e vermelhidão 0,05 nos 20 materiais dos grooms montados | Preto |
| Montagem | `mh_preparar.py` (auto-rig `JOINTS_AND_BLEND_SHAPES` + texturas, serviço da Epic) e `mh_montar.py <caminho> HIGH <pasta>` (pipeline OPTIMIZED) | `MHC_Kael_Veyron/BP_MHC_Kael_Veyron`, corpo e rosto com DNA, grooms com bindings |

Pendente da aparência: **cicatriz na bochecha esquerda** (o Creator não tem cicatriz no guarda-roupa; precisa de
decal/máscara no material do rosto). A escultura é sutil: o solver limita os landmarks.

## 3. No jogo (C++)

- `UEZHeroDefinition`: `MetaHumanBlueprint`, `MetaHumanTransform` (giro −90, −95 cm), `ArmorMesh`,
  `bHideBodyUnderArmor`, `WeaponMesh`, `WeaponHandBone/Transform`, `WeaponBackBone/Transform`, `WeaponDrawnSeconds`.
- `AEZHeroCharacter`: componente `MetaHumanVisual` (ator filho com o BP do Creator); `GetAnimMesh()` devolve o corpo
  do MetaHuman, que recebe as animações em Single Node (`_MH`, redirecionadas em `mh_animacoes.py`); o rosto segue o
  corpo pelo ABP do Creator. Colisão do MetaHuman desligada (a cápsula do herói cuida). `ArmorVisual` segue o corpo
  (leader pose). `WeaponVisual`: espada na mão por 6 s depois de golpe/dano ou carregando, senão nas costas.
- Com armadura: corpo e roupa padrão do Creator escondidos (continuam animando). O pescoço é da malha do rosto.
- Ficha `Data/Heroes/DA_Hero_Kael_MH` (`Tools/MetaHuman/mh_heroi_kael.py`): cópia da `DA_Hero_Kael` (atributos,
  habilidades, armas e armaduras do original) com o visual MetaHuman. `BP_Hero_Kael` usa a nova ficha.
- `AEZGameMode`: `?Hero=kael` prefere `DA_Hero_Kael_MH`; **`?Hero=kael_classico` volta ao Kael antigo** (backup).
- Encaixe da espada calculado dos ossos (`teste_kael_mh.py calibrar`): punho dentro dos dedos, lâmina do lado do
  polegar; nas costas, cabo acima do ombro direito e lâmina na diagonal. Escala 0,63 (GLB normalizado em 1,90 m → ~1,20 m).

## 4. Armadura original no esqueleto do MetaHuman

Fluxo (o GLB original nunca é alterado; tudo novo vai para `Data/`):
1. `mh_exportar_corpo.py`: corpo do MetaHuman em FBX → `Data/MetaHuman/Kael/SKM_Kael_Body.fbx`.
2. `Tools/Blender/rig_heroi.py kael_n1.glb ... --mao 0.30 0.85` → `Data/Rigged/Armaduras/kael_n1_rig.glb`.
3. `Tools/Blender/vestir_metahuman.py`: escala pela altura do MetaHuman (junta da cabeça + 18 cm), posa cada osso da
   armadura sobre as juntas do MetaHuman (com correção do desvio lateral das pernas), aplica, corta a cabeça
   (peso de `head` ≥ 0,5), troca os pesos pelos do corpo (Data Transfer) e exporta FBX com raiz `Armature`.
4. `mh_importar_armadura.py`: importa com `metahuman_base_skel` e grava na ficha.
5. `mh_material_armadura.py`: material PBR do GLB original (Interchange) aplicado na malha.
6. `Tools/Blender/conferir_fbx.py`: confere UV, texturas e pesos do FBX antes de importar.

Resultado: `Characters/Heroes/Kael/MetaHuman/Armaduras/SKM_Kael_Armadura_n1` (123 mil vértices, 102 ossos com peso).

## 5. Testes no PIE (Tools/Testes/teste_kael_mh.py)

| Teste | Resultado |
|---|---|
| Criar e montar | ok (BP, corpo, rosto, grooms, LODs) |
| Rosto, cabelo, sobrancelhas | ok em strands no PIE; cabelo preto; sem barba (`kael_mh_rosto.png`) |
| Armadura | ok: segue o corpo, sem pele/camiseta aparecendo (`kael_mh_armadura_frente.png`) |
| Espada | ok: costas fora de combate, mão ao atacar, volta às costas sozinha |
| Animações | locomoção (`BS_Idle_Walk_Run_MH`), golpes 1–3 e pesado, esquiva (`MM_Dash_MH`), queda, dano, morte e renascer |
| Movimento | corrida 691 cm/s, lateral, esquiva 1100, dash 2400, pulo (+130 cm) |
| Câmeras | isométrica e 3ª pessoa no mundo aberto (`kael_mh_mundo_iso/tps.png`) |
| HUD | presente e visível |
| Salvar/carregar | QuickSave/QuickLoad devolvem a posição com o MetaHuman |
| Ficha pelo jogo | padrão = MetaHuman; `?Hero=kael_classico` = antigo; `L_Eclipse_Mundo` com o MetaHuman |
| Habilidades ativas | **não testável**: as habilidades ativas (granada, técnicas) ainda não existem no port para nenhum herói |

## 6. Pendências do Kael

- Cicatriz no rosto (decal/máscara no material).
- Gola alta da `kael_n1` (restos do capuz do Meshy) encosta nas bochechas em close; aparar em `vestir_metahuman.py`.
- As outras 6 armaduras (`kael_n2..n7`): o mesmo fluxo da seção 4, uma por vez.
- Animações de espada e Animation Blueprint próprio (hoje: animações-base do manequim redirecionadas, Single Node).
- Expressões faciais no jogo (diálogos/lipsync ElevenLabs): as animações de expressão do Core Data já tocam no rosto
  (`mh_estudio.py jogo_expressoes`); falta o Animation Blueprint do rosto que troque por estado/fala.
- Couro cabeludo: melanina de instância do cabelo (0,80) mais clara que os fios (0,92); gravar antes de montar (pela
  interface do MetaHuman Creator, já que o Python não persiste).
- Para a forma exata da referência (perfil, nariz, maçãs): malha 3D da cabeça a partir da ficha (Meshy, imagem→3D,
  precisa da chave no ambiente) + `conform_to_target_meshes`.
- Android: montagem `LOW`, grooms só em cards, LODs da armadura (123 mil vértices é muito para mobile).
