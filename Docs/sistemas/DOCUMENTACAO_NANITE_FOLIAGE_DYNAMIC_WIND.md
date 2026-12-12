# Nanite Foliage + Dynamic Wind — Eclipse Zero (UE 5.8.4)

Pedido P-35 (tarefa T-058) e árvores realistas P-24/P-25/P-26 (T-051). Criado em 2026-11-27. Tudo abaixo foi
verificado na instalação 5.8.4 (código-fonte da engine e do plugin) e testado no jogo. Nada da 5.9 foi presumido.

## 1. Auditoria na 5.8.4 instalada
| Recurso | Onde está | Estado na 5.8.4 | No projeto |
|---|---|---|---|
| Nanite Foliage (folhas voxelizadas, `NaniteShapePreservation::Voxelize`) | engine: cvar `r.Nanite.Foliage` (`NaniteResources.cpp`, somente leitura, **0 por padrão**) | experimental | **ligado** (`DefaultEngine.ini`) |
| Voxels Nanite sem Foliage | `r.Nanite.AllowVoxels` (0) | experimental | desligado (o Foliage já liga os voxels: `NaniteVoxelsSupported`) |
| Nanite Assemblies | `r.Nanite.AllowAssemblies` / Foliage | experimental | ligado junto com o Foliage; nenhum asset de Assembly ainda |
| Nanite Skinning (malhas com esqueleto em Nanite) | engine | disponível | usado pelas Megaplants (Nanite ligado nas malhas) |
| Procedural Vegetation Editor (PVE) | plugin `Experimental/ProceduralVegetationEditor` | experimental | **ligado** no `.uproject`; Megaplants vêm dele |
| Dynamic Wind | plugin `Experimental/DynamicWind` | experimental | **ligado** no `.uproject`; módulo `DynamicWind` no `Build.cs` |
| Instanced Skinned Mesh | `UInstancedSkinnedMeshComponent` (engine) | disponível | usado pelo espalhador (`AEZVegetationScatter`) |
| PCG | plugin PCG | ligado por padrão | ainda não usado na flora (espalhador próprio) |
| WPO / SimpleGrassWind | materiais | disponível | arbustos GV/Mobile44 têm vento próprio no material; alternativa ao Dynamic Wind não foi necessária |
| NaniteAssemblyEditorUtils, PCGBiomeCore | plugins experimentais | — | desligados |

## 2. Como as folhas aparecem (Nanite Foliage)
- As Megaplants (amieiro-negro, aveleira, cipreste) usam `shape_preservation = VOXELIZE`. Sem `r.Nanite.Foliage=1`
  só o tronco aparece. Ligado em `[/Script/Engine.RendererSettings]` (backup
  `Saved/DefaultEngine.ini.bak_antes_nanite_foliage`); exige reiniciar o editor e reconstruir as malhas Nanite.
- Evidência: `Docs/Evidencias/Mundo8k/megaplant_sem_nanite_foliage.png` → `megaplant_com_nanite_foliage.png`;
  no jogo: `floresta_realista_3_pie_folhas.png`.
- Ciprestes F e G do pacote **não têm folhagem** (são ciprestes secos): usados só como acento na neve.

## 3. Vento (Dynamic Wind)
- O plugin cria sozinho o `UDynamicWindSubsystem` (cvar `DynamicWind.Enable`, padrão 1) e um provedor de
  transformação na GPU que move os ossos das malhas que têm `DynamicWindSkeletalData` (as Megaplants já trazem os
  grupos de simulação: tronco, galhos grossos/finos, folhas).
- **Requisito não óbvio:** o `UInstancedSkinnedMeshComponent` precisa apontar para um `UDynamicWindData`
  (`SetTransformProvider`). Sem isso o vento não age (testado: calmaria e vento forte davam a mesma imagem).
  Asset criado: `/Game/EclipseZero/Mundo/Vegetacao/DA_VentoDinamico` (`Tools/Mundo/criar_vento_dinamico.py`).
  `AEZVegetationScatter::WindProvider` aponta para ele por padrão; é aplicado ao criar e no `BeginPlay`.
- **Vento do jogo:** `UEZWindSubsystem` (`Source/EclipseZero/WorldSystem/EZWindSubsystem.*`): intensidade base com
  transição suave, velocidade, direção, rajadas (duas senoides fora de fase + ruído), envia ao plugin a cada 0,1 s
  (`UpdateWindParameters`, chamado por reflexão porque o header do plugin depende de arquivos internos).
  API para o clima (T-070): `SetBaseWind(intensidade, velocidade, direção°, segundos)`, `SetGusts(força, período)`.
  Comando de teste: `ez.Vento <intensidade 0–5> [velocidade] [direção°] [rajadas 0–1]`.
- Teste (duas fotos da mesma câmera com 1 s de intervalo, `Tools/Testes/diferenca_png.py`, copas):
  | Estado | Pixels que mudaram | Diferença média |
  |---|---|---|
  | calmaria (`ez.Vento 0`) | 11,6–12,8 % (ruído da imagem) | 6,9–7,6 |
  | brisa (`ez.Vento 1 15 35 0.35`) | 38,5–41,1 % | 24,7–26,4 |
  | tempestade (`ez.Vento 3 40 35 0.6`) | 33,9 % (a métrica satura; a curvatura é maior) | 21,6 |
  Quadros de vento forte: `Docs/Evidencias/Mundo8k/vento_forte_quadro_a.png` / `_b.png`.

## 4. Desempenho (RTX 5070, 1440p, jogo fora do editor, CsvProfiler)
| Local | GPU (mediana / p95) | Game thread | Quadro | RAM |
|---|---|---|---|---|
| Início (campo, Velmora) — antes, kit low-poly (23/11) | 5,68 ms | — | 16,7 ms | — |
| Início (campo) — vegetação realista | 7,25 / 7,78 ms | 7,6 ms | 16,67 ms (60 fps) | 6,0 GB |
| **Floresta densa** — vegetação realista | **9,87 / 10,53 ms** | 11,3 ms | **16,67 ms (60 fps)** | 6,2 GB |
- CSVs: `Saved/Profiling/CSV/Profile(20261127_174115).csv` (início) e `Profile(20261127_175122).csv` (floresta;
  `ez.IrPara -112000 -35200 30` no `-ExecCmds`). Resumo: `python -I Tools/Testes/resumir_bench.py <csv>`.
- O quadro fica preso em 60 fps mesmo com `t.MaxFPS 0, r.VSync 0` (limite do projeto); a GPU tem folga (~100 fps).
- No PIE do editor (~3792×2200) a floresta deu GPU 26,9 ms: não usar o PIE para medir.

## 5. O que falta (checklist `Docs/Tarefas/CHECKLIST_DETALHADO.md`, bloco Nanite Foliage + Dynamic Wind)
- Nanite Assemblies (nenhuma árvore montada por Assembly ainda).
- Protótipos pedidos: carvalho de alta qualidade, pinheiro, folha larga e **árvore mágica** (não há árvore mágica
  nos pacotes; precisa ser feita).
- Testes perto/média/longe por espécie e durante tempestade com chuva (depende do clima, T-070).
- Ligar o `UEZWindSubsystem` à grama e aos arbustos com WPO (parâmetro global de material) — hoje só as Megaplants
  seguem o vento do jogo.
- Níveis Baixo/Médio/Alto/Ultra (T-060): densidade, distância e se o vento roda em árvores pequenas na tela.
