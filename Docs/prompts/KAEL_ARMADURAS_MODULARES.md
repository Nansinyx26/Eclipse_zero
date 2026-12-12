# PROMPT PARA CLAUDE CODE — Armaduras modulares no personagem (Eclipse Zero / Unreal Engine 5.8.4)

> Cole este arquivo inteiro no Claude Code, na raiz do projeto Unreal.
> Versão da engine informada: 5.8.4. **Confirme em `*.uproject` → `EngineAssociation`** e adapte nomes de API/plugins se divergir.

---

## 0. PAPEL E REGRAS

Você é engenheiro técnico de personagens (Tech Art + C++/Python) no jogo **Eclipse Zero** (RPG 3D, mundo aberto, 5 classes, protagonista Kael Veyron).
Objetivo: **importar 9 peças de armadura (GLB da Meshy), prepará-las, vinculá-las ao esqueleto do personagem, ajustá-las ao corpo e garantir que deformem corretamente em todas as animações**, entregando um sistema de equipamento modular.

Regras:
1. Trabalhe em um **branch novo** (`feature/armor-pipeline`). Commits pequenos, um por fase. Não apague nem sobrescreva assets existentes.
2. **Antes de alterar qualquer coisa, execute a Fase 0 e me mostre o relatório.** Só prossiga após minha confirmação, a menos que eu tenha dito "execute tudo".
3. Todo processamento fora da UE deve ser **script reproduzível** em `Tools/ArmorPipeline/` (Python/Blender headless), com log em `Saved/ArmorPipeline/report.md`.
4. Não confie em suposições abaixo marcadas como **(verificar)**: confirme renderizando previews (turntable PNG) e inspecionando as malhas.
5. Se algo exigir uma decisão de arte (ex.: qual peça é qual), pergunte em vez de inventar.
6. **DECISÃO DO PROJETO: manter TODOS os polígonos originais (~1.500.000 tris por peça). É PROIBIDO decimar, retopologizar ou reduzir a malha do LOD0.** Só são permitidas operações que não removem triângulos (soldar vértices duplicados sem fundir faces, separar ilhas, recentrar, escalar, skinning). A estratégia de renderização é **Nanite Skeletal Mesh** (§4).

---

## 1. INVENTÁRIO DOS ARQUIVOS (já analisado)

Local: `/mnt/user-data/uploads/` (copie para `SourceArt/Armor/Raw/`).

| Arquivo | Peça provável | Triângulos | Texturas | Observações medidas |
|---|---|---|---|---|
| `Botas_Alta-Fenda.glb` | Botas altas | 1.499.892 | 4096² ×2 | Assimetria forte (0,31). Vista de topo mostra 2 pegadas: **par ou 1 bota + outra sobreposta (verificar)** |
| `Elmo_Corvo-Rachado.glb` | Elmo fechado com cristas | 1.499.490 | 4096² ×2 | Bbox 1,78×1,99×1,44. Silhueta em XY parece **perfil** → frente provavelmente ao longo de ±X **(verificar orientação)** |
| `Faldas_da_Noite_.glb` | Faulds / saia de placas | 1.499.654 | 4096² ×2 | Simétrico (0,98). Topo oco (cintura). Nó `world` com scale 0,0601 |
| `Fantasy_Armor.glb` | Peitoral + ombreiras (torso) | 1.499.484 | 4096² ×2 | Simétrico (0,999). Nó `world` scale 0,0600 |
| `Manto_do_Abismo_Rachado.glb` | Capa com gola | **30.963** | 2048² ×3 (base, MR, **normal**) | Único já em low-poly, sem Draco, doubleSided, com normal map. Gerado via pygltflib (não é saída direta da Meshy) |
| `Spiked_Gauntlet.glb` | Manopla(s) com espinhos | 1.499.944 | 4096² ×2 | Bbox 1,59×2,0×1,71, simétrico (0,98), silhueta lateral diagonal. **Pode ser par ou peça de braço/ombro (verificar)** |
| `Subarmadura_Tecno.glb` | Gibão/camisa de mangas longas | 1.499.684 | 4096² ×2 | **Modelada em T-pose** (2,0 de largura × 1,78 de altura). Sem calça |
| `Tassete_Asa-de-Corvo.glb` | Tassete (coxote) de **uma** perna | 1.499.872 | 4096² ×2 | Assimétrico (0,72): **espelhar para a outra perna**. Nó `world` scale 0,0610 |
| `fantasy_pants.glb` | Calças (par de pernas) | 1.499.872 | 4096² ×2 | Simétrico (0,98). Pernas retas |

