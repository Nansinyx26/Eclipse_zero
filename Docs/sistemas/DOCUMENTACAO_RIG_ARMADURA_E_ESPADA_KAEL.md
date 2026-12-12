# Rig, armadura, elmo, mãos e espada do Kael v2

Prompts: [Docs/prompts/KAEL_RIG_ARMADURA_ESPADA.md](../prompts/KAEL_RIG_ARMADURA_ESPADA.md) (prompt mestre) e
[Docs/prompts/KAEL_ESPADA_COLDRE.md](../prompts/KAEL_ESPADA_COLDRE.md) (espada gótica azul + coldre, arquivos do Desktop).
Evidências: `Docs/Evidencias/Kael_Rig_Auditoria/` (jogo) e `Docs/Evidencias/Kael_Espada/` (pré-processamento).

Estado em 2026-12-05: auditoria feita (§1–2), plano aprovado (§3). **Etapa 1 (pesos rígidos) feita e validada** (§5).
**Etapa 2 (sockets) feita e validada no jogo, já com a espada nova importada** (§6). Próximo: etapa 3 (poses de mão).

## Decisões do usuário (2026-12-05)
- Plano da §3 **aprovado** na ordem: pesos rígidos → sockets → mãos → idle → sacar/guardar → espada nova + coldre → testes A–F.
- Espada nova **no coldre, vertical**, no centro das costas (lâmina na fenda, cabo atrás da cabeça), como a imagem do conceito.
- Comprimento **~100 cm** (proporção do conceito; ponta atrás da coxa, ~72 cm do chão) — parâmetro único no config.
- **Coldre por cima do manto, manto preso sob as alças** (só a fixação do tecido do manto muda; solto abaixo das alças).

## 1. Auditoria (2026-12-05)

### 1.1 Kael antigo × atual (fichas em `Content/EclipseZero/Data/Heroes/`)
| | `DA_Hero_Kael` (clássico) | `DA_Hero_Kael_MH` ("Kael antigo" com espada) | `DA_Hero_Kael_V2` (atual) |
|---|---|---|---|
| Corpo | `kael_rig` | `kael_rig_dedos` + cabeça MetaHuman | corpo inteiro MetaHuman `SKM_MHC_Kael_Veyron_Corpo_BodyMesh` |
| Esqueleto | `kael_rig` (malha: 23 ossos; asset: 53, dedos vindos do `kael_rig_dedos`) | idem | `metahuman_base_skel` (342 ossos) |
| Espada | nenhuma | `Azure_Nightblade`, escala 0,63 (~1,20 m) | idem (cópia) |
| Mão | `hand_r` + transformação | `hand_r` (−10,5, −25,2, −0,7) rot (−75,4, 68,9, 167,7) | **a mesma transformação** |
| Costas | `spine_05` | `spine_03` (−11,1, −21,0, −3,8) rot (−24,8, 153,3, −171,9): cabo acima do ombro direito, lâmina na diagonal | **a mesma transformação** |
| Sacar | `A_Kael_sacar_espada`, troca aos 0,40 s | idem | **nenhuma** (limpa: era do `kael_rig`) |
| Guardar | `A_Kael_guardar_espada_v5`, troca aos 0,62 s | idem | **nenhuma** |
| Idle exploração / combate | Paragon (`BS_Kael_Paragon`, `Idle_Kael`) | idem | `BS_Idle_Walk_Run_MH` / `MM_Idle_MH` (manequim redirecionado) |

- **Sockets:** o sistema antigo não usa sockets; usa **osso + FTransform na ficha** (`WeaponHandBone/Transform`,
  `WeaponBackBone/Transform`). O corpo do MetaHuman não tem sockets (`num_sockets = 0`).
- **Sistema de arma (C++, `AEZHeroCharacter`):** `WeaponVisual` (StaticMesh, sem colisão); saca sozinho ao atacar
  (`StartDraw` → `DrawAnim`, troca em `DrawAttachTime`), guarda 6 s depois do último golpe/dano (`SheatheAnim`, troca em
  `SheatheAttachTime`), inimigo vivo a < 15 m mantém na mão, guardar é cancelado se voltar a lutar; acerto pela lâmina
  (eixo mais longo da malha) e aura Niagara ao longo da lâmina. Sem tecla de sacar/guardar (R está livre).
