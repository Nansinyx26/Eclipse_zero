# Pavimentação das cidades — auditoria, diagnóstico e plano (prompts 01–04, 2026-11-28)

Pedidos: sistema modular de pavimentação (01), medieval (02), cyberpunk (03), acabamento e clima (04), com área de
demonstração lado a lado ANTES de espalhar pelo mapa (recomendação do usuário). As imagens enviadas são direção de
arte (paralelepípedo irregular em beco, espinha-de-peixe com poças, lajes grandes gastas com mato nas juntas, chapa
metálica molhada com neon, asfalto molhado com rachaduras e faixas) — não são texturas.

## 1. Auditoria (medida no projeto)
**Mapas e pisos das cidades** (caixas planas dos `AEZCityBlock`, material `M_EZCor` = cor sólida por caixa):
| Mapa / cidade | Piso hoje | Área |
|---|---|---|
| `L_Eclipse_Mundo` (o jogo abre este) — Praça da Aurora | 10 caixas, 4 tons de cinza-roxo, sem textura | 3.293 m² |
| Bairro da Muralha | 3 caixas marrom-escuro | 2.569 m² |
| Distritos da praça / interiores | 8 / 5 caixas | 457 / 1.670 m² |
| Vilas de Velmora, Mercado Afundado, Praça Carmesim | o próprio terreno (`M_Terreno_Floresta`) | — |
| Metrópole (caverna; nos dois mapas) | 105 caixas: asfalto, calçadas e pisos de zona em cor sólida, juntas a cada 10 m, meio-fio claro | 121.709 m² |
Nenhum piso tem textura, junta real, relevo, desgaste, variação ou transição; tudo é plano e de cor única. O clima
(F1, `clima_cidade.py`) já molha esses pisos (escurece, brilho, poças por ruído), mas sem saber onde estão as juntas e
depressões.

**Recursos no projeto** (grátis, já importados):
| Uso | Pacote | O que serve |
|---|---|---|
| Cyberpunk | SoulCity (Epic) | `MI_Slums_Concrete*` (+ versões _Wet), `MI_Slums_Concrete_Tiles*`, `MI_Generic_Concrete01(_Wet)`, pisos `SM_Slums_Floor_01a..j`, escadas `SM_slum_roads_stair_*` + trims, `T_Slums_Manhole_M/N`, `T_RainPuddleMask` |
| Industrial | OvergrownFactoryENV | `MI_AsphaltPatch_01`, `MI_ConcreteGrunge(_Moss)`, `MI_ConcreteDamage`, decais `MI_Decal_Patch_Concrete_Large_01_A..C`, `SM_ConcreteFloor_01`, `SM_TileFloorFactory_*`, `T_TileGround_*` |
| Terra/pedra solta | Scene_QuarrySlate, FC_Coastal_Landscape, A_Surface_Footstep | cascalho, lama, terra, pedra (texturas de chão natural) |
| **Medieval** | — | **nada**: não há paralelepípedo, laje, espinha-de-peixe, meio-fio de pedra, canaleta nem madeira de ponte |
Engine 5.8.4: sem Starter Content instalado. **Nanite Tessellation disponível** (`r.Nanite.Tessellation=1` por padrão,
saída Displacement no material, `bEnableTessellation`): relevo real a partir do mapa de altura em malhas Nanite.
Ferramentas: Blender 5.2 (linha de comando, já usado pelo projeto), Python/HLSL/C++ no editor.

## 2. Diagnóstico
1. Falta todo o conjunto medieval (texturas, materiais e peças).
2. O cyberpunk tem material bom no SoulCity/Overgrown, mas espalhado em mestres diferentes, sem o clima do projeto e
   sem variação por mundo; a Metrópole não usa nada disso.
3. Pisos são caixas de cor única: repetição não é o problema, é a ausência de superfície.
4. Poças do clima aparecem por ruído, não nas juntas/depressões/canaletas (pedido 04).