### Problemas técnicos comuns (todos precisam de tratamento)

- **Sem esqueleto, sem skin weights, sem animações** em nenhum arquivo (0 skins, 0 anims).
- **~12 milhões de triângulos no total** (8 peças × ~1,5 M + capa com 31 mil). Decisão: **manter tudo** e renderizar via **Nanite Skeletal Mesh** (§4). Sem Nanite, esse volume skinado não roda em tempo real.
- **Vértices não soldados** (vértices ≈ 3× triângulos, ~4,49 M por peça) → soldar (sem fundir faces nem reduzir triângulos).
- **Draco** (`KHR_draco_mesh_compression`) + **WebP** (`EXT_texture_webp`) em 8 arquivos. **Não dependa da importação direta do GLB na UE**; converta antes para FBX (ou glTF limpo) com PNG e valide.
- **Escala não confiável**: a Meshy normalizou cada peça para ~±1 (≈2 unidades) **de forma independente**; o tamanho relativo entre peças (bota vs. elmo vs. torso) foi perdido. Nós `world` com scale ≈0,06 em 4 arquivos são resíduo disso. **Ajuste sempre por medição contra o corpo**, nunca pela escala do arquivo.
- **Texturas**: 8 peças têm só *albedo + metallicRoughness* (sem normal map). Só a capa tem normal.
  - `metallicRoughness` do glTF: **G = roughness, B = metallic** (R livre). Para o padrão ORM da UE, preencher **R = AO** (ou branco).
  - Normal map do glTF é **OpenGL (+Y)**; a UE espera **DirectX (−Y)** → **inverter canal verde** (ou marcar *Flip Green Channel*) na capa e em qualquer normal gerado/bakeado em convenção glTF.
- **Eixos/unidades**: glTF = Y-up, metros, mão direita. UE = Z-up, centímetros, frente = +X. Confirme que nada ficou 100× pequeno/grande nem virado.

---

## 2. FASE 0 — DESCOBERTA (somente leitura; entregar relatório)

1. Ler `*.uproject`: versão da engine, plugins ativos (Interchange, glTF Importer, Chaos Cloth, Control Rig, IK Rig, Skeletal Mesh Editing Tools, Python Editor Script Plugin).
2. Localizar o **personagem do jogador (Kael Veyron)**: Skeletal Mesh, Skeleton, Physics Asset, AnimBP, Blueprint/C++ do Character, sistema de classes e **criador de personagem** (se já existir).
3. Identificar o tipo de esqueleto: **UE5 Mannequin (Manny/Quinn)**, MetaHuman, ou customizado. Listar a hierarquia de ossos (pelve, spine_01..05, clavicles, upperarm/lowerarm/hand, thigh/calf/foot/ball, neck/head) e a **pose de repouso (A-pose ou T-pose)**.
4. Listar animações existentes (idle, walk, run, sprint, jump, roll, ataques por classe, escalada, etc.).
5. Verificar ferramentas externas disponíveis: **Blender 4.x** (CLI), `gltf-transform`, Python 3, e se o módulo `unreal` (Python) roda no editor.
6. Gerar **turntable PNG** (frente/lado/costas/topo) de cada GLB e **confirmar** os itens "(verificar)" da tabela da §1 (qual peça é qual, par vs. única, orientação do elmo).
7. Salvar tudo em `Saved/ArmorPipeline/00_discovery.md` e **parar para minha revisão**.

---

## 3. FASE 1 — PRÉ-PROCESSAMENTO (fora da UE, script Blender)

Para cada GLB, em `Tools/ArmorPipeline/preprocess.py`:

