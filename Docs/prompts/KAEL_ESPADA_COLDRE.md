# CLAUDE.md — Espada (Frostmourne gótica azul) + Coldre/Arnês de costas

Projeto Unreal Engine 5.8.4. Este arquivo descreve a tarefa de implementar a espada e o coldre no personagem jogável, ajustados ao corpo e aos movimentos.

## Regras gerais

- Responda e comente comigo em português. Identificadores de código, nomes de assets e logs em inglês.
- Trabalhe de forma autônoma e entregue funcionando. Só me pergunte se algo for realmente bloqueante.
- Escopo: APENAS a espada e o coldre. Não mexa em armadura, roupas ou outros itens.
- Prefira mudanças pequenas e commitáveis. Não refatore código fora do escopo.
- Não assuma nomes de bones, classes ou pastas sem confirmar no projeto.
- **GEOMETRIA ORIGINAL, SEM DECIMAR:** use TODOS os polígonos dos dois modelos (coldre ~1,5M tris, espada ~741k tris). Não decime, não faça retopologia e não substitua por low-poly, nem como "otimização". Soldar vértices duplicados é permitido (não muda a forma). Se algo na engine impedir o uso da malha completa, pare, me explique o que impede e proponha alternativas. Não degrade a malha por conta própria.
- Mantenha também os UVs e as texturas 4K originais (sem rebake).

## Preencher antes de começar (placeholders)

- Projeto (.uproject): `[CAMINHO_DO_.uproject]`
- Engine UE 5.8.4: `[CAMINHO_DA_ENGINE]`
- Arquivos de entrada: `[CAMINHO_DOS_ARQUIVOS]`

## 0. Arquivos de entrada

- `frostmourne.glb` — espada
- `sword_harness__1_.glb` — coldre/arnês
- Imagens de referência (use para conferir orientação e proporção):
  - `espada_e_coldre_4k.png`: espada sozinha, empunhadura para cima
  - `a_clean_png_style_render_on_a_transparent_checkerb__1_.png`: coldre sozinho. É o design correspondente ao GLB: crista com gema azul no topo, alças em Y com ombreiras de escamas, fenda central vertical (bainha aberta) e ponta com gema embaixo
  - `Espada_Gótica_com_Arnês_Arcano_Azul.png`: conceito da espada dentro de um arnês em X. É só referência de como a espada fica "vestida"; o coldre real é o do GLB

## 1. Fatos já verificados sobre os GLBs (não precisa re-investigar)

- Ambos usam `KHR_draco_mesh_compression` + `EXT_texture_webp`. O importador glTF/Interchange do Unreal não suporta essas extensões, então NÃO importe o .glb direto no Unreal.
- Cada GLB tem 1 mesh, 1 material (baseColor + metallicRoughness, sem normal map e sem emissive), sem skin e sem animação. Texturas WebP de 4096x4096.
- Espada: ~2,22M vértices, ~741k triângulos. Bounds normalizados: X ±0,295, Y ±0,99 (comprimento), Z ±0,097 (espessura).
- Coldre: ~4,49M vértices, ~1,5M triângulos. Bounds: X ±0,646, Y ±1,0, Z ±0,18.
- Os vértices NÃO são compartilhados (triangle soup de gerador 3D por IA), com UVs em ilhas minúsculas e fragmentadas. Faça merge by distance (~1e-5) antes de calcular normais (sem decimar depois).
- O nó raiz "world" tem scale ≈ 0,06. Os dois modelos foram normalizados para ~2 unidades de altura cada, então NÃO têm proporção real entre si nem com o personagem. A escala final deve ser calibrada (seção 3.4).
- Canais metallicRoughness: R≈1 (AO, praticamente branco), G = rugosidade, B = metal. Já está no layout ORM do Unreal.
- O brilho azul (runas, núcleo da lâmina, gemas) está pintado no albedo, sem mapa de emissão. Espada: rugosidade média ~0,11, metal médio ~0,29. Coldre: couro, rugosidade média ~0,51.

## 2. Antes de codar: inspecione o projeto e me resuma em poucas linhas

Descubra e anote:

