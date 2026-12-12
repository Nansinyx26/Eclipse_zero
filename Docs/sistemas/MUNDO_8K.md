# Mundo expandido · L_Eclipse_Mundo_8k (sessão 12, 2026-11-22)

Pedidos do usuário: mundo pelo **mapa artístico** (`Docs/Referencias/Mundo/mapa_artistico.webp`) e **expansão ×4**
(lados ×4; paisagem de ~8 km). O mapa antigo `L_Eclipse_Mundo` (2 km) **não foi alterado**; backup em arquivo em
`C:/EclipseZero/EclipseZero_Unreal/Backups/2026-11-22_mundo_2km` (com `LEIAME.txt` de restauração).

## Medidas (significado verificado)
`tam` de uma região = **lados lineares** da grade de zonas do original (colunas × lado da zona, linhas × lado da zona),
em metros (`gerar_relevo.py`: `lado = tiles × TILE × U / 100`). ×4 = lados ×4 (área ×16). Prédios, personagens, armas
e móveis **não** são escalados.

| Região | Nome | Antes (m) | Agora (m) | Centro (m) | Chão (m) | Chão |
|---|---|---|---|---|---|---|
| carmesin | Ruínas de Carmesin | 237 × 237 | 949 × 949 | (271, −469) | 62,6 | plano |
| velmora | Floresta de Velmora | 527 × 527 | 2108 × 2108 | (−1348, 686) | ~31 | suavizado |
| asterion | Montanhas de Asterion | 247 × 165 | 988 × 659 | (−1100, −1256) | ~206 | suavizado |
| seraph | Deserto de Seraph | 247 × 165 | 988 × 659 | (1026, 1049) | ~27 | suavizado |
| lagoa | Lagoa Cristalina (porto oeste) | 247 × 165 | 988 × 659 | (−3036, 463) | 37,5 | plano |
| obsidiano | Cratera de Obsidiano (fortaleza) | 247 × 165 | 988 × 659 | (1670, −1320) | ~310 | suavizado |
| cidademorta | Cidade Morta | 247 × 247 | 988 × 988 | (3027, 382) | 62,8 | plano |
| metropole | Metrópole Tecnológica (vila sudoeste) | 119 × 119 | 474 × 474 | (−2729, 1202) | 26,9 | plano |
| ruinas | Cidade das Ruínas Carmesins | 119 × 119 | 474 × 474 | (1716, −262) | 78,9 | plano |
| nexuszero | Nexus Zero | 119 × 119 | 474 × 474 | (2567, −745) | 80,1 | plano |
| nexus | Nexus | 138 × 92 | 553 × 369 | (−1467, −645) | 88,7 | plano |
| aurora | Cidade da Aurora | 215 × 104 | 860 × 416 | (−2802, −963) | 112,1 | plano |

Coordenadas: X = leste, Y = sul (norte = −Y), origem no centro da paisagem. Distâncias reais entre centros (m):
Carmesin–Aurora 3.112, Carmesin–Lagoa 3.436, Carmesin–Ruínas 1.460, Carmesin–Cidade Morta 2.884,
Aurora–Cidade Morta 5.982 (todas em `Data/Mundo8k/layout.json` → `distancias_m`).

## Paisagem
- 32 × 32 componentes de 127 quads de **2 m** = **8.128 m** de lado (4.065² amostras), ZScale 300 (±768 m,
  2,3 cm por unidade). 256 células de streaming do World Partition (2 componentes ≈ 508 m). Altura −46…+465 m.
- Criada por C++ (`UEZWorldLibrary::CreateLandscapeWithLayers` → `ALandscapeProxy::Import` +
  `ULandscapeSubsystem::ChangeGridSize`), o mesmo caminho do "New Landscape" do editor (o Python da 5.8 não cria paisagem).
- Geografia pela arte com **escala única** (4,6 m por pixel da arte nos dois eixos): a geometria não é deformada para
  "corrigir" a perspectiva da ilustração (pedido do usuário). Ilha ≈ 7,4 × 4,1 km, 17,9 km² + terra sob as regiões.
- Relevo (`Tools/Mundo/gerar_mundo8k.py`): costa e praias; planalto norte com penhasco irregular (linha das cachoeiras
  da arte); montanha de gelo serrilhada (até ~465 m); terras sombrias acidentadas + vulcão/planalto da fortaleza;
  deserto com dunas e mesas; platôs **arredondados** (superelipse, transição de 350 m): cidades com miolo plano
  (processadas por último), regiões naturais com relevo suavizado (35 %); estradas de Carmesin a cada região seguindo
  o relevo suavizado (param na borda dos platôs).
- Rios traçados sobre a arte, leito sempre descendo até o mar: rio da montanha 4,2 km (8 quedas > 12 m no penhasco),
  rio do sul 1,7 km, rio sombrio 2,1 km; lago gelado na montanha (superfície 204 m).

## Material (parallax)
`/Game/EclipseZero/Mundo/Terreno/M_Terreno_8k` (`Tools/Mundo/material_terreno.py`): camadas Grama, Floresta, Rocha,
Sombrio, Areia, Neve (pesos por bioma importados na criação; assets `Camadas/LI_*`). **Parallax Occlusion Mapping**
(função da engine) sobre `T_Terreno_Alturas` (RGBA = alturas por grupo), com o canal escolhido pelos pesos das camadas →
um único POM para o terreno todo. Quality Switch: qualidade Baixa (Android baixo) sem parallax. Parâmetros:
`Parallax_Altura` (0,06), `Parallax_PassosMin/Max` (8/32), `Parallax_PlanoReferencia`.
**Texturas procedurais (substituição temporária):** o original não tem texturas de solo; geradas por
`gerar_texturas_terreno.py`. Trocar por definitivas mantendo os nomes das camadas.

## Água (plugin Water, ligado no .uproject nesta sessão)
`Tools/Mundo/agua_mundo8k.py`: oceano (quadrado de 9 km, nível 0), 3 rios pelos traçados (superfície = leito + 2 m),
lago gelado, zona de água. Nenhum corpo d'água altera o terreno (`affects_landscape = False`). A largura variável dos
rios não é exposta ao Python na 5.8 (largura padrão). Rios **não conferidos visualmente** ainda.

## Jogo
- `Inicio_8k` (PlayerStart, não espacial) em Carmesin; `Teste_Camera` (não espacial) para fotos no PIE.
- PIE testado: o herói nasce em Carmesin (270,8; −469,2) e fica no chão; terreno, camadas e oceano no horizonte
  aparecem (`Docs/Evidencias/Mundo8k/j2_*`). O mapa padrão do jogo **continua** `L_Eclipse_Mundo` até as regiões serem
  reconstruídas no mapa novo.

## Ferramentas (ordem)
1. `python Tools/Mundo/gerar_mundo8k.py` (Python do sistema) → `Data/Mundo8k/{relevo.r16, pesos_*.r8, layout.json, mapa_regioes.png}`
2. `python Tools/Mundo/gerar_texturas_terreno.py` → `Data/Mundo8k/Texturas`
3. editor: `material_terreno.py` → `criar_mundo8k.py [refazer]` → `limpar_paisagens.py apagar` → `agua_mundo8k.py`
   → `inicio_mundo8k.py` → `verificar_mundo8k.py` / `foto_mundo8k.py` / (PIE) `foto_jogo8k.py`

## Verificação (2026-11-22)
Paisagem 8.128 × 8.128 m; 8 cidades com miolo plano na altura esperada (±1 m, traço vertical no editor); regiões
naturais com relevo variável (esperado); sem buracos (1.524 amostras; ~197 trechos com mais de 6 m de desnível em 20 m
= encostas/penhascos).

## Caminhos, flora e fauna (2026-11-22)
- **Rede de caminhos** (pedido "as regiões devem se conectar"): `gerar_mundo8k.py` liga todas as regiões por árvore
  mínima + 6 ligações curtas extras (18 caminhos), rota A* numa grade de 16 m (encosta íngreme cara, mar proibido, rio =
  ponte), curvas suavizadas, perfil com rampa suave, caminho de terra pintado na camada Areia. 3 pontes marcadas
  (`layout.json → pontes`, ainda sem malha). Mapa: `Data/Mundo8k/mapa_caminhos.png`.
- **Flora**: `flora_celulas8k.py` (blocos de 256 m, mistura de biomas, cidades e caminhos livres) + `povoar_flora8k.py`
  (um `AEZVegetationScatter` por bloco). **2026-11-27: vegetação realista** (Megaplants com esqueleto e Nanite
  Foliage, Mobile_Trees_44, carvalho Overgrown, arbustos GV, rochas Quarry; o kit low-poly do web saiu do mapa):
  **339 blocos, 48.637 instâncias**, folhas por Nanite Foliage e vento por Dynamic Wind
  (`DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md`). Antes: kit de natureza do original, ~63 mil plantas
  (floresta densa em Velmora, campos, pinheiros na neve, árvores secas e rochedos nas terras sombrias e no deserto).
  O espalhador ganhou altura mínima e inclinação máxima (não planta no mar nem em penhasco).
- **Fauna**: 14 animais do original importados com esqueleto e animações (`importar_fauna.py` →
  `/Game/EclipseZero/Characters/Fauna/`) e **423 animais** postos por bioma (`povoar_fauna8k.py`, classe C++
  `AEZFaunaCharacter`: vagam, comem/sentam/dormem, presas fogem do jogador). Escala por espécie (os GLB do Meshy vêm com
  ~1,9 m de comprimento).
- Screenshots de todas as regiões: `Docs/Evidencias/Mundo8k/regioes_prancha2.png` (editor; animais em pose de referência).
- **Árvores do Fab:** a biblioteca Fab local (`C:/ProgramData/Epic/EpicGamesLauncher/VaultCache/FabLibrary/listings_v1.db`)
  tem City Sample (104 GB no cache), o groom "Nomad Wave Undercut" (MetaHuman) e o Good SKY; o **Megaplants Black Alder
  não está** baixado (falta "Add to Project" pelo editor: Window → Fab). Do City Sample foi copiado o kit
  `Prop/Kit_Tree_Alder` (2 amieiros **sem folhas**, 10 e 15,7 m, Nanite, autossuficiente: casca + 2 texturas) para
  `Content/Prop/Kit_Tree_Alder` (mesmo caminho, referências intactas) e usado nas terras sombrias, na neve e, raro, na
  floresta (63.733 plantas). Evidência: `Docs/Evidencias/Mundo8k/amieiro_regioes.png`.

## Falta (nesta ordem)
1. Reconstruir as regiões e cidades no mapa novo (ruas, bairros, praças, mercados, tavernas, residências, interiores),
   com o espaço ×4 e densidade coerente — `construir_regiao.py`/`construir_cidade.py` lendo `Data/Mundo8k/layout.json`.
2. Vegetação e conteúdo (PCG: florestas, rochas, campos), pontos de interesse, dungeons, inimigos e recursos.
3. Pontes onde as estradas cruzam os rios; cachoeiras (malha/Niagara) nas quedas de `layout.json → rios → cachoeiras`.
4. NavMesh, HLOD, Data Layers, perfis Android; mapa mundial da interface (zoom, jogador, descoberta) a partir de
   `mapa_regioes.png` + `layout.json`.
5. Rocha nas encostas íngremes estica (usar mapeamento triplanar na camada Rocha).
