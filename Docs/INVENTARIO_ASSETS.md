# Inventário dos assets do jogo original

- **Planilha completa (uma linha por arquivo):** `Docs/Inventario/inventario_assets.csv` (abre no Excel).
  Colunas: categoria, destino na Unreal, nome, caminho, formato, tamanho, situação, importação; e, para cada GLB,
  malhas, triângulos, esqueleto (skins e juntas), animações (com nomes), materiais, imagens, extensões e gerador.
- **Totais por categoria:** `Docs/Inventario/inventario_resumo.json`.
- **Gerar de novo:** `python -I Tools/Inventario/inventario_assets.py C:\EclipseZero\EclipseZero_Original\game_ruinas_de_carmesin Docs/Inventario`
  (só lê o original e lê apenas o cabeçalho dos GLB).
- **Situação de importação:** `pendente` em todos os arquivos até serem importados. O que já foi importado está
  listado abaixo e em `ESTADO_ATUAL.md`.

## Resumo (clone completo, 0 arquivos LFS ausentes)
**3.273 arquivos de recurso, sendo 832 GLB.**

### Modelos
| Categoria | GLB | Tamanho | Esqueleto | Animação | Destino em `Content/EclipseZero/` |
|---|---|---|---|---|---|
| Heróis (`assets/modelos/*.glb`) | 5 | 59 MB | 0 | 0 | Characters/Heroes/<Herói>/Mesh |
| Armaduras de herói (`modelos/armaduras/<herói>/<herói>_nN.glb`) | 36 | 504 MB | 0 | 0 | Armors/Heroes |
| Armaduras extras | 32 | 35 MB | 0 | 0 | Armors/Extras |
| Armas (`assets/armas/`) | 11 | 142 MB | 0 | 0 | Weapons/<Herói> |
| Inimigos (lobos e outros) | 14 | 436 MB | 3 | 3 | Characters/Enemies |
| Criaturas (domésticos, montarias, pets, selvagens) | 36 | 540 MB | 25 | 24 | Characters/Creatures |
| Criaturas protótipo | 7 | 32 MB | 7 | 7 | Characters/Creatures/Prototypes |
| NPCs | 8 | 107 MB | 0 | 0 | NPCs |
| GM (Guardião do Mundo + armas dele) | 5 | 214 MB | 2 | 2 | a classificar |
| Construções (superfície, subsolo, arquitetura) | 348 | 1,87 GB | 0 | 0 | Buildings |
| Vegetação | 22 | 426 MB | 0 | 0 | Environments/Nature |
| Cenário e utensílios | 16 | 5 MB | 0 | 0 | Environments/Props |
| Baús | 5 | 124 MB | 0 | 0 | Environments/Props/Chests |
| Criação de personagem (corpos, rostos, armaduras do Iniciado) | 227 | 3,24 GB | 0 | 0 | Characters/Creator |
| Cabelos | 12 | 1,25 GB | 0 | 0 | Characters/Creator/Hair |
| Extra / retopologia (derivados) | 46 | 1,74 GB | 0 | 0 | não importar (ver o original) |

Compressão Draco: 51 construções, 103 peças da criação e 6 NPCs (o Interchange da 5.8 tem suporte).

### Imagens, áudio e outros
| Categoria | Arquivos | Tamanho | Destino |
|---|---|---|---|
| Texturas HD (`assets/tex_hd`) | 315 | 252 MB | Textures |
| Interface, retratos, seleção, história | 72 | 19 MB | UI |
| Miniaturas e prévias (armas, armaduras, construções, criação) | ~600 | ~80 MB | UI/Previews |
| Música | 16 | 45 MB | Audio/Music |
| Efeitos sonoros | 74 | 1,5 MB | Audio/SFX |
| Dublagem (NPCs e heróis) | 1.211 | 66 MB | Audio/VO |
| Arquivos .blend (fontes de modelagem) | 24 | ~430 MB | não importar (fonte do Blender) |

## Importados até agora
| Data | Original | Destino | Observação |
|---|---|---|---|
| 2026-11-20 | `assets/modelos/{kael_meshy,lyra,drakos,sera,orion}.glb` | `Characters/Heroes/<Herói>/Mesh/` | StaticMesh sem esqueleto; giro -90° na ficha |
| 2026-11-20 | `assets/armas/eclipse/` (8 GLB das armas do `weapons.js`) | `Weapons/<Herói>/` | StaticMesh |
| 2026-11-20 | `Edifício_Cyberpunk.glb` (alto detalhe) | `Buildings/Cyberpunk/Edificio_Cyberpunk/` | escala real ×9,775 (18 m) no mapa |

Scripts: `Tools/Import/importar_herois.py`, `Tools/Import/criar_mapa_prototipo.py`.