- Projeto C++ (existe `Source/`) ou só Blueprint? Siga o que já existe.
- A classe do personagem jogável, o SkeletalMesh e o Skeleton usados, os nomes reais dos bones (spine_xx, clavicle_l/r, upperarm_l/r, hand_r, neck/head, pelvis) e o AnimBP / Anim Layers / Linked Anim Graph.
- Se usa Enhanced Input, e qual tecla está livre para "sacar/guardar espada" (padrão sugerido: R).
- Quais animações existem: locomoção, pulo, agachar, rolar, escalar, nadar, e se há equip/unequip. Liste só as relevantes.
- Se já existe algum sistema de arma/equipamento. Se existir, integre nele em vez de criar um paralelo.
- Convenções de pastas e nomes do projeto. Siga-as.

## 3. Pipeline de assets (reprodutível, scriptado)

Crie scripts em `Tools/SwordHolster/` para que tudo possa ser refeito.

### 3.1 Pré-processamento

Use Blender 4.2+ headless (bpy). Os GLBs vieram do Blender 4.2, que lê Draco e WebP. Se não houver Blender, use gltf-transform ou ferramenta equivalente e me diga o que usou.

- Importar o GLB, aplicar a escala do nó, soldar vértices (merge by distance ~1e-5, sem alterar a forma) e remover apenas geometria degenerada (faces de área zero). NÃO decimar.
- Converter texturas WebP → PNG, mantendo 4096x4096.
- Exportar FBX com eixos corretos para o Unreal (Z-up, -Y forward) e escala em cm. Documente a convenção escolhida.

### 3.2 Espada (Static Mesh)

- Pivô na empunhadura: centro da pegada trançada, entre o pomo e a guarda.
- Escala: comprimento total (pomo→ponta) padrão de 130 cm, calibrado pela altura do personagem (3.4). Deixe esse valor num parâmetro único.
- Malha completa (~741k tris, UVs originais) como Static Mesh com **Nanite habilitado**. Sem LODs manuais e sem decimação. Confirme que o Nanite está ativo no projeto (Project Settings / Virtual Shadow Maps e Lumen compatíveis) e que o material é compatível com Nanite.
- Sockets no Static Mesh: `Grip` (centro da pegada, orientada para a mão direita), `GuardCenter`, `BladeBase`, `BladeTip`, `Pommel`. Servem para encaixe agora e para traces de combate depois.
- Colisão: nenhuma (NoCollision). Sem overlap events e sem afetar navegação. Camera trace = Ignore.

### 3.3 Coldre (malha completa de ~1,5M tris, seguindo o corpo)

- O ideal é o coldre DEFORMAR com o torso e os ombros. Para isso, skinne no Skeleton existente do personagem (spine_01–03, clavicle_l/r, upperarm_l/r, pelvis), com pesos transferidos do corpo do personagem. Importe no Unreal escolhendo o Skeleton já existente, SEM criar skeleton novo. Isso vale para a estratégia 1 abaixo; a estratégia 2 é o plano B rígido.
- Pesos (estratégia 1): placa central da coluna 100% spine, alças de ombro entre spine_03/clavicle/upperarm com transição suave, tiras laterais baixas na pelvis/spine_01.
- Use a malha COMPLETA (~1,5M tris), com UVs e texturas 4K originais. Sem decimar, sem rebake.
- Para skinnar sem decimar a geometria: crie uma cópia proxy decimada só para calcular os pesos (automatic weights/transferência a partir do corpo do personagem) e depois transfira esses pesos para a malha completa por vizinhança (Data Transfer de vertex groups, nearest face interpolated). A geometria final continua 100% original. Suavize e limpe os pesos (limite de 4 influências por vértice, ou 8 se o projeto/engine usar) e normalize.
- **Estratégia de renderização, nesta ordem de preferência (decida validando na engine 5.8.4 e me diga o resultado):**
  1. **Skeletal Mesh com Nanite habilitado**, se o suporte a Nanite em skeletal mesh estiver disponível e estável no 5.8.4. Verifique na documentação/código da engine instalada qual flag, plugin ou CVar é necessário e quais limitações existem (materiais, morph targets, etc.). Deforma com o corpo e usa a malha completa.
  2. Se (1) não estiver disponível ou ficar instável: **Nanite Static Mesh anexado de forma rígida** a um socket do torso (spine_03 ou equivalente), com a malha completa. O coldre acompanha a rotação/translação do torso, mas não deforma. Compense visualmente com um offset calibrado e, se fizer sentido, um pequeno ajuste procedural de transform por estado de movimento.
  3. Skeletal mesh sem Nanite com 1,5M tris NÃO é aceitável por custo. Só use se eu pedir explicitamente depois de você me apresentar o custo medido.