## 3. Plano (aditivo; nada existente é removido; a cidade só muda depois de aprovada a área de demonstração)
| Etapa | O que | Como |
|---|---|---|
| P1 | Mestre único `M_EZ_Piso` (`Content/EclipseZero/Environment/Ground/MasterMaterials`) | textura BC + Normal + ORH (AO, aspereza, altura) em coordenada de mundo; anti-repetição (rotação/deslocamento por célula de mundo + variação macro de tom); tom por instância; sujeira/musgo nas juntas pela altura; **Nanite Tessellation** com o mapa de altura (relevo real perto, desliga longe); clima embutido: escurece, brilho, **poças nas juntas e depressões** (altura baixa), ondulação da chuva, secagem desigual. Parâmetros controlados pela `MPC_Weather` (não troca material) |
| P2 | Texturas PBR medievais geradas de GEOMETRIA real no Blender (`Tools/Blender/gerar_pisos.py`): paralelepípedo irregular, lajes antigas grandes, blocos de calçada, espinha-de-peixe (praça), pedra clara de castelo, pedra escura de fortaleza, terra compactada, terra com pedras, madeira envelhecida | pedras modeladas (tamanho, bisel, lascas, desnível), juntas com terra; bake Cycles 2K por 2 m (1 mm/px) de cor, normal (DirectX), AO e altura; ladrilhável sem costura |
| P3 | Cyberpunk: reaproveitar SoulCity/Overgrown no `M_EZ_Piso` (asfalto, concreto, concreto em placas) + gerar o que falta (chapa xadrez metálica, painel técnico, grade de drenagem, piso com linhas de guia emissivas discretas) | mesmo gerador; emissivo só nas linhas |
| P4 | Peças com geometria: meio-fio, degraus, canaleta, tampa de bueiro, grade, borda de transição | Blender → Unreal (Nanite nas peças grandes, LOD comum nas pequenas) |
| P5 | **Área de demonstração** (faixas 8 × 8 m lado a lado, placas com o nome) | teste de escala, relevo, transição, colisão, sol/pôr do sol/noite/neon, chuva/tempestade/secagem, 3ª pessoa e isométrica, custo (instruções, ms) |
| P6 | Aplicar nas cidades (Aurora → Velmora → Metrópole), por região: centro organizado, vila com terra e pedra, fortaleza escura, comercial gasto, Metrópole por distrito | só depois da aprovação da P5 |
| P7 | Decais (sujeira, lama, rachaduras, marcas de roda, musgo; óleo, marcas industriais, sinalização) com distância de corte | — |

Riscos: Nanite Tessellation é recurso novo (testar custo); textura de 2K × 3 por material × ~20 materiais ≈ 250 MB
(streaming virtual se preciso); o `M_EZCor` continua para as caixas que não forem piso.

## 4. Progresso (2026-11-28 noite)
### P2 — texturas medievais: FEITO (9 conjuntos 2K, geometria real)
`Tools/Blender/gerar_pisos.py <padrão> <saída> [res] [semente]` (Blender 5.2, `gerar_pisos_todos.sh` em lote,
~70 s cada em 2K na GPU). Saída `Data/Pisos/<padrão>/` (BC sRGB, N DirectX, ARH = AO/aspereza/altura, H 16 bits,
info.json). Ladrilho de 2 m (espinha 1,92 m, período da rede) — 1 mm/px; sem costura (cópias em ±T).
| Padrão | Peças | Relevo visível |
|---|---|---|
| paralelepipedo | 236 pedras irregulares com topo abaulado e bordas lascadas | 3,5 cm |
| lajes | 22 lajes grandes (22 % partidas), poros | 4,7 cm |
| blocos | calçada 40 × 20 cm, junta 6 mm | 0,75 cm |
| espinha | tijolos 24 × 8 cm em espinha-de-peixe | 2,1 cm |
| castelo | blocos claros 40 cm, junta fina | 1,3 cm |
| fortaleza | lajes escuras grandes | 3,2 cm |
| terra / terra_pedras | terra compactada com cascalho / com pedras meio enterradas | 1,6 / 4,1 cm |
| madeira | tábuas de 17–25 cm, veio | 3,6 cm |
Problemas resolvidos: bake com centenas de objetos levava >17 min (um BVH por objeto) → malha única com atributos
`tom`/`loc` por vértice (1 min); "dunas" na terra (soma de senos) → fBm periódico; pedras soltas enterradas → topo
acima da terra; paralelepípedo "pão" → cúpula/bisel menores; juntas largas (subdivisão encolhe a peça) → +6 %.

### P1 — material-mestre: FEITO
`Tools/Pisos/criar_mestre_piso.py` → `/Game/EclipseZero/Environment/Ground/MasterMaterials/M_EZ_Piso` (27 nós,
356 instruções de pixel, 6 amostras). Material Attributes (o enum do Python não tem MP_DISPLACEMENT; o
`MakeMaterialAttributes` tem a entrada Displacement), Nanite Tessellation ligada (8 cm, centro 0,5), normal em espaço
de mundo, coordenada de mundo. Instâncias por padrão (`Tools/Pisos/importar_pisos.py`):
`/Game/EclipseZero/Environment/Ground/Medieval/MI_Piso_<Nome>` (ladrilho e Relevo do info.json; tom, sujeira, musgo).

### P5 — área de demonstração: FEITA (medieval), testada no PIE
`Tools/Pisos/criar_demo_pisos.py` → nível próprio `/Game/EclipseZero/Maps/L_Demo_Pisos` (os mapas do jogo não foram
tocados): céu completo (o clima funciona igual), grade `SM_Piso_Grade_8m` (8 m, 64×64, Nanite, colisão em caixa),
9 faixas 8 × 8 m com placa, câmera de teste. Fotos: `Tools/Testes/foto_demo_pisos.py <pasta> [geral|perto|baixo|todas] [sufixo]`.
- **Relevo real confirmado**: rente ao chão as pedras recortam o horizonte (Nanite Tessellation), não é só normal map.
- Chuva (tempestade, umidade 1,0): escurecimento uniforme, brilho no topo das pedras, água espelhando nas juntas.
- Achado e corrigido no caminho: (1) padrão do ARH era sRGB e quebrava a compilação; (2) `delete_all_material_expressions`
  deixava nós soltos com parâmetros duplicados → apaga um a um; (3) "camuflagem" com chuva: o ruído macro amostrava o
  `T_Terreno_Alturas`, que é o relevo da ilha inteira (manchas duras de meio metro) → value noise procedural em HLSL;
  água da junta subia para o topo das pedras de pouco relevo → só abaixo de 0,5 da altura.
Evidências: `Docs/Evidencias/Pisos/folha_v5.png` (sol × chuva), `folha_baixo_sol.png` (relevo), `folha_perto_sol.png`.

### Ajustes dos medievais (pedido do usuário "ajustar medievais antes", 2026-11-28)
- Luz da demo = luz do jogo: sol 6 lux 6500 K, céu 1,0 com hemisfério de baixo preto, neblina 0,0436 (queda 0,2, a
  −68,5 m), pós-processo com viés de exposição −0,4, contraste 1,06, saturação 1,05, vinheta 0,25, motion blur 0,15
  (lidos do `L_Eclipse_Mundo` e copiados em `criar_demo_pisos.py`). Antes as pedras claras pareciam brancas.
- Lampião por faixa (2.700 K, a 3 m) para o teste noturno. **Cuidado de escala**: o sol do jogo tem só 6 lux; 900 cd
  (≈100 lux no chão) deixou TUDO amarelo e estourado (`folha_ciclo_v6.png`); usar ~40 cd (escala das luzes da Aurora).
- Paralelepípedo: pedras menores (8,5–12,5 × 9–19 cm), contorno mais irregular, mais escuro e variado.
- Espinha: tijolo velho marrom (0,24/0,135/0,095) em vez de laranja.
- Lajes e fortaleza: ladrilho de 4 m em 4K (1 mm/px) — repetição de longe.
- Cor das pedras: manchas largas, poros escuros (Voronoi, nas pedras com poros), pontos claros de líquen.
- Juntas e terra: grão fino SEM costura (ruído 4D no toro: cos/sin de x e y — o ruído comum do Blender não é periódico).
- Terra e terra com pedras: seixos/rochas (esfera achatada irregular) em vez de cubos ("caixas" na terra) + pedrinhas;
  cúpula proporcional ao tamanho da pedra.
- Ciclo de teste automático: `Tools/Testes/teste_pisos_ciclo.sh <pasta> [prefixo]` (sol, pôr do sol, noite, noite com
  tempestade, secagem 1/2,5/5,5 min). Medido: chuva → umidade 1,0 e poças 0,87; +1 min 0,64/0,83; +2,5 min 0/0,53
  (a rua seca antes da poça); +5,5 min tudo seco. Custo: `Tools/Testes/custo_pisos.sh` (GPU com e sem tessellation).

- **Custo medido** (PIE, vista das 9 faixas = 720 m² de piso, `custo_pisos.sh`): GPU 15,82 ms com tessellation × 14,49
  sem (+1,33 ms); render thread +0,5 ms. Com o sumiço do relevo por tamanho na tela (`DisplacementFadeRange`, que é
  em PIXELS: some abaixo de 8 → 2 px) ficou +1,15 ms nesta vista próxima; em rua longa o chão distante não paga o relevo.
  Relevo de perto intacto (`folha_fade.png`). 356 instruções de pixel, 6 amostras.
- Evidências finais desta rodada: `folha_ciclo_v7.png` (sol, pôr do sol, noite, noite com tempestade, secagem 1 / 2,5 /
  5,5 min) e `folha_fade.png`.

### P6 — APLICADO no Refúgio da Aurora (mapa do jogo L_Eclipse_Mundo), testado no PIE (2026-11-28)
`Tools/Pisos/aplicar_pisos_aurora.py [desfazer]`: 40 peças da grade Nanite de 16 m (`SM_Piso_Grade_16m`, sem
colisão) cobrindo 5.181 m²:
| Área | Piso |
|---|---|
| Praça (51,4 m) | Lajes antigas (4 m, 4K) |
| 4 caminhos radiais (2,4 m) | Espinha-de-peixe por cima da caixa |
| Bairro da Muralha (48 m) + 2 ruas | Paralelepípedo |
| Anéis do monumento da Chama, telhados, interiores | sem mudança |
- C++: `FEZCityBox::bCollisionOnly` — a caixa continua segurando o jogador, mas não é desenhada (o piso com relevo
  fica no lugar da face de cima; com a caixa visível as juntas afundavam dentro dela). 4 caixas marcadas (lista em
  `Saved/bak_pisos/aurora_caixas.json`); `desfazer` remove os pisos (tag `EZ_Pisos_Aurora`) e volta as caixas.
- Alturas: caixa escondida → o meio do relevo no topo da caixa (lajes −0,2 cm para não cobrir o 1º anel); caixa
  visível (caminhos) → o fundo das juntas no topo dela.
- **Reconstruir a Aurora (`construir_cidade.py`) desfaz isto: rodar `aplicar_pisos_aurora.py` de novo depois.**
- Teste (`Tools/Testes/foto_aurora_pisos.py <pasta> [sufixo] [vistas]`, `Docs/Evidencias/Pisos/Aurora/`): sol (praça
  com lajes e caminhos em espinha, bairro todo em paralelepípedo, relevo rente ao chão, isométrica), tempestade de dia
  (lajes refletindo os lampiões) e à noite (paralelepípedo refletindo as janelas). Folhas: `folha_aurora_sol.png`,
  `folha_aurora_chuva_noite.png`.
- Custo na praça (PIE, cena assentada): GPU 26,59 ms com relevo × 25,75 sem (**+0,84 ms**). A 1ª medição logo depois
  do teleporte teve picos de 400 ms (células do World Partition carregando): esperar a cena assentar antes de medir.

### P3 — CYBERPUNK: FEITO na demonstração, testado no PIE (2026-11-28)
8 pisos gerados de geometria no mesmo gerador (`gerar_pisos.py`, perfis novos com `sub` = subdivisão (0 = aresta
viva de metal), `forma` = cubo|rocha, `amp_junta`, peças com `emis` = linha luminosa, `e` = espessura própria):
| Padrão | Geometria | Ladrilho / relevo | Extra |
|---|---|---|---|
| asfalto | 4.500 britas (instâncias) num ligante cinza-escuro | 2 m / 0,3 cm | — |
| concreto | placas de 1,2–2,6 m com junta de corte, poros | 4 m 4K / 0,55 cm | — |
| concreto_rachado | placas partidas e desniveladas | 4 m 4K / 1,2 cm | — |
| chapa | chapa xadrez (1.600 saliências a ±45°) | 1,2 m / 0,4 cm | metal 1,0 |
| painel | módulos de 1 m: moldura, ranhura, placa, grelha de ventilação, rebites | 2 m / 2,1 cm | metal 0,7, **linha de guia emissiva** (máscara `T_Painel_E`) |
| grade | barras a cada 3,5 cm e travessas, vão fundo | 1 m / 8 cm (limite) | metal 0,9 |
| industrial | placas 1 × 0,5 m aparafusadas | 2 m / 0,95 cm | metal 0,9 |
| subterraneo | ladrilhos 30 cm gastos | 1,2 m / 0,5 cm | — |
- Gerador: peças em grande quantidade usam 24 malhas-base reaproveitadas com escala (asfalto, chapa); passada de
  bake extra `EMIT` só do material das linhas → `T_<Nome>_E.png`.
- Mestre: `Metalico` (parâmetro) e emissão atrás da chave estática `TemEmissao` (`Emissao` × `CorEmissiva` ×
  `IntensidadeEmissiva`): só o painel paga a amostra a mais. Base: 358 instruções, 6 amostras.
- Instâncias em `/Game/EclipseZero/Environment/Ground/Cyberpunk/MI_Piso_*`; fileira "Cyberpunk" na `L_Demo_Pisos` com
  letreiros de neon (`MI_Neon_Ciano/Magenta/Vermelho`, filhos do `M_EZ_Raio`) e a luz colorida junto de cada letreiro.
- Teste: dia, noite com neon, noite com tempestade (`Docs/Evidencias/Pisos/Cyber/folha_cyber2.png`,
  `folha_cyber_noitechuva3.png`): concreto molhado com faixas de neon vermelho, painel com as linhas de guia ciano,
  chapa e grade com brilho magenta, ladrilhos do subterrâneo banhados de magenta.
- Achados: `unreal.Color(...)` POSICIONAL no Python é (B, G, R, A) — o "ciano" saía amarelo; usar `r=`, `g=`, `b=`.
  Concreto rachado com inclinação 0,8° em placas de 2 m mostrava as laterais como triângulos pretos → 0,3°.
  Reflexo só aparece entre a câmera e a luz: a luz do neon fica no fundo da faixa, junto do letreiro.

### P6 — APLICADO na Metrópole (L_Eclipse_Mundo e L_Eclipse_Mundo_8k), testado no PIE (2026-11-28)
`Tools/Pisos/aplicar_pisos_metropole.py [desfazer] [mapa=8k]`: 257 peças (grade de 64 m nas áreas ≥ 100 m, 16 m nas
menores), 378.714 m² (chão da caverna de 514 m + 9 distritos); 182 caixas só colisão (calçadas e as juntas antigas de
2 cm; meio-fio e contorno de neon ficam). Instância por distrito em
`/Game/EclipseZero/Environment/Ground/Cyberpunk/Metropole/MI_Piso_Metro_<distrito>`:
| Distrito | Piso | Umidade de subsolo / extras |
|---|---|---|
| ruas da caverna | asfalto | 0,6 |
| Praça Central / Núcleo Ômega | painel (linhas de guia) | 0,25 / 0,2 |
| Torres de Vidro | concreto polido (aspereza ×0,7) | 0,4, tom 0,4 |
| Porto Aéreo | concreto | 0,45, tom 0,45 |
| Trilhos Suspensos | chapa xadrez | 0,3 |
| Mercado Neon | ladrilhos | 0,45, poças 0,1, tom 0,5 |
| Distrito Industrial | placas industriais | 0,3, sujeira 0,5 |
| Subníveis | concreto rachado | 0,6, poças 0,3, sujeira 0,6, tom 0,45 |
| Arcologia Verde | concreto com musgo | 0,45, musgo 0,3, tom 0,5 |
- Mestre ganhou `UmidadeBase`/`PocasBase` (máximo com a MPC): a caverna é abrigada (MPC = 0 lá dentro) e o chão
  úmido é o que reflete o neon.
- 1ª versão: concreto claro estourava em branco com a exposição da caverna (viés +0,6) → tom 0,4–0,5; o asfalto com
  poça base fazia manchas (asfalto não tem junta) → só umidade.
- Teste (`Tools/Testes/foto_metropole_pisos.py`, `Tools/Testes/ir_para.py x y yaw pitch z=<cm>` para entrar na caverna):
  `Docs/Evidencias/Pisos/Metropole/folha_metropole_v2.png`. Custo dentro da Metrópole: GPU 19,25 ms com relevo ×
  18,23 sem (+1,0 ms).
- Pendente: ruas de asfalto escuras demais na câmera de teste (o reflexo rasante do neon não aparece bem no
  SceneCapture: conferir na tela real); vista isométrica bate numa estrutura.

### P4 — PEÇAS com geometria: FEITAS, testadas na demo e APLICADAS na Metrópole (2026-11-29)
**Gerador** `Tools/Blender/gerar_pecas.py <peca>` (Blender 5.2, `-b`): blocos com bisel, lascas e rugas por ruído,
atlas por Smart UV, bake Cycles de cor (com AO), aspereza e normal (OpenGL, padrão glTF); metal e LED como fatores do
glTF. Saída `Data/Pisos/Pecas/<peca>/SM_<Nome>.glb` + `info.json`. Origem no centro (x), z = 0 = nível da rua.
| Peça | Medidas (m) | Notas |
|---|---|---|
| meio_fio_pedra | 2,0 × 0,17 × 0,25 | blocos de pedra |
| canaleta_pedra | 2,0 × 0,43 × 0,17 | calha em U |
| degraus_pedra | 2,0 × 0,97 × 0,48 | 3 degraus 16 × 32 cm |
| bueiro_ferro | 0,70 × 0,70 × 0,30 | grade de ferro em moldura de pedra |
| meio_fio_tec | 2,0 × 0,19 × 0,28 | concreto + cantoneira de aço parafusada (topo a +15 cm) |
| canaleta_grade | 2,0 × 0,40 × 0,27 | U de concreto, grade de aço a cada 3 cm, topo no nível da rua |
| degraus_tec | 2,0 × 0,90 × 0,48 | 3 degraus 16 × 30 cm, friso de aço e LED no espelho |
| tampa_manutencao | 1,0 × 1,0 × 0,21 | tampa de aço Ø 80 cm em colar de concreto |

**Importação** `Tools/Pisos/importar_pecas.py [pecas...]` → `/Game/EclipseZero/Environment/Ground/ModularMeshes/Pecas/<Nome>/`.
As MIs passam a filhas do `M_GLTF_EZ` (molham e empoçam com a chuva). Nanite ligado, **menos nas escadas**: com
Nanite a colisão complexa sai da malha de reserva simplificada e a escada virava um bloco. Escadas usam colisão complexa
como simples; as outras peças, uma caixa.

**Demo** `Tools/Pisos/criar_demo_pecas.py` (L_Demo_Pisos, tag `EZ_DemoPecas`): trecho medieval em (20, 13) m e
cyberpunk em (20, −22) m, DENTRO do `Demo_Chao`. Cada trecho tem rua, meio-fio dos dois lados, canaleta, calçada
+13 cm, bueiro/tampa e escada para uma plataforma de 48 cm. Fotos: `Tools/Testes/foto_demo_pecas.py <pasta> [sufixo]`,
em `Docs/Evidencias/Pisos/Pecas/*_sol2.png` e `*_chuva_noite.png` (as peças molham e refletem o neon como o piso).

Colisão (`Tools/Testes/colisao_escada.py soltar|medir`, pés = base da cápsula; a cápsula fica ~2 cm acima):
- rua 2,2; calçada 15,2; último degrau e plataformas 50,2.
- Nos degraus do meio, a cápsula (raio ~35 cm) se apoia no bico do degrau seguinte (27–29 cm no 1º degrau). É o
  normal do CharacterMovement, não falha de colisão.

**Instanciador C++** `AEZPieceInstancer` (`Source/EclipseZero/WorldSystem/EZPieceInstancer.h/.cpp`):
- campos `Mesh`, `Materials` (por slot), `Transforms` (relativas ao ator), `bCollision`, `CullDistance`;
- desenha tudo num HISM; `Rebuild()` roda no `OnConstruction`;
- milhares de peças sem um ator por peça. Serve também para os módulos das muralhas.

**Metrópole** `Tools/Pisos/aplicar_pecas_metropole.py [desfazer] [mapa=8k]`, tags `EZ_Pecas_Metropole` + `EZC_metropole`.
Para reconstruir a Metrópole, rodar na ordem `construir_metropole.py` → `aplicar_pisos_metropole.py` → este script.
- **Borda de cada uma das 9 zonas** (calçada a +8 cm):
  - meio-fio técnico com o topo rente à calçada (peça 7 cm abaixo), cantoneira virada para a rua;
  - canaleta com grade colada ao meio-fio, do lado da rua, 1,2 cm acima do asfalto. O piso é uma grade contínua e não
    dá para afundar a canaleta, então um fundo escuro fino (caixa) fica sob a grade para ela parecer vazada;
  - a faixa antiga de "meio-fio claro" (caixa de 1,2 m × 12 cm) some;
  - o contorno de neon vira uma linha de LED de 8 cm rente ao piso, a 28 cm da borda (luz integrada discreta, prompt 03).
- **Tampas de manutenção:** nas ruas da caverna, numa grade de 24 m (metade sorteada); mais 6 no Distrito Industrial
  e 6 nos Subníveis.
- **Distrito Industrial: 2 plataformas de carga** 10 × 5 m × 48 cm, centros em (−2595,1; 1197,8) m e (−2575,1; 1177,8) m.
  Corpo em caixa, piso industrial em cima, borda de meio-fio técnico com a cantoneira para fora, degraus técnicos na
  frente. São o único desnível real da Metrópole onde cabem os degraus.
- **Regra de colocação:** cada peça só entra onde traços de cima acham o chão esperado e longe dos postes. Nada
  atravessa torre, poste ou estrutura do original.
- **Concreto mais escuro só na Metrópole:** MIs filhas com `BaseColorFactor` 0,42 em
  `/Game/EclipseZero/Environment/Ground/Cyberpunk/Metropole/Pecas/`. A exposição da caverna (+0,6) deixava o concreto
  quase branco. A demo não muda.
- **Caixas mudadas:** guardadas em `Saved/bak_pisos/metropole_pecas[_8k].json`; o script devolve antes de reaplicar
  (idempotente) e no `desfazer`.

Quantidades:
| Mapa | Meio-fios | Canaletas | Tampas | Plataformas |
|---|---|---|---|---|
| L_Eclipse_Mundo | 1998 (16 pulados) | 2013 (13 pulados) | 142 + 12 | 2 |
| L_Eclipse_Mundo_8k | 1173 (841 pulados) | 1193 (833 pulados) | 139 + 12 | 2 |

No mapa de 8 km, as torres do horizonte avançam até 8 m além da borda das zonas. As peças são puladas ali, de
propósito.

Teste no PIE (L_Eclipse_Mundo):
- Colisão (relativa ao piso da caverna): rua 2,2; meio-fio 10,2; calçada 10,2; topo da plataforma 57,2; último degrau
  58,2.
- Fotos com `Tools/Testes/foto_metropole_pecas.py <pasta> [sufixo] [vistas]`, em
  `Docs/Evidencias/Pisos/Pecas/Metropole/pecas_*_escuro.png`.
- Custo com `Tools/Testes/custo_pecas.sh`, que esconde e mostra as peças no PIE (`Tools/Testes/pecas_visiveis.py`):
  GPU 21,61/21,59 ms com as peças × 21,53 ms sem (**+0,07 ms**, ruído); render thread +0,1–0,2 ms.

Limites conhecidos:
- Na caverna as peças ficam secas: a MPC manda umidade 0 lá dentro e o `M_GLTF_EZ` não tem umidade base. O piso
  continua úmido.
- A vista "canto" da Praça bate numa torre do original.

### Falta (próximas etapas, nesta ordem)
1. ~~P3 cyberpunk~~ feito; ~~aplicar na Metrópole~~ feito (com umidade fixa de subsolo).
2. ~~P4 peças + colisão~~ feito (demo e Metrópole). Falta: aplicar as peças MEDIEVAIS na Aurora (meio-fio, canaleta,
   bueiro, escadas), rampas e passagens elevadas.
3. ~~Testes de pôr do sol, noite, secagem e custo~~ feitos; falta a vista isométrica.
4. ~~Ajustes medievais~~ feitos (ver acima). Pendente menor: a espinha ainda puxa para o terracota (ok para tijolo);
   textura esticada nas paredes verticais do relevo parece mato seco nas juntas.
5. P6: Aurora FEITA; Velmora/vilas (chão = terreno) e Metrópole (cyberpunk) depois; P7 decais.
6. Depois da pavimentação: muralhas, torres e portões (`Docs/prompts/MURALHAS_E_PORTOES.md`).
