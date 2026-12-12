# Relatório de importação de animações (2026-11-22)

## Pacote de 573 animações (Epic Skeleton, ossos weapon_r e sword_holder)
**Não encontrado neste computador.** Busca em Downloads, Desktop, Documentos, `C:/EclipseZero`, discos D:/E: e no cache do
Epic/Fab (`C:/ProgramData/Epic/EpicGamesLauncher/VaultCache`), e no índice local da biblioteca Fab
(`FabLibrary/listings_v1.db`): a biblioteca tem City Sample, Good SKY, dois grooms MetaHuman e "Paragon animations
retargeted to Manny" — nenhum pacote de 573 animações. Nada foi inventado; o inventário pedido (570 vs 573) fica para
quando o pacote estiver no disco (adicionar pelo editor: Window → Fab → My Library → Add to Project / Download).

## Paragon animations retargeted to Manny (Fab, na biblioteca do usuário) — importado em parte
Origem (só leitura): `VaultCache/FabLibrary/Paragon_animations_retargeted_to_Manny-e6de87b1/fbx/` (FBX, 10,6 GB,
32 heróis, 5.387 arquivos; esqueleto do manequim UE5). Ferramenta: `Tools/Animacao/importar_paragon.py` (FBX → esqueleto
`SK_Mannequin`, importador FBX clássico; IK Retargeter `RTG_Mannequin_Kael` → `kael_rig`).

| Herói | Importadas e redirecionadas | Conteúdo |
|---|---|---|
| Kwang (espada, raio azul) | 38 | combo A–D + recuperações, ataque aéreo, habilidades Q/R/RMB, cast, reações 4 direções, empurrões, atordoamento, idle, morte, corrida 4 direções + início/parada, sprint, pulo (início/ápice/aterrissagem/recuperação), giros 90°/180° |
| Greystone (espadão) | 29 | ataques A–D rápidos/médios/lentos + recuperações, RMB (investida), deflexão (parry), habilidades E/Q/R/Ultimate, ataque no pulo, reações, morte, atordoamento |

Destino: `/Game/EclipseZero/Animations/Paragon/<Herói>/Manny/` (originais no manequim) e `.../<Herói>/Kael/` (no Kael).
Manifesto com o movimento medido de cada uma: `Docs/sistemas/ANIMATION_MANIFEST.csv` (`Tools/Animacao/analisar_anims.py`:
duração, trajetória da mão direita, giro do quadril, deslocamento → root motion ou no lugar). 63 de 67 ficam no lugar;
deslocam: `Attack_RMB` (investida), as duas mortes.