- Se for preciso um skeletal mesh de 1,5M tris, confirme que a importação FBX comporta (índices de 32 bits, tempo de importação, memória) e use importação via script.
- Mantenha a fenda central e as tiras visíveis. É por ali que a lâmina fica à mostra.
- Socket no coldre: `Sword_Sheath` (onde a espada assenta, alinhado com a fenda central). Mesh-only, no bone spine_03 ou equivalente.
- Sem colisão. Opcional: 2–4 bones secundários nas pontas soltas das tiras baixas para leve balanço (AnimDynamics ou equivalente). Só faça se a base estiver sólida.

### 3.4 Calibração de escala e posição (medindo, não chutando)

- Meça no personagem: distância clavicle_l↔clavicle_r (largura dos ombros), comprimento pelvis→neck e altura total.
- A largura do coldre (X ±0,646) deve cobrir a largura dos ombros do personagem, com as alças passando por cima dos ombros sem atravessar o corpo. Derive a escala do coldre daí.
- A espada, sentada na fenda, deve ter: lâmina dentro da fenda, guarda logo acima da crista do coldre, e empunhadura + pomo para fora, acima do ombro e atrás da cabeça, de modo que a mão direita alcance o punho sem esticar demais. Ponta da lâmina perto do quadril/lombar, sem passar abaixo do glúteo nem atingir o chão ao agachar. Comprimento plausível: 120–140 cm.
- Salve tudo num Data Asset editável (`DA_SwordHolsterConfig`): malhas, escalas, offsets de transform, nomes de sockets e parâmetros de brilho. Assim posso ajustar no editor sem recompilar.
- Capture screenshots (frente, costas, lado) do personagem em idle para validar visualmente.

## 4. Materiais

Crie `M_Frostmourne_Master` (uma master para espada e coldre) + Material Instances `MI_Sword` e `MI_Harness`.

- BaseColor: textura albedo (sRGB). ORM: compressão Masks, sRGB desligado (R=AO, G=Roughness, B=Metallic).
- Sem normal map: todo o detalhe fino está na geometria. Não crie normal map falso.
- Emissive: derive uma máscara do brilho azul/ciano do próprio albedo (pixels de alto azul e alta saturação). Gere a máscara como textura separada via script e use `Emissive = BaseColor * Máscara * GlowIntensity`.
- Parâmetros: `GlowIntensity`, `GlowColorTint`, `PulseSpeed`, `PulseAmount` (pulsação suave com Time + seno) e `DrawnBlend` (0 = embainhada, 1 = empunhada), que aumenta o brilho quando a espada é sacada.
- A espada brilha mais forte que o coldre. No coldre o brilho é discreto (veios nas bordas e gemas).
- Two Sided desligado. Confira se as partes metálicas ficam boas no escuro e na luz com Lumen.

## 5. Sistema de equipamento + movimento

Crie um componente reutilizável chamado `SwordHolsterComponent` (C++ UActorComponent, ou Blueprint component se o projeto for BP-only), adicionado ao personagem. Ele:

- Cria/gerencia os componentes visuais: coldre como SkeletalMeshComponent (estratégia 1 da seção 3.3) com `SetLeaderPoseComponent(corpo do personagem)` (ou Copy Pose From Mesh no AnimBP, se o projeto já usar esse padrão), ou como StaticMeshComponent anexado ao socket do torso (estratégia 2), e StaticMeshComponent da espada.
- Estados: `Sheathed` (espada no socket `Sword_Sheath`), `Drawing`, `Drawn` (anexada à mão direita), `Sheathing`.
- Socket da mão: crie `Sword_Grip_R` no bone `hand_r` (ou equivalente) no Skeleton, com offset que faça o socket `Grip` da espada coincidir com a palma, lâmina saindo para frente do punho. A face plana da lâmina deve ficar alinhada com o antebraço natural.
- Input (Enhanced Input): ação `IA_ToggleSword`. Respeite os mapeamentos existentes e não conflite com eles.
- Transições: se houver montages de equip/unequip no projeto, use-as com AnimNotifies (`AN_SwordGrab`, `AN_SwordRelease`) para trocar o attachment no frame certo. Se NÃO houver, implemente um fallback procedural curto (~0,35 s): a espada interpola em arco entre o socket do coldre e o socket da mão (curva de posição + slerp de rotação), a mão direita faz um IK simples (Two Bone IK no AnimBP, alpha animado) em direção ao punho no coldre, e deixe pontos de encaixe claros (AnimNotifies e eventos) para plugar animações reais depois. Informe exatamente quais animações estão faltando.
- Com a espada sacada, o coldre continua visível e vazio. Ao guardar, o brilho volta ao nível "embainhada".
- Replicação: se o projeto for multiplayer, replique o estado Sheathed/Drawn; se for single-player, não adicione complexidade.

