# Armadura do Kael em partes (T-021) e esqueleto da mão (T-032)

Estado em 2026-11-28: **5 peças vestidas no corpo riggado (Blender), mão com 15 ossos de dedo por lado, importado na
Unreal no mesmo esqueleto do Kael**. Falta: ligar na ficha e testar no jogo (animações, MetaHuman, espada), fechar a
mão com as animações (redirecionar as cadeias de dedos), refinar o polegar, camisa tática (não há modelo 3D).

## Peças (pasta do usuário `Desktop/Sprites Amardura Kael`, cópia idêntica em `Data/Kael/Armadura_Partes`)
| Peça | Original | Reduzida (`Data/Kael/Armadura_Reduzida`) |
|---|---|---|
| Colete de couro preto | 1 milhão de faces, 4K, sem esqueleto, normalizada a 12 cm | 40 mil faces, texturas 2K |
| Casaco longo de couro (ombreiras azuis) | idem | idem |
| Calça tática (com botas e joelheiras) | idem | idem |
| Manoplas esquerda e direita (proteção azul + luva) | idem | idem |
As duas imagens da **camisa tática** (manga curta e longa, logo KAEL) são referência 2D: não existe modelo 3D dela.
Gerar o modelo (ex.: Meshy imagem→3D) gasta créditos e depende de autorização do usuário.

## Pipeline (originais nunca alterados)
1. `Tools/Blender/inspecionar_armadura.py` — malhas, vértices, tamanho, texturas (`Saved/armadura_inspecao.json`).
2. `Tools/Blender/reduzir_pecas.py` — **solda os vértices** (o Meshy grava 3 vértices por triângulo; sem soldar o
   Decimate desmancha a superfície em pontos) e reduz para 40 mil faces; texturas 2K; fotos de cada peça.
3. `Tools/Blender/vestir_armadura.py <kael_rig.glb> <reduzidas> <saída.glb> <fotos>`:
   - colete: largura dos ombros ×1,15, topo no pescoço; casaco: pela altura (gola na base da cabeça, barra no meio da
     canela) e **mangas giradas/esticadas até o braço** (pose A); calça: cintura ao chão; luvas: no eixo do antebraço
     com **os dedos para a ponta da mão** (a peça vem com os dedos para −Z);
   - shrinkwrap "por fora" (6 mm) em tudo menos nas luvas; pesos copiados do corpo (Data Transfer);
   - **remove a mão do corpo** (faces com peso > 50 % em hand_l/hand_r: 5.904 faces) — os dedos do corpo atravessavam a luva;
   - **esqueleto da mão**: 5 dedos × 3 falanges por lado, nomes do manequim UE5 (`thumb_01_l` … `pinky_03_r`),
     posicionados pelos dedos da própria luva (agrupamento k-means no plano da mão; polegar = grupo mais deslocado
     na direção da palma); dedos da luva pesados nas falanges, palma no `hand_*`, punho misturado com o antebraço;
   - fotos: `Docs/Evidencias/Armadura/vestido_{frente,lado,costas}.png`, `mao_l_aberta.png`, `mao_l_dobrada.png`.
   Saída: `Data/Rigged/kael_armadura_rig.glb`.
4. `Tools/Import/importar_armadura_kael.py [ligar|voltar]` — Interchange com o esqueleto do `kael_rig` (as animações
   continuam valendo); malha em `/Game/EclipseZero/Characters/Heroes/Kael/Armadura/kael_armadura_rig`. `ligar` troca a
   malha da `DA_Hero_Kael_MH` (backup em `Saved/bak_clima/armadura/`); `voltar` devolve o `kael_rig`.

## Problemas resolvidos
- Peças "salpicadas" depois de reduzir: vértices não soldados (ver passo 2).
- Casaco grande demais (escala pela envergadura): agora pela altura; mangas abertas (~40°) × braço (~60°): giro.
- Luva de ponta-cabeça (apontei o topo da peça para a mão): eixo invertido.
- Dedos do corpo saindo pela luva: mão do corpo removida.
- Faixas esticadas na luva: o shrinkwrap puxava os dedos da luva para o toco do antebraço (sem a mão do corpo).
- Importação: a propriedade `common_skeletal_meshes_and_animations_properties` do pipeline é só leitura — alterar
  o subobjeto direto. O acesso remoto do Python pode falar com um jogo `-game` aberto em vez do editor: fechar os jogos
  do benchmark antes.