- **Animações:** herói em **Single Node** (sem AnimBP, sem state machine, sem slots, sem IK de mão, sem Control Rig).
  O corpo do MetaHuman tem o pós-processo **`ABP_Body_PostProcess`** (corretivos RBF que movem os ossos auxiliares) e
  `PHYS_MHC_Kael_Veyron_Corpo`; o rosto usa `ABP_Face` + `ABP_Face_PostProcess`.
- **Animações do Kael redirecionadas hoje** (`Tools/Animacao/retarget_kael_mh.py`, `RTG_Kael_MetaHuman`): 29 em
  `/Game/EclipseZero/Animations/Kael/Espada_MH/*_MH` (poderes, sacar, guardar v1–v5, golpes). As originais ficam
  intactas. Poses conferidas: `Docs/Evidencias/Kael_Rosto/folha_rtg_kael_mh.png`. O `kael_rig` não tem dedos nas
  animações: as mãos do MetaHuman ficam na pose de referência (relaxadas).

### 1.2 Pesos das peças (`Tools/ArmorPipeline/auditar_pesos.py`, `Saved/ArmorPipeline/auditoria_pesos.json`)
| Peça | Triângulos | Influências por vértice (média/máx.) | Vértices misturados (maior peso < 0,9) | Observação |
|---|---|---|---|---|
| Elmo Corvo-Rachado | 1,50 M | 1,0 / 1 | 0 % | 100 % `head`: **rígido** |
| Fantasy Armor (peitoral) | 1,50 M | 5,9 / 10 | 99,8 % | 26 % dos vértices em `clavicle`, 17 % em `upperarm_fwd/out`, 12 % em `thigh_out/fwd` |
| Tassete Asa-de-Corvo (ombreiras/braço) | 3,00 M | 5,8 / 10 | 100 % | `clavicle`, `upperarm_twistCor_01/02`, `upperarm_out/fwd/in` |
| Armored Gauntlet (manoplas) | 3,00 M | 3,9 / 11 | 94,8 % | 195 ossos; braçadeira em `lowerarm_twist_01/02`, `lowerarm_fwd/out` |
| Botas Alta-Fenda | 3,00 M | 2,8 / 6 | 73 % | cano em `calf_twist_01/02`, `calf_knee/kneeBack`, `thigh_twistCor_02` |
| Subarmadura Tecno (camisa) | 1,50 M | 5,1 / 8 | 99 % | tecido justo: mistura aceitável, mas com corretivos |
| fantasy pants (calça) | 1,50 M | 4,7 / 10 | 96 % | tecido: idem |
| Manto do Abismo Rachado | 31 mil | 2,0 / 5 | 31 % | tecido + Chaos Cloth (pelvis/spine/clavicle) |

### 1.3 No jogo (`L_Eclipse_Mundo`, PIE, `Tools/Testes/foto_heroi.py`)
- **Parado (exploração, `BS_Idle_Walk_Run_MH`):** `hand_l` fica **20–25 cm à frente** do quadril; `hand_r` −3 cm (ao lado
  da coxa). Fotos `idle_*.png`.
- **Espada nas costas:** presa em `spine_03` com a transformação do `kael_rig`: fica a ~13 cm acima do quadril e a
  lâmina atravessa a cintura e sai pela esquerda (`costas_espada*.png`).
- **Espada na mão:** a transformação do `kael_rig` no `hand_r` do MetaHuman deixa o cabo fora da mão e a lâmina ao longo
  da perna; dedos abertos (`mao_espada_*.png`, `combate_corpo.png`).
- **Elmo:** forma preservada e alinhado (`elmo_folha.png`); atrás da cabeça a **gola do peitoral/manto aparece esticada**.
- Sem saque/guarda na v2: a espada pula para a mão.