1. Importar o GLB (decodificando Draco; WebP→PNG).
2. Aplicar transformações (`world` scale), recentrar origem, definir orientação (frente = +X no destino UE; ver FBX export `-Y forward, Z up` conforme necessário).
3. **Soldar vértices duplicados** (merge by distance com limiar mínimo, sem colapsar faces; a contagem de triângulos deve permanecer ≈1,5 M) e remover apenas triângulos degenerados (área zero). **Não remover geometria interna.**
4. **Separar ilhas** quando for par/peça espelhável (botas L/R, manoplas L/R, tassete → espelhar para L/R, ombreiras se houver).
5. **NÃO reduzir polígonos.** Manter a malha completa como LOD0 único. Como não há normal map nas 8 peças Meshy, **não** fazer bake; a geometria já carrega o detalhe. Reempacotar `ORM` (R=AO ou branco, G=roughness, B=metallic).
6. Texturas: **manter 4096²** (sem reduzir). PNG sem perda como fonte; compressão BC7 (cor) / BC5 (normal da capa) na UE com **Virtual Textures / streaming** ativos.
7. **Sem LODs de geometria** (Nanite Skeletal Mesh usa LOD de animação). Opcional: gerar um *conjunto de fallback* decimado **em pasta separada** (`SourceArt/Armor/Fallback/`) apenas para plataformas/configs sem Nanite; o conjunto principal permanece com 100% dos polígonos.
8. Exportar FBX por peça para `SourceArt/Armor/Processed/` + relatório (tris antes/depois — devem ser iguais —, tamanho de textura, bbox). Se o FBX não comportar o volume (limite de vértices/tempo), usar glTF limpo ou USD e justificar no relatório.

---

## 4. RENDERIZAÇÃO COM 100% DOS POLÍGONOS (NANITE SKELETAL MESH)

Premissas (verificar na 5.8.4 antes de implementar):
- Nanite em **Skeletal Mesh** existe (opção *Enable Nanite Support* no Skeletal Mesh Editor; uma draw call por mesh; Virtual Shadow Maps; **sem LODs de geometria, usa LOD de animação**), mas na linha 5.8 ainda é **recurso em evolução** e há recursos de skinned mesh ainda não suportados. **Teste e documente o que funciona**: morph targets, cloth (Chaos Cloth), translucência, materiais com World Position Offset, máscaras de material, Leader Pose Component, Physics Asset.
- **Mesh Merge/Leader Pose + Nanite**: validar se cada slot pode ser um Nanite Skeletal Mesh independente seguindo o `LeaderPoseComponent`; se não, documentar alternativa.
- Custo estimado: ~12 M de tris de fonte + 16 texturas 4096² (~22 MB cada em BC7 com mips ≈ 0,35–0,4 GB) + capa 3×2048². Usar Virtual Textures e medir (`stat GPU`, `stat Nanite`, `r.Nanite.Visualize`).

Exceções (documentar e me avisar, **não decidir sozinho**):
- **Capa** (31 mil tris, a única que já não tem 1,5 M): deixar como Skeletal Mesh comum se o cloth não for compatível com Nanite.
- Se uma peça precisar de **cloth/morph não suportado em Nanite**, manter 100% dos polígonos em Skeletal Mesh **sem** Nanite para aquela peça, medir o custo e me reportar antes de qualquer redução.

Plano B (só ativar se eu autorizar): conjunto *fallback* decimado de `SourceArt/Armor/Fallback/`, selecionado por configuração (ex.: `r.Armor.UseFallback`).

---

## 5. FASE 2 — SKINNING E ENCAIXE NO CORPO

Para cada peça, vincular ao esqueleto do Kael:

| Peça | Ossos principais | Método |
|---|---|---|
| Elmo | `head` (+`neck`) | Rígido ao `head` (ou skin leve com `neck`) |
| Peitoral + ombreiras | `spine_03–05`, `clavicle_l/r`, `upperarm_l/r` | Transferência de pesos do corpo + limpeza manual nos ombros |
| Subarmadura | corpo inteiro | Transferência de pesos do corpo; **converter T-pose → pose de repouso do esqueleto** antes do skin |
| Calças | `pelvis`, `thigh`, `calf`, `foot` | Transferência de pesos + correção de joelho/virilha |
| Botas | `calf`, `foot`, `ball` | Pesos rígidos por segmento (sola em `ball`) |
| Manoplas | `lowerarm`, `hand` (+ dedos se houver) | Pesos do `lowerarm`→`hand`; espinhos rígidos |
| Tassete (L/R) | `thigh_l/r` (+`pelvis`) | Rígido/semi-rígido seguindo a coxa; **evitar interpenetração com a calça** |
| Faulds | `pelvis`, `thigh_*` | Skin + física (Chaos Cloth/Physics Asset) nas lâminas e espinhos |
| Capa | `spine_05`, `neck`, `clavicle_*` | Skin no topo + **Chaos Cloth** (Max Distance pintada, colisão com Physics Asset) |

