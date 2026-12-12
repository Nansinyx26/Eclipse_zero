# Mundo, regiões, zonas e cidades

## Fonte (lida do jogo original rodando: `Data/WebExport/runtime/`)
- `WORLD_REGIONS` (11), `WORLD_FAIXAS` (4), `WORLD_ZONES` (141, inclusive as geradas por `regioes.js`/`expansao.js`).
- `ESTRUTURAS_ZONAS` (64 zonas com `[id, x, y, giro, escala, beira]`) e `ESTRUTURAS_INDICE` (115 estruturas, medidas reais).
- `CIDADE` (Aurora: prédios, moradores, bancas), `WORLD_MASMORRAS` (11), `WORLD_TESOUROS` (16), `WORLD_START = mercado`.
- Escala: `TILE = 56` unidades = **1,65 m**; 34 unidades = 1 m. Zona = `tiles × TILE` de lado.

## Regiões
| Região | Nome | Níveis | Zonas | Maior zona | Temas | Hub | Chefe |
|---|---|---|---|---|---|---|---|
| carmesin | Ruínas de Carmesin | 1–10 | 13 | 79 m | carmesin, túneis, aurora | mercado | Guardião Carmesim |
| velmora | Floresta de Velmora | 8–16 | 28 | 105 m | floresta, catedral | velmora_clareira | Guardiã das Raízes |
| nexus | Nexus | 10–20 | 15 | 46 m | metrópole, laboratório, torre, interiores | nexus_portao | Arauto de Nexus |
| lagoa | Lagoa Cristalina | 12–22 | 9 | 82 m | lagoa, túneis | lagoa_cais | Sentinela do Abismo |
| seraph | Deserto de Seraph | 14–24 | 9 | 82 m | deserto, catedral | seraph_oasis | Faraó de Sucata |
| asterion | Montanhas de Asterion | 18–28 | 9 | 82 m | neve, túneis | asterion_acampamento | Titã do Pico |
| obsidiano | Cratera de Obsidiano | 25–40 | 9 | 82 m | vulcão, laboratório | obsidiano_posto | Núcleo de Obsidiana |
| metropole | Metrópole Tecnológica | 25–50 | 13 | 40 m | metrópole, torre, refúgio, neon | metro_centro | Supervisor Ômega |
| cidademorta | Cidade Morta | 26–40 | 12 | 82 m | abandonada, laboratório | cm_barricada | Paciente Zero |
| ruinas | Cidade das Ruínas Carmesins | 50–75 | 12 | 40 m | carmim, catedral | rc_cidadela | Rei Carmesim |
| nexuszero | Nexus Zero | 75–100 | 12 | 40 m | nulo, metrópole, torre | nz_santuario | NEXUS ZERO |

Faixas: **inicial** (Refúgio da Aurora; carmesin, velmora, nexus, lagoa, seraph, asterion) · **metrópole**
(obsidiano, metropole, cidademorta) · **ruínas** (ruinas) · **nexuszero** (nexuszero).

## Como será reconstruído (decisões)
1. **Um único mundo aberto** `L_Eclipse_Mundo` com World Partition, Data Layers por faixa e HLOD. Nada de salas:
   as zonas de uma região ficam lado a lado na grade `(r, c)` do original. As regiões ficam nas posições do
   mapa-múndi (`at`, `r`), ligadas por estradas e terreno de transição (conteúdo novo, marcado como tal).
2. **Terreno:** Landscape com material por tema (texturas HD do original: `assets/tex_hd/`). Relevo gerado a partir
   de `js/mundo/relevo.js` e importado como heightmap (`LandscapeImportHeightmapFromRenderTarget`).
3. **Conteúdo de cada zona gerado pelos dados:**
   - Estruturas: GLB original, escala real pelo índice.
   - Acampamentos: `camps` → pontos de surgimento de inimigos.
   - Baús, terminais com as falas, NPCs.
   - O script de construção fica em `Tools/Mundo/` e é idempotente.
4. **Cidades:** Aurora primeiro (prédios, moradores com rotina, bancas, forja, laboratório...), com interiores
   exploráveis onde o original os tem, ou onde o adendo pede (taverna, lojas).
5. **Masmorras** como níveis à parte, com portal (permitido pelo adendo para áreas especiais).
6. **Mapa mundial** (UMG) desenhado a partir de `WORLD_REGIONS`, com descoberta e viagem.

## Situação (2026-11-20)
- `L_Eclipse_Mundo` criado do template Open World (World Partition + Landscape).
- **Velmora:** 25 zonas em células de 105 m e 140 estruturas originais (44 modelos em `Buildings/Estruturas/<id>`,
  escala real pelo índice). 252 Lobos de Raiz nos acampamentos (o rastejador vira Lobo de Raiz em Velmora). Início na
  Clareira. Verificado no PIE.
- **Falta em Velmora:**
  - Material e relevo do terreno.
  - A mata (kit de natureza do original, `js/mundo/natureza3d.js`) e a vegetação (`Composição_de_Plantas`).
  - Rios, lago e cachoeira (zona `velmora_lago`).
  - NPCs (Mercador, Guarda-Floresta, Bento…) com diálogos e rotas.
  - Baús, terminais, Esporos e Caçadores.
  - Conferir a direção do giro das estruturas contra o original.

- **Aurora** (sessão 7): praça, Bairro da Muralha e 5 interiores no vale ao norte de Velmora (lugar provisório);
  início do jogo na praça. Ver `CIDADE_AURORA.md`.

## Ordem de construção
Zona `mercado` e cidade Aurora (início do jogo) → região Carmesin inteira → Velmora → demais da faixa inicial →
faixas altas. Cada região só é marcada ✅ na `Docs/PARIDADE.md` depois de atravessada no PIE.