## 2. Causas identificadas
1. **Peças rígidas com pesos de pele.** Os pesos foram copiados do corpo (Data Transfer), inclusive dos **ossos
   auxiliares/corretivos** do MetaHuman (`*_twist*`, `*twistCor*`, `*_out/_fwd/_bck/_in`, `clavicle_pec/scap`,
   `calf_knee/kneeBack`…). As peças seguem o corpo por leader pose e herdam esses ossos, que o `ABP_Body_PostProcess`
   move para inchar a pele. Resultado: placas de metal dobram como borracha, o peitoral segue os braços e as coxas, as
   ombreiras torcem com o antebraço (twist), o cano da bota segue o joelho.
2. **Transformações da espada do esqueleto antigo no esqueleto novo.** A ficha v2 copiou a transformação de mão e costas
   calculadas nos eixos do `kael_rig`; os eixos e as alturas dos ossos do MetaHuman são outros (o MetaHuman tem 5
   vértebras; o `spine_03` dele fica a 115 cm, na lombar). Daí a espada na cintura e ao longo da perna.
3. **Sem pose de empunhadura.** O `kael_rig` não tem dedos animados; o herói toca as animações em Single Node, sem camada
   de mão. A mão do MetaHuman fica aberta com a espada.
4. **Mão esquerda à frente parada.** Vem da própria animação redirecionada do manequim (não há IK nem pose aditiva
   ativa); a causa exata (alinhamento da cadeia do braço esquerdo no `RTG_Mannequin_MetaHuman` ou a pose de origem) fica
   para a correção, comparando com o manequim original.
5. **Saque e guarda ausentes na v2.** As animações eram do `kael_rig`; agora existem em `_MH`, falta ligar e acertar o
   instante da troca nos ossos novos.
6. **Elmo:** rígido no skin (só `head`); o que deforma em volta é a gola (causa 1).

## 3. Plano de correção (na ordem do prompt; cada etapa validada no jogo)
1. **Peças rígidas:** novo passo no `vestir_exportar.py` (pesos rígidos): só ossos principais (sem auxiliares/
   corretivos), cada região da placa 100 % no osso dela e transição curta só nas juntas. Peitoral → `spine_03–05`/
   `clavicle`; ombreiras → `clavicle`/`upperarm`; braçadeira → `lowerarm`; mão → `hand` + falanges; botas → `calf`
   (cano) e `foot/ball` (pé); elmo continua `head`. Tecidos (camisa, calça) mantêm mistura suave, sem corretivos; o
   manto continua com Chaos Cloth. Geometria e triângulos 100 % preservados; backups antes de reimportar.
2. **Sockets no corpo do Kael** (só na malha `SKM_MHC_Kael_Veyron_Corpo_BodyMesh`, não no esqueleto compartilhado):
   empunhadura na mão direita e armazenamento nas costas, calculados dos ossos reais (palma, polegar, coluna).
3. **Mãos:** duas poses próprias (relaxada e empunhadura) e uma camada de dedos no herói (C++), ligada à espada na mão,
   com transição no instante da pega; empunhadura com a palma no cabo, polegar por cima e dedos fechados sem atravessar.
4. **Idle:** corrigir a mão esquerda (redirecionamento) e manter as duas mãos relaxadas na exploração.
5. **Sacar/guardar:** `A_Kael_sacar_espada_MH` e `A_Kael_guardar_espada_v5_MH` na ficha v2, troca de socket no instante
   em que a mão chega ao cabo (medido na animação), tecla R (`IA_ToggleSword`) além do saque automático.
6. **Espada nova + coldre** (prompt `KAEL_ESPADA_COLDRE.md`): substitui a Azure Nightblade; coldre com Nanite e pele no
   esqueleto, espada na fenda.
7. **Testes A–F** no jogo e documentação.

## 4. Pré-processamento já feito (sem mexer no jogo)
- `Tools/SwordHolster/preprocessar.py`: GLBs copiados para `SourceArt/SwordHolster/Raw/`; espada **741.504** triângulos
  (2,22 M → 370.752 vértices soldados), coldre **1.499.740** triângulos (4,49 M → 749.788 vértices); nenhuma face
  removida; texturas 4096² em PNG (`Data/SwordHolster/<peça>/T_*_cor.png` e `T_*_orm.png`); `.blend` limpos;
  prévias `Docs/Evidencias/Kael_Espada/pre_*_folha.png`.