## 6. Comportamento com o corpo em movimento (parte crítica)

Teste e corrija, nesta ordem, com a espada embainhada:

1. Idle, walk, run, sprint: o coldre acompanha o torso e a respiração; a espada não balança sozinha nem se desprende.
2. Girar a cabeça e olhar para cima/baixo: o punho e o pomo não podem atravessar a cabeça/pescoço/cabelo/capuz. Se atravessar, aumente o offset da espada para trás/para cima ou incline-a levemente para fora (roll/pitch no Data Asset).
3. Pulo, queda, aterrissagem, agachar, rolar, escalar, nadar (apenas os que existem no projeto): o coldre não deve afundar nas costas e a ponta da espada não deve atravessar chão, paredes nem pernas. Se houver risco, implemente um ajuste leve de pose (ex.: encolher o offset da espada quando agachado) em vez de colisão.
4. Câmera: espada e coldre não podem atrapalhar a câmera de terceira pessoa (camera trace Ignore, sem spring arm hit). Em primeira pessoa, oculte espada/coldre do owner (OwnerNoSee / OnlyOwnerSee, conforme o caso).
5. As ombreiras de escamas do coldre não podem atravessar os braços ao levantá-los, correr ou atacar. Ajuste pesos de skin se necessário (iterar no Blender e reimportar).

Mantenha cada correção parametrizada no Data Asset.

## 7. Performance

- Reporte tris e draw calls finais de espada e coldre, tamanho das texturas e memória aproximada.
- Com a geometria completa, não crie LODs manuais (o Nanite cuida do nível de detalhe quando aplicável). Meça o custo no editor (stat GPU, stat Nanite, Nanite Visualization → Overview/Triangles) em cena típica e em close-up, e me reporte. Sombra dinâmica ligada, sem colisão, sem tick pesado.
- Se a medição mostrar problema sério de performance, NÃO reduza a malha por conta própria: me apresente os números e as opções.
- O componente não deve usar Tick quando nada está mudando (use eventos/timers/timeline).

## 8. Como trabalhar e entregar

1. Faça o passo 2 (inspeção) e me dê um resumo curto do que achou antes de gerar assets.
2. Importações no Unreal via Python do editor (`unreal.AssetImportTask`) ou Commandlet, scriptado em `Tools/SwordHolster/`. Compile e rode para validar. Não deixe erros nem warnings novos no Output Log.
3. No fim, entregue:
   - lista de assets criados (caminhos) e arquivos de código alterados;
   - valores finais de escala/offset no `DA_SwordHolsterConfig` e como ajustá-los;
   - como testar em PIE (tecla, o que observar);
   - riscos e pendências (ex.: animações de saque faltando, pontos de clipping restantes);
   - o que NÃO deu para validar sem rodar o jogo.

## Status (Claude Code: atualize esta lista ao avançar)

- [ ] 2. Inspeção do projeto e resumo
- [ ] 3.1 Pré-processamento dos GLBs (Blender)
- [ ] 3.2 Espada completa (~741k tris) importada com Nanite (pivô, sockets, escala)
- [ ] 3.3 Coldre completo (~1,5M tris): estratégia Nanite escolhida e validada, pesos, socket `Sword_Sheath`
- [ ] 3.4 Calibração de escala + `DA_SwordHolsterConfig`
- [ ] 4. Materiais e brilho
- [ ] 5. `SwordHolsterComponent` + input + saque/guardar
- [ ] 6. Testes de movimento e correção de clipping
- [ ] 7. Performance e relatório final
