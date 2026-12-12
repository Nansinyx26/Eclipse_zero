# Pacotes do Fab no projeto (inventário 2026-11-23)

Todos os pacotes do cache do launcher (`C:/ProgramData/Epic/EpicGamesLauncher/VaultCache/`) já estão em `Content/`
(adicionados pelo usuário). Uso: vegetação e grama primeiro (pedido do usuário), seguindo os Docs 01/02.

## Vegetação e ambiente (prioridade)
| Pasta | Conteúdo | Uso previsto |
|---|---|---|
| `Scene_QuarrySlate` (2,7 GB) | 20 `FT_Qua_Lim_Grass_Thatching_*` (grama realista, FoliageType + malha), rochas cluster/ledge/S/M/L, manchas de cascalho, lama seca, trilhas de terra, estrada em spline | grama de campo, rochas, cascalho, trilhas |
| `GV_FreeShrubsPack` (1,4 GB) | arbustos `GV_Vol7_Shrub_*` (malhas estáticas, LODs), `BP_GV_GlobalFoliageActor` (vento) | arbustos com vento |
| `Megaplant_Library` (895 MB) | árvores PVE da 5.8: Black Alder, Common Hazel, Japanese Cypress (variantes A–G, **SkeletalMesh** com vento dinâmico) + arbusto Greasewood + galhos estáticos | árvores de primeiro plano (testar custo: malha com esqueleto) |
| `Iceland_Environment` (1,2 GB) | 14 malhas de montanha (`SM_Mountain_*`, `SM_Iceland_*`), 5 `LandscapeGrassType`, material com RVT | silhuetas de montanha no horizonte, frio |
| `FC_Coastal_Landscape` (1,9 GB) | material de paisagem costeiro, 8 LayerInfo, `SM_SeaPlane` | praias e litoral |
| `Mobile_Trees_44` (20 MB) | 10 árvores estáticas leves | árvores de média distância |
| `OvergrownFactoryENV` | fábrica pós-apocalíptica (130 malhas) + 13 folhagens (grama, hera, carvalho, plantas) | cidade abandonada, ruínas |
| `StyleHex_Studio` | 29 plantas, flores e gramas **estilizadas** | flores (com parcimônia: destoa do realista) |
| `Particles_Wind_Control_System` | sistema de partículas de vento | folhas/poeira ao vento |
| `GoodSkyV3` | céu e nuvens | céu por região |
| `Prop/Kit_Tree_Alder` (City Sample) | 2 amieiros sem folhas | terras sombrias, neve |

## Personagens, cidade e efeitos
| Pasta | Conteúdo |
|---|---|
| `CyberGirl`, `RoninGirl`, `Medieval_Assassin_Girl`, `WastelandWarrior`, `Elves_Wizard`, `Rohan_Pack` | personagens (candidatos a NPCs femininas/masculinas, cyberpunk e cidades) |
| `Grooms` (MetaHuman Groom Houdini 5.8) | cabelos MetaHuman |
| `SoulCity` (978 assets) | cidade (candidata a bairros/cyberpunk) |
| `RustyCarsFree` | carros enferrujados (cidade abandonada) |
| `A_Surface_Footstep` (Niagara) | pegadas/poeira por superfície |
| `_SplineVFX` | efeitos em spline (raio do Kael em uso) |
| `Free_Idle_Animation_Pack_anim` | poses paradas por profissão (NPCs) |
| `Fab/MetaHuman_Broccoli_Fade_2` | cabelo do Kael |

Estado de uso de cada pacote: `ESTADO_ATUAL.md`.

## 2026-12-11 — Fab pelo editor (FabToolset) e materiais de paisagem
- **Acesso:** o plugin Fab da engine (0.0.24) expõe no Unreal MCP o toolset `FabToolset.FabToolset`, com estas ferramentas:
  - `SearchFabListings` funciona sem login;
  - `SearchFabMyLibrary` e `InstallFabListing` **exigem login** (`FabSignIn` abre o portal da Epic no navegador).
  - Sem login, o `LogFab` mostra `EOS_InvalidAuth` e `EOS_Auth_ExchangeCodeNotFound`.
  - O banco local `VaultCache/FabLibrary/listings_v1.db` não existe mais.
- **Advanced Landscape Auto Material** (yann le coroller, grátis, https://www.fab.com/listings/707fc1df-bbb8-4edc-8c40-9b3f9be356bd):
  - **já está em `Content/Advanced_Auto_Material`** (1,2 GB, 222 assets);
  - mestre `MM_Adv_MM_Landscape_30`; instâncias `MI_Adv_MM_Landscape_25_Mountain_Snow_adv`, `_28_Desert_Tutorial` e
    `_28_Island_MultiGrass`;
  - 9 LayerInfo, 12 LandscapeGrassType, 5 grafos PCG, triplanar de penhasco, água, 3 mapas de exemplo.
  - **Nenhum mapa do jogo o usa.**
  - O terreno do `L_Eclipse_Mundo` usa o `M_Terreno_Floresta`, que tem a grama 3D (`LandscapeGrassOutput` +
    `T_EZ_MascaraGrama`) e o clima (`EZ_Clima_*`). Trocar o material direto apagaria a grama e o clima.
  - Plano: copiar o mestre para `/Game/EclipseZero/Mundo/Terreno/`, enxertar a grama e o clima (como
    `Tools/Clima/clima_terreno.py`), aplicar com script de `voltar` e fotos antes/depois.
- **MW Landscape Auto Material** (MAWI United, grátis, UE 5.2–5.9,
  https://www.fab.com/listings/6602874e-ef24-48c9-9055-a7ac07384696): ainda não instalado (falta o login).
- **Megascans:** vendedor "Quixel Megascans" (`sellerId o-cbf5bbfdb340d6a839b5520cb31328`). Para listar o que o usuário
  tem: `SearchFabMyLibrary` com `sellers` = esse id e `listingTypes` = `material`.
  - Orçamento: o disco C tem 91 GB livres e o `Content/` já ocupa 59 GB. A biblioteca inteira não cabe.
  - Baixar por bioma, em 2K (decisão de 2026-12-05: cenário 1024/2048).
- Ferramentas (só leitura): `Tools/Fab/analisar_auto_material.py` (grafo, camadas, grama e parâmetros dos materiais de
  paisagem) e `Tools/Fab/checar_pacote.py <pasta>`.
  - As duas falham com o PIE rodando: o EditorAssetLibrary recusa com "The Editor is currently in a play mode".