- Medidas do corpo v2 (cm): quadril 94, `spine_03` 115, `spine_05` 138, ombros (juntas) 148, pescoço 158, cabeça 169,
  altura 187; dobra do glúteo ~82.

## 5. Etapa 1 — pesos rígidos (feita e validada em 2026-12-05)
- Script: `Tools/ArmorPipeline/repesar_rigido.py` + configuração `Tools/ArmorPipeline/pesos_rigidos_kael.json` (Blender 5.2).
  Cada osso auxiliar/corretivo passa para o osso principal (ancestral mais próximo); redirecionamento por peça (peitoral não
  segue o braço; ombreira não segue o antebraço nem a coluna; braçadeira não segue o braço; bota não segue a coxa); osso
  dominante por vértice + faixa de transição curta só nas juntas (grade de faixa/2, média ±2 células); até 4 ossos.
- Resultado (influências por vértice, antes → depois; % de vértices 100 % num osso):
  | Peça | Antes | Depois (média/máx.) | Rígidos | Faixa |
  |---|---|---|---|---|
  | Fantasy_Armor (peitoral) | 8,06 | 1,51 / 4 | 59,3 % | 3,0 cm |
  | Tassete (ombreiras) | 8,22 | 1,30 / 2 | 70,0 % | 2,5 cm |
  | Armored_Gauntlet (manoplas) | 5,45 | 1,40 / 5 | 75,9 % | 1,2 cm |
  | Botas_Alta_Fenda | 3,77 | 1,13 / 2 | 87,5 % | 2,0 cm |
  Geometria intocada (0 vértices movidos), 100 % dos triângulos, Nanite ligado, mesmo esqueleto e materiais.
  Backups: `Saved/ArmorPipeline/backup_pesos/<peça>/` (FBX, relatorio.json e o `.uasset` antes da reimportação).
- Reimportação: `ue_importar_peca.py <peça>` nas quatro peças. Elmo (já 100 % `head`), camisa, calça e manto não mudaram.
- **Validação no estúdio (PIE, 8 poses de golpes/poderes):** `Docs/Evidencias/Kael_Rig_Auditoria/pesos_antes_depois.png`
  (corpo inteiro, antes × depois) e `pesos_rigidos_closes.png` (closes de tronco e pernas: sacar 0,6, guardar 0,4,
  explosão 0,5, pesado 0,5). Placas do peito sem dobra com o braço erguido, ombreiras acompanham o braço como bloco, canos
  das botas sem seguir a coxa. A diferença no ombro entre as fileiras é o manto (no "antes" estava sem líder).
- **Problema achado e corrigido no caminho:** peças cortadas ao meio nos closes (limites de culling presos na pose de
  referência) → `bUseBoundsFromLeaderPoseComponent` + `BoundsScale 1,15` (ver BUGS_E_SOLUCOES). Conferido no jogo
  (`L_Eclipse_Mundo`, combate, closes): `jogo_limites_folha.png`.
- Observado para a etapa de testes: com o elmo **desligado** (padrão no jogo), aparecem placas planas acastanhadas ao lado
  do pescoço (gola alta do peitoral, `jogo_limites_frente_cabeca.png`); com o elmo ligado ficam cobertas.

## 6. Etapa 2 — espada nova e sockets (feita e validada em 2026-12-05)
**Espada (`Tools/SwordHolster/`, destino `/Game/EclipseZero/Weapons/Kael/SwordHolster/`):**
- `medir_espada.py` (perfil por fatia) → `exportar_espada.py` (Blender, `-- 100` = comprimento em cm): pivô no **centro da
  pegada**, **+X = lâmina**, ±Z = gumes, ±Y = faces planas; grava `Data/SwordHolster/espada/SM_Kael_Sword.fbx` e
  `sockets.json`. Medidas: 741.504 triângulos (100 %), pegada ±6,88 cm (Ø 3,16), guarda 29,7 cm; sockets (cm, eixo X)
  `Grip` 0, `GuardCenter` 12,08, `BladeBase` 16,46, `BladeTip` 87,71, `Pommel` −12,29.