Passos:
1. **Alinhar escala por medição**: ajustar cada peça às medidas do corpo (largura de ombros, comprimento de coxa/canela, circunferência de cintura, tamanho de cabeça/pé). Registrar os fatores aplicados em `Saved/ArmorPipeline/fit_factors.json`.
2. Para pesos (malhas de 1,5 M tris): calcular os pesos em uma **malha proxy decimada** (apenas auxiliar, **nunca exportada**) e **transferir para a malha completa** por *Data Transfer* (vertex groups por proximidade de face, interpolado); depois suavizar/normalizar (máx. 4–8 influências por vértice conforme o projeto). A malha final mantém 100% dos polígonos.
3. Criar **Morph Targets** no corpo base para "encolher/afundar" a carne sob a armadura (evita *clipping*) e/ou **máscaras de material** para esconder regiões do corpo cobertas por cada slot.
4. Importar na UE como **Skeletal Meshes usando o Skeleton existente** (não criar skeleton novo). Criar/ajustar **Physics Asset** para cloth e colisão.

---

## 6. FASE 3 — MOVIMENTO (validação e correção)

1. Montar uma **cena de teste** (`/Game/Test/L_ArmorFit`) com o Kael equipado com o set completo, e reproduzir **todas** as animações existentes em loop.
2. Pose de estresse (Control Rig ou animação de teste): braços acima da cabeça, agachamento profundo, chute alto (coxa 90°), giro de tronco ±60°, ataque amplo, rolamento.
3. Verificar e corrigir: ombros (peitoral vs. clavícula), cintura (faulds vs. coxas), joelhos, tornozelos (bota), pulso (manopla), pescoço (elmo/gola da capa).
4. Quando o skinning padrão não bastar: **corrective morph targets** e/ou **Pose Driver** (RBF).
5. Capa e faulds: calibrar cloth (rigidez, amortecimento, gravidade, colisão) para não atravessar o corpo em correria/pulo/rolamento.
6. Capturar frames de cada animação (sprite sheet PNG) e anexar ao relatório de validação.

---

## 7. FASE 4 — SISTEMA DE EQUIPAMENTO NO JOGO

1. **Data Asset** `ArmorSetData` com slots: `Head`, `Chest`, `Undersuit`, `Legs`, `Boots`, `Hands`, `ThighGuards`, `Waist`, `Cape`.
2. Um `SkeletalMeshComponent` por slot com **Leader Pose Component** apontando para o mesh base (todas as peças seguem a mesma animação); opcionalmente *merge* de malhas para reduzir draw calls.
3. **Material mestre** `M_Armor` (BaseColor, ORM, Normal, tint, sujeira/desgaste, emissivo) + **Material Instances** por peça. Normal em convenção UE (verde invertido).
4. Compatível com as **5 classes** e com o **criador de personagem** (variação de corpo/proporções): se houver morphs de corpo, as peças devem acompanhá-los (morphs correspondentes por peça ou skinning que absorva a variação).
5. Funções para equipar/desequipar/trocar em runtime (Blueprint + C++), respeitando o slot e escondendo regiões do corpo coberta.
6. Salvar presets de set (ex.: "Conjunto Corvo-Rachado") para testes.

---

## 8. CRITÉRIOS DE ACEITE

- [ ] Todas as 9 peças importadas, nomeadas (`SK_Armor_<Peça>_<L/R>`), com materiais corretos (sem normal invertido, sem textura WebP/Draco residual).
- [ ] Nenhum *clipping* visível do corpo nas animações existentes (idle/walk/run/jump/roll/ataques) e nas poses de estresse.
- [ ] Capa e faulds com física estável, sem explodir nem atravessar o corpo.
- [ ] **Contagem de triângulos de cada peça no LOD0 final = original (~1,5 M; capa ~31 mil).** Relatório comprova antes/depois.
- [ ] Nanite Skeletal Mesh ativo e funcional nas peças compatíveis; incompatibilidades documentadas com números de custo (GPU/memória).
- [ ] Sistema de slots funcionando em runtime (equipar/trocar sem travar).
- [ ] Scripts reproduzíveis em `Tools/ArmorPipeline/` + `Saved/ArmorPipeline/report.md` com decisões e fatores de escala.
- [ ] Nenhum asset anterior do projeto alterado sem backup/commit separado.

---

## 9. ENTREGA

Ao final de cada fase: resumo curto (o que foi feito, o que falhou, números reais, próximos passos) + lista de arquivos criados/alterados. Se encontrar bloqueio (ex.: esqueleto sem ossos necessários, plugin ausente, GLB que não decodifica), **pare e me pergunte** com 2–3 opções.