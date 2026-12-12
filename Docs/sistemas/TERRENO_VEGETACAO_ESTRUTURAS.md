# Terreno, vegetação e estruturas do mundo — auditoria e correções

Prompt: [Docs/prompts/TERRENO_VEGETACAO_ESTRUTURAS.md](../prompts/TERRENO_VEGETACAO_ESTRUTURAS.md) (2026-11-29).
Mapa: **L_Eclipse_Mundo**, o mapa que o jogo abre. Regra do usuário: tudo no jogo normal, não em fase de teste.

## 1. Varredura (somente leitura)
Script: `Tools/Mundo/varrer_mundo.py`. Saída: `Saved/auditoria_mundo/varredura.json`, com os 1546 atores (local,
tamanho, malha, escala, terreno sob a pegada, apoio). Esse arquivo é o registro antes de qualquer mudança.

Para cada ator com malha, mede:
- o terreno em 5 pontos da pegada, por traço só contra o colisor do Landscape;
- o primeiro apoio abaixo da base, ignorando o próprio ator e os HLOD;
- a base, pelas caixas de limite.

| Região | Atores avaliados | Flutuando | Enterrados | Corretos | Observação |
|---|---|---|---|---|---|
| Velmora (floresta e vilarejos) | 430 | 315 | 27 | 88 | |
| Ruínas de Carmesin ("Cidade Abandonada": a cidade destruída do original) | 176 | 154 | 9 | 13 | |
| Aurora | 243 | 14 | 0 | 147 | 82 no subsolo (interiores, de propósito) |
| Metrópole | 461 | — | — | — | subterrânea, piso próprio; fora desta tarefa |

- **Origem técnica** (assinatura em 200 objetos):
  - os objetos foram colocados com **Z = altura da própria malha** (ex.: árvore de 10,8 m em Z = 10,8 m; o
    `bloco_17` de 10,5 m em Z = 10,5 m);
  - as malhas têm pivô na base, e o script de montagem somou a altura ao chão (que valia 0 na época): erro de caixa de
    limite desatualizada;
  - depois o relevo mudou (o terreno hoje fica a 0,9–3 m nessas áreas), e os objetos ficaram suspensos de 2 a 12 m;
  - os outros flutuando/enterrados vêm da mesma montagem sobre o relevo antigo.
- **Vegetação espalhada** (25 `AEZVegetationScatter` em Velmora): 6109 instâncias amostradas, nenhuma flutuando
  (o espalhador já usa traços).
- **Árvores da versão Web:**
  - 20 árvores avulsas (`/Game/EclipseZero/Buildings/Estruturas/arvore_1..6`);
  - os 25 espalhadores de Velmora usam o kit simples `/Game/EclipseZero/Environments/Nature`.
- **Grama:** nenhuma. O `M_Terreno_Floresta` é procedural, com duas cores misturadas por inclinação, ruído e clima;
  não tem `LandscapeGrassOutput`, camadas pintadas nem Foliage (0 atores).
- **Assets realistas já no projeto** (pacotes que o usuário adicionou do Fab, `PACOTES_FAB.md`):

  | Pacote | O que tem |
  |---|---|
  | Megaplants (PVE 5.8) | amieiro-negro, aveleira e cipreste; Nanite Foliage + Dynamic Wind |
  | OvergrownFactoryENV | carvalho, hera e plantas de ruína |
  | Mobile_Trees_44 | 10 árvores leves |
  | GV_FreeShrubsPack | arbustos com vento |
  | Scene_QuarrySlate | 20 gramas realistas e rochas |
  | StyleHex | flores estilizadas (usar com parcimônia) |

  A receita realista por bioma já existe no `Tools/Mundo/povoar_flora8k.py` (mapa de 8 km).
- **Duplicados:** existem atores `aurora_*` fora da praça atual (ex.: `aurora_altar_cristal` em (−83, −201) m). São os
  duplicados da Aurora da auditoria dos NPCs, com a decisão do usuário pendente. Foram só apoiados no chão, nada
  apagado.

## 2. Correção das estruturas flutuantes — FEITA (2026-11-29)
Script: `Tools/Mundo/corrigir_apoio.py simular|aplicar|desfazer`. O backup guarda a transformação antes e depois de
cada ator; `desfazer` volta o último.

Regras de colocação:

| Caso | Onde fica a base |
|---|---|
| Objeto pequeno (< 3 m) e árvores | terreno do centro da pegada, afundado 5% da altura (até 15 cm) |
| Construção grande | ponto mais baixo da pegada − 5 cm (nenhum canto no ar) |
| Encosta com desnível > 1 m e > 15% da altura | lista de ajuste manual |
| Sobre outra estrutura que não se mexe | apoia nela |

Ficam de fora: portais, NPCs, blocos da cidade, pisos, peças, espalhadores, Metrópole e interiores.

- **Resultado:** 482 avaliados, 345 corrigidos (309 desceram até 12 m; 36 subiram até 3 m), 65 já certos.
  - Velmora: 133 desceram, 27 subiram;
  - Carmesin: 157 desceram, 9 subiram;
  - Aurora: 19 desceram.
  - Ajuste manual: 0 (o terreno sob as pegadas é suave, 1–9 cm).
  - Nova simulação: 0 a corrigir.
- Backup: `Saved/auditoria_mundo/backup_apoio_20261129_165537.json`.
- Fotos antes e depois (PIE, mesma câmera): `Docs/Evidencias/Terreno/carmesin_antes.png` → `carmesin_depois.png`;
  `velmora_clareira_antes.png` → `velmora_clareira_depois.png`.
- **Pendente:** reconstruir os **HLOD** do World Partition. Os proxies de longe foram feitos com as posições antigas e
  ainda mostram as silhuetas flutuando no horizonte. Isso pede o editor fechado (commandlet
  `WorldPartitionBuilderCommandlet -Builder=WorldPartitionHLODsBuilder`).

## 3. Árvores da versão Web trocadas — FEITO (2026-11-29)
Script: `Tools/Mundo/trocar_arvores_web.py simular|aplicar|desfazer`. Backup:
`Saved/auditoria_mundo/backup_arvores_20261129_165905.json`.

**25 espalhadores de Velmora:** as malhas do kit `/Environments/Nature` viraram as espécies realistas do mapa de 8 km.
A quantidade e a colisão de cada camada ficaram iguais (6103 instâncias).

| Kit / Web | Agora |
|---|---|
| pinheiro | cipreste (Megaplant, esqueleto + Dynamic Wind) |
| carvalho | carvalho OvergrownFactory + amieiro-negro (Megaplant) |
| bétula | aveleira (Megaplant) + Mobile_Trees_44 |
| árvore seca | amieiro nu (City Sample) + cipreste seco |
| arbusto | arbustos GV (vento no material) |
| samambaia | plantas OvergrownFactory |
| rochedo / pedra com musgo | rochas Scene_QuarrySlate |

**20 árvores avulsas** (`/Buildings/Estruturas/arvore_1..6`): malha trocada por carvalho OvergrownFactory ou
Mobile_Trees_44, com a mesma altura (8,4–10,8 m) e a base no mesmo chão (calculada pela malha, sem ler caixa de
limite).

- Fotos: `Docs/Evidencias/Terreno/velmora_clareira_arvores.png`, `velmora_mata_arvores.png`.
- Ficaram do kit: tocos, troncos caídos e cogumelos (não há equivalente realista nos pacotes; os tocos destoam).
- Rochas grandes do Quarry são bem maiores que o "rochedo" do kit: uma foto saiu de dentro de uma (rever a escala).

## 4. Grama — FEITA (2026-11-29)
Script: `Tools/Mundo/criar_grama_mundo.py [so_mascara | desfazer]`. Cores do chão: `Tools/Mundo/cor_terreno.py
[original]`.

- **Landscape Grass** no `M_Terreno_Floresta`: `LandscapeGrassOutput`, com pesos num nó Custom (`EZ_Grama_Pesos`):
  - manchas por ruído de mundo de 12 m e 3,5 m;
  - inclinação (some acima de ~40°);
  - nada abaixo da água;
  - × (1 − máscara).

  Geração em tempo de execução (`grass.GrassMap.UseRuntimeGeneration=1`, já no `DefaultEngine.ini`): nada salvo no
  mapa.
- **Tipos** (`/Game/EclipseZero/Mundo/Vegetacao/Grama/`):

  | Tipo | Malhas | Densidade (instâncias / 10 m²) | Some de |
  |---|---|---|---|
  | `LGT_EZ_GramaBaixa` | grama verde OvergrownFactory (B_Grass 1/2/Leaf) + capim Quarry tingido de verde | 120 + 75 | 30–50 m |
  | `LGT_EZ_GramaAlta` | touceiras Quarry tingidas | 32 | 40–60 m |
  | `LGT_EZ_Flores` | flores StyleHex + plantas OvergrownFactory | raras | 25–40 m |

  O Quarry entra tingido pela `MI_EZ_GramaQuarry_Verde` (`Color Overlay` 0,32/0,52/0,16 a 0,6, vento 1).
- **Máscara de exclusão** `T_EZ_MascaraGrama`:
  - 466 pegadas reais + 1 m de margem; a praça da Aurora fica 100% sem grama;
  - os arredores da Aurora ficam 10,8% excluídos (só as construções);
  - total 0,5% do terreno;
  - ignora o que está enterrado (topo mais de 10 m abaixo): o `interiores_fundo` (caixa de 296 × 160 m, 60 m
    abaixo) tirava 74% da grama em volta da Aurora.
- **Chão mais verde:** musgo (0,055; 0,09; 0,03) → (0,065; 0,118; 0,035); solo (0,11; 0,08; 0,045) →
  (0,092; 0,088; 0,045). As frestas entre os tufos parecem grama baixa, não terra.
- **Limite da engine:** 65 536 instâncias por variedade e por componente do Landscape (~126 m), cerca de 4 por m² por
  variedade. Pedir mais densidade é cortado em silêncio. O gramado contínuo vem de várias variedades somadas + o chão
  verde. Subir `grass.MaxInstancesPerComponent` custaria milhões de instâncias na GPU.
- **Problemas resolvidos no caminho:**
  - o PIE dizia "No grass data": a engine só atualiza os tipos de grama dos componentes no mundo do EDITOR. Foi
    preciso carregar os 65 pedaços do Landscape no editor, deixar atualizar (256 componentes com os 3 tipos) e
    salvar;
  - o capim Quarry original é seco e saía preto na névoa.
- **Fotos:** `Docs/Evidencias/Terreno/velmora_clareira_final.png`, `carmesin_final.png`, `aurora_arredores_grama.png`.

## 5. Cidade Abandonada (Ruínas de Carmesin) — FEITA (2026-11-29)
- Estruturas apoiadas no chão (seção 2), grama (seção 4).
- `Tools/Mundo/vegetacao_carmesin.py [desfazer]`: 9 espalhadores (tag `EZ_Carmesin_Mata`, um por zona), **3692
  instâncias**:
  - árvores que tomaram a cidade: carvalho, amieiros nus, Mobile e amieiro-negro com vento;
  - arbustos GV e plantas de ruína;
  - capim alto;
  - pedras como destroços.

  Só pousam no terreno: nada atravessa as ruínas, mas crescem coladas nelas.
- Foto: `Docs/Evidencias/Terreno/carmesin_final.png`.
- Falta: hera subindo nas paredes. As heras do OvergrownFactory precisam ser coladas na face das paredes (traço
  horizontal + normal).

## 6. HLOD — FEITO
- 77 atores HLOD do L_Eclipse_Mundo reconstruídos (commandlet `WorldPartitionHLODsBuilder`, 50 s, sem erro; log em
  `Saved/auditoria_mundo/hlod_build.log`). As silhuetas de longe acompanham as posições corrigidas.
- Rodar de novo depois de mudanças grandes (ver BUGS: `MSYS_NO_PATHCONV=1` e o mapa depois de `-run=`).

## 7. Desempenho (PIE do editor, ~3792×2200: mais pesado que o jogo real)
| Local | GPU | Game thread |
|---|---|---|
| Arredores da Aurora (grama) | 15,5 ms | 23,6 ms |
| Floresta densa de Velmora (árvores realistas + grama) | 20,5 ms | 25,8 ms |
Medir de novo no jogo empacotado (o PIE do editor infla os tempos).

## 8. Hera nas paredes — FEITA (2026-11-29)
Script: `Tools/Mundo/hera_ruinas.py [desfazer]`, tag `EZ_Hera`. **278 heras em 59 ruínas**:
- Carmesin: portões, avenida, praça, mercado, vigia, galerias, fendas, laboratório, coração;
- Velmora: ruínas, aqueduto, torre caída, forte.

As heras do OvergrownFactory (`SM_Ivy_01/02`, `SM_IvyDecal_01–04`) pendem do pivô e são finas no X local. Colocação:
- um traço horizontal de fora para dentro acha a face da parede (só vale se bater na própria ruína);
- o pivô fica 3 cm à frente da face, com o X local na normal da parede;
- a hera desce até perto do chão;
- sem colisão; um `AEZPieceInstancer` por malha e zona (52 instanciadores);
- espaço de 2,3 m entre heras, 28% de falhas aleatórias.

Foto: `Docs/Evidencias/Terreno/hera_carmesin.png`, `textura_carmesin.png`.

## 9. Textura do terreno — FEITA (2026-11-29)
Script: `Tools/Mundo/textura_terreno.py [desfazer]`. Backup salvo: asset
`/Game/EclipseZero/Materials/Backup/M_Terreno_Floresta_antes_textura` + `Saved/bak_grama/M_Terreno_Floresta.uasset.antes_textura`.

No `M_Terreno_Floresta`, o `lerp(musgo, solo)` dá lugar ao nó Custom `EZ_Terreno_Cor`, que entra no
`EZ_Clima_Cor.C` (o clima — molhado, poças, neve — continua por cima). O mapa normal vem do `EZ_Terreno_Normal`.

| Camada | Textura | Onde |
|---|---|---|
| Grama | `T_Ground_Grass_D/N` (A_Surface_Footstep), em 2 escalas (2,6 m e 8,3 m, anti-repetição), puxada para o verde do projeto | base |
| Terra | `T_Terra_BC/N` (nossa) | manchas onde a grama 3D é rala (mesmo ruído do `EZ_Grama_Pesos`) |
| Terra com pedras | `T_TerraPedras_BC/N` (nossa), dessaturada e esquentada (tirava um tom roxo) | encostas acima de ~37° |

Dois problemas na primeira tentativa: o Landscape ficou com o xadrez do material padrão (falha de compilação).
- As superfícies Megascans do Quarry são **texturas virtuais**: o nó Custom não aceita ("Bad type TextureVirtual").
- O projeto tem **ray tracing**: `T.Sample()` com derivadas não compila nos shaders de raio ("Opcode Sample not valid
  in shader model lib_6_6(closesthit)"). Usar a macro `Texture2DSample(T, TSampler, uv)`.

Fotos: `Docs/Evidencias/Terreno/textura_aurora.png`, `textura_velmora.png`, `textura_carmesin.png`.

## 10. Desempenho com tudo (PIE do editor, ~3792×2200)
| Local | GPU | Game thread |
|---|---|---|
| Arredores da Aurora | 16,9 ms (antes da textura 15,5) | 25,0 ms |
| Floresta de Velmora | 20,8 ms (antes 20,5) | 27,0 ms |
| Carmesin (ruínas, mata, hera) | 21,9 ms | 26,9 ms |

## 11. Ajuste fino do terreno — FEITO (2026-11-29, pedido "ajustar mais o terreno")
**Caminhos de terra** entre as cidades (o prompt pedia "estradas e caminhos entre as cidades"). Traçado de projeto em
`Data/Mundo/caminhos.json`, que não vem do original. São 4 caminhos:
- Aurora → Carmesin, pela rua entre as zonas;
- Carmesin → Pedramusgo, pela borda leste de Velmora;
- Pedramusgo → Clareira dos Sinais, pela faixa entre as zonas;
- Clareira → Moinho.

Como entram no jogo:
- **Máscara:** núcleo de 2,6 m com valor 0,67, borda suave e traçado sinuoso (desvio de ±3,7 m). Tira a grama
  (`livre = 1 − 1,6·máscara`).
- **Material:** vira terra batida (`EZ_Terreno_Cor` lê a máscara). Em volta das construções, a margem da máscara
  também deixa terra pisada.
- **Espalhadores:** ganham pontos a evitar a cada 6 m, então nenhuma árvore fica no caminho (233 pontos).

**Flores silvestres:**
- `LGT_EZ_Flores` com as touceiras do StyleHex (64 / 10 m², somem de 20 a 32 m) + plantas do OvergrownFactory;
- manchas maiores (`(m2 − 0,5)·3`) nas clareiras e campos;
- capim alto 45 / 10 m².

**Rochas grandes** do Quarry (a `Ledge_Rock_L_01` tem 5 × 2,1 m e era usada até ×1,4): escala 0,35–0,6.

**Tocos e troncos caídos** do kit simples viraram o arbusto Greasewood (Megaplant, com vento) e pedrinhas do Quarry. Os
cogumelos ficaram.
- Script: `Tools/Mundo/ajustar_flora.py [desfazer]` (backup `Saved/auditoria_mundo/backup_flora_20261129_175451.json`).
- 34 espalhadores: 50 camadas de rocha, 50 de tocos; 9676 instâncias.

**Encostas sem o tom roxo:** a terra com pedras, marrom pouco saturado sob o céu azul (Lumen), virava lilás nas
montanhas. Agora é pedra cinza neutra.

**Fotos:**
- `Docs/Evidencias/Terreno/caminho_velmora_final.png`: trilha, flores, árvores realistas, montanhas em pedra cinza;
- `caminho_aurora_carmesin.png`.

**Custo (GPU, PIE):**
- com 100 flores/10 m² até 45 m: +4 ms;
- depois do ajuste (64 até 32 m):

| Local | GPU |
|---|---|
| Floresta de Velmora, mesmo ponto | 20,75 ms (antes 20,8) |
| Carmesin | 21,6 ms |
| Vista longa e aberta do caminho de Velmora (enquadramento novo) | 25,3 ms |

## 12. Pendências
5. As muralhas e prédios da Aurora são caixas escuras (`EZCityBlock`). Vai no prompt de muralhas e portões.
6. Navegação: o projeto não tem NavMesh (auditoria dos NPCs). Colisão das estruturas movidas: a mesma de antes.