- `converter_texturas.py`: os `T_*_cor.png`/`T_*_orm.png` eram **WebP por dentro** (o Interchange recusava) → PNG real sem
  perdas (pixels idênticos); os originais ficam como `.webp`. `mascara_brilho.py`: máscaras de brilho separadas
  (`T_Sword_GlowMask` 8 % da área, `T_Harness_GlowMask` 1,6 %), prévias `Docs/Evidencias/Kael_Espada/mascara_*.png`.
- `ue_importar_espada.py [refazer]`: `SM_Kael_Sword` com **Nanite** (100 % dos triângulos; malha reserva 3.560), sem
  colisão, sockets do JSON; texturas `T_Sword_BaseColor` (sRGB), `T_Sword_ORM`, `T_Sword_GlowMask` (Masks);
  `M_Frostmourne_Master` (ORM R=AO, G=Roughness, B=Metallic; emissivo = cor × máscara × `GlowColorTint` × `GlowIntensity`
  × pulso (`PulseSpeed`, `PulseAmount`) × lerp(`SheathedGlowScale` 0,35 → 1, `DrawnBlend`)) e `MI_Sword`.

**Sockets no corpo** (`ue_sockets_corpo.py [medir]`; só na malha `SKM_MHC_Kael_Veyron_Corpo_BodyMesh`, nunca no
esqueleto compartilhado; calculados da pose de referência da própria malha via `unreal.SkeletonModifier`):
- `Sword_Grip_R` (`hand_r`): centro das articulações metacarpo-falange deslocado 2,6 cm para a palma e 0,8 cm para o
  punho; cabo 20° oblíquo (pegada de força); lâmina pelo lado do polegar, gume para os nós dos dedos.
- `Sword_Back` (`spine_05`): **provisório até o coldre** (`Sword_Sheath`): vertical no meio das costas, centro do cabo em
  (0, −27, 163) cm do componente, topo inclinado 6°, ponta para baixo.
- Ficha: `ue_ficha_espada.py [voltar]` → `DA_Hero_Kael_V2` com `SM_Kael_Sword`, mão `Sword_Grip_R`, costas `Sword_Back`,
  transformações identidade (backup do `.uasset` e dos valores antigos em `Saved/SwordHolster/`).
- C++: `AttachWeapon` passa `DrawnBlend` 1/0 aos materiais da arma (brilho de guardada a 35 %).

**Validação no jogo** (`L_Eclipse_Mundo`, PIE; `conferir_pegada.py` mede e esconde peças só no PIE):
- Costas (`jogo_costas_folha.png`, `jogo_costas_tras_costas.png`): vertical, pomo atrás da cabeça, lâmina por cima do
  manto. No idle a coluna inclina: a ponta fica 10 cm mais longe das costas e 5 cm à esquerda do cabo; **ponta a 80 cm do
  chão** (conceito ~72). Ajuste fino fica para o coldre.
- Mão (`jogo_mao_folha.png`, `jogo_mao_zoom.png`, combate `MM_Idle_MH`): centro do cabo 2,6 cm dentro da palma, **guarda
  8,1 cm além do indicador**, **pomo 8,5 cm além do mínimo**, lâmina a 61° do antebraço, para a frente e para baixo.
  **Dedos ainda abertos** (etapa 3).
- `DrawnBlend` lido no material dinâmico: 0 guardada, 1 sacada.

**Espada nas costas afastada do manto e das ombreiras (brief P2, 2026-12-06)** — o socket `Sword_Back` NÃO mudou; a
correção está no `WeaponBackTransform` do `DA_Hero_Kael_V2` (relativo ao socket, aplicado em `AttachWeapon`).
- Medição: `Tools/SwordHolster/medir_espada_costas.py -- 4` (Blender, só leitura; 20 mil pontos da espada, raio vindo de
  trás contra cada peça na pose de referência; manto `_fix` só com as faces visíveis da máscara). Resultado em
  `Saved/SwordHolster/folga_espada_costas.json` (`atual`, `busca` por inclinação, `melhor`, `depois`).
- Aplicação: `Tools/SwordHolster/ue_espada_costas_fix.py usar|voltar|estado` (backup do DA e do transform anterior em
  `Saved/Backups/espada_costas_2026-12-06/`).
- Parâmetros: `RECUO_CM` 6,7 (cabo de y −27 para **y −33,7**, mais para trás) e `INCLINA_GRAUS` −4 (antes +6: a ponta
  vinha para a frente e entrava no manto; agora vai 4° para trás, acompanhando o manto que abre embaixo). No DA isso dá
  `WeaponBackTransform` = posição (−0,70; −6,67; 0), rotação yaw −10,0° (eixo lateral do socket), escala 1.
  Ponta na pose de referência: (0; −17,8; 75,8) → (0; −39,8; 75,5).
- Folga mínima (pose de referência), antes → depois: manto `_fix` −16,1 → **4,0 cm** (12.141 de 20 mil pontos a menos de 3 cm
  → 0); `Fantasy_Armor` (ombreiras/costas) 1,3 → **11,0**; elmo 6,6 → 13,0; subarmadura 3,5 → 14,3; tassete 8,7 → 17,5;
  calça 3,7 → 22,6.
- Jogo (`Tools/SwordHolster/teste_espada_costas_jogo.py <prefixo>`: parado, corrida, giro 180°, parada brusca, assentado;
  fotos de trás e de lado; mede cabo/ponta no componente do corpo): `Docs/Evidencias/Kael_Espada/espada_antes_depois_tras.png`
  e `espada_antes_depois_lado.png` (antes = transform identidade aplicado só no PIE). Antes a lâmina sumia sob o manto;
  depois fica inteira por cima dele parado e correndo. **No giro e na parada brusca o manto balança e passa por cima da
  metade de baixo da lâmina** (o tecido não colidia com a espada) → resolvido com a cápsula abaixo.
- **Colisão manto × espada** (pedido do usuário "Sim, colisão"): `Tools/SwordHolster/ue_capsula_manto_espada.py
  usar|voltar|estado [raio_cm]`. No `PHYS_Kael_Manto_Colisao` (cópia só do manto; o PhysicsAsset do corpo não muda): corpo
  novo vazio em `spine_05` (não existia) + cápsula `Espada_Costas` raio 1,0 cm, comprimento 68,5 cm, da base da lâmina
  (16,46 cm) até 85 cm, centro (−17,76; −43,2; 0) e rotação (roll −90, yaw −75,18) no espaço de `spine_05` = centro
  (0; −37,2; 112,4) cm e eixo (0; −0,07; −1) no componente. O tecido soma a espessura de colisão do preset (4 cm): a cápsula
  vale ~5 cm do eixo da lâmina. Feito com o `PhysicsAssetToolset` do editor (plugin PhysicsToolsets) via `call_method`
  (`AddBody`, `SetCapsule`, `GetBodyShapes`, `RemoveShape`, `RemoveBody`). Backup em `Saved/Backups/espada_costas_2026-12-06/`.
- Teste (`teste_espada_costas_jogo.py espada_colisao`): `espada_colisao_tras.png`, `espada_colisao_lado.png` (linha de cima
  sem colisão, de baixo com) e `espada_colisao_zoom.png` (pares parado, parada brusca, giro). Na parada brusca, sem colisão
  o manto cobria a lâmina inteira (só a guarda aparecia); com a cápsula a lâmina fica inteira por cima do manto. Parado,
  sem mudança visível no caimento. O céu das fotos com colisão saiu azul (outro estado do ciclo celeste no PIE), não é da mudança.
- `DA_Hero_Kael_V2` não tem `DrawAnim`/`SheatheAnim` (a troca costas↔mão é instantânea). Quando houver animação de sacar
  e guardar para o v2, a mão deve ir ao cabo novo (0; −33,7; 163 cm na pose de referência); medir com
  `Tools/SwordHolster/ue_medir_pega_costas.py` (distância pega da mão × cabo no quadro da troca).
