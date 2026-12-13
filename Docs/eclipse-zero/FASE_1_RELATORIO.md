# Fase 1 · Mundo expandido de ~30 km (relatório)

Pedido: `pedidos/2026-12-12-fase1-mundo20k.md`. Branch: `feature/eclipse-zero-expansao-mundo`.
Etiquetas como na Fase 0: `[VERIFICADO: fonte]`, `[NÃO VERIFICADO]`.

## 1. Resumo
- O jogo passa a abrir o **`L_Eclipse_Mundo_30k`**: 29.972 m de lado (898 km²), num terreno só
  `[VERIFICADO: Tools/Mundo/perfil_mundo.py → '30k']`.
  - Era o de 20 km (`L_Eclipse_Mundo_20k`). O usuário pediu 30 km depois que o de 20 km já estava criado.
  - O 20k fica salvo como reserva até o 30k ser testado.
- Escolha do usuário em 2026-12-12 (regra 11). O prompt fala em "4x a área"; esse tamanho foi decisão do usuário e
  fica registrado.
- Tudo é desligável por `bEnableWorldExpansion` (regra 15). Desligado, volta o `L_Eclipse_Mundo` de 2 km, sem apagar nada.
  Se o mapa expandido não existir, o jogo também volta ao clássico.
- **Estado (2026-12-12, 23:40):**
  - O código está compilado (22:33); o editor foi reaberto com a DLL nova.
  - O 20k está criado e salvo.
  - O 30k está criado e salvo (23:18), com HLOD (23:24) e o menu testado no jogo (23:28): novo jogo e Continuar OK.
  - Falta medir o FPS, numa vaga com o editor fechado.

## 2. Decisões (usuário, 2026-12-12)
| Pergunta | Resposta |
|---|---|
| Qual é o mapa "4x" (pergunta 17 da Fase 0) | Primeiro 20 km. Depois: "aumentar pra 30 km" → **30 km num terreno só** |
| O que fazer com o 20 km | Manter até o novo ficar pronto |
| O jogo passa a abrir o mapa grande? | Sim: novo jogo e "Continuar" |
| Onde fica o C++ novo | `Source/EclipseZero/WorldExpansion/` (módulo atual) |
| Passar na frente na fila do editor | Sim |
| Correção da compilação (colisão `RunesMat`/`RingMat`) | Renomear em `Combat/EZArcaneFx.cpp` (aqui) e `bUseUnity = false` (na sessão Kael): ficam as duas |

Por que um terreno só com quad de 4 m:
- Uma paisagem importa no máximo 8.161² amostras.
- 30 km com 3 m (o detalhe do 20k) dariam 10.000² e exigiriam 4 terrenos emendados.
- Com 4 m são 7.494². O relevo fica um pouco menos detalhado de perto.

Continuam em aberto da Fase 0: 14 (`Content/` no Git), 15 (Ilhas Celestes), 16 (nível 150) e 18 (nomes dos biomas).
Nenhuma delas bloqueia a Fase 1.

## 3. O que foi feito
**Código (C++), compilado em 2026-12-12 às 22:33** `[VERIFICADO: evidencias/FASE_1/build.txt, Result: Succeeded, 0 warnings C]`
- `Source/EclipseZero/WorldExpansion/EZWorldExpansionSettings.{h,cpp}` (novo): `UDeveloperSettings` com Config em
  `DefaultGame.ini`, editável em Project Settings → Game → "Eclipse Zero · Expansão do mundo". Campos:
  - `bEnableWorldExpansion`;
  - `ExpandedWorldMap` (30k);
  - `ClassicWorldMap`.
  `GetGameMapPackage()` volta ao clássico se a chave estiver desligada ou se o mapa não existir.
- `Source/EclipseZero/UI/EZMainMenuWidget.cpp`: `StartGame` abre `GetGameMapPackage()`. São 2 linhas e 1 include.
- `Source/EclipseZero/SaveSystem/EZSaveSubsystem.cpp` (`LoadIntoHero`):
  - save de outro mapa carrega progresso, inventário, relógio, portais e peças **sem** teleportar, e o herói fica no
    PlayerStart;
  - save sem mapa conta como do clássico (Config).
- `Config/DefaultGame.ini`: seção `[/Script/EclipseZero.EZWorldExpansionSettings]`.
- `Source/EclipseZero/EclipseZero.Build.cs`: `PrivateDependencyModuleNames.Add("DeveloperSettings")`.
  - O 1º build falhou no link (LNK2019 em `UDeveloperSettings`) e passou com essa linha.
  - O `bUseUnity = false` é da sessão Kael.
- `Source/EclipseZero/Combat/EZArcaneFx.cpp`: constantes renomeadas (`ArcaneRunesMat`/`ArcaneRingMat`), com
  autorização do usuário. Detalhe em `BUGS_E_SOLUCOES.md`, "2026-12-12 · compilação".

**Desvio da regra 5 ("nunca editando classes existentes"):**
- O menu e o save são classes existentes. A decisão do usuário (o jogo abre o mapa novo) passa pelo único ponto que
  abre o mapa.
- Por composição, seria preciso carregar o mapa duas vezes ou redirecionar o pacote globalmente, o que afetaria o editor.
- As edições são mínimas e ficam inertes com a chave desligada.

**Scripts**, todos com o perfil do mundo (`mundo=20k|30k`) e sem mudar o 8k:
- `Tools/Mundo/perfil_mundo.py`: perfil `30k` (59 × 127 × 4 m). Também tem `salvar_mapa()`, que salva só o mapa do
  perfil e o terreno e **nunca faz Save All** (pedido do coordenador da fila, porque o editor é compartilhado).
- `limpar_paisagens.py`, `agua_mundo8k.py` (o oceano cobre o mundo, com a borda + 600 m), `verificar_mundo8k.py`,
  `foto_mundo8k.py`, `criar_mundo8k.py`, `inicio_mundo8k.py`, `povoar_flora8k.py`, `povoar_fauna8k.py` e
  `Tools/Clima/regioes_clima.py`.
- `Tools/Mundo/fase1_mundo.sh` (novo): etapas `dados` (sem editor), `editor`, `hlod` e `build`.
  - `MUNDO=20k|30k`, com log por passo em `Docs/eclipse-zero/evidencias/FASE_1/<MUNDO>_*.txt`.
  - Para no primeiro erro e se a folga de memória (commit) cair abaixo de 6 GB.

**Mapa de 30 km (o do jogo), criado em 2026-12-12 de 22:34 a 23:18 e salvo `[VERIFICADO: evidencias/FASE_1/30k_*.txt]`**
| Passo | Resultado |
|---|---|
| Dados (sem editor) | relevo de 7.494², 6 camadas, ilha com 256 km² de terra, altitude de −52 a 710 m, 3.781 blocos de flora (21:55–22:00) |
| Relevo | `Paisagem_30k`, 900 proxies de streaming, material `M_Terreno_8k` (22:34–23:00) |
| Água | oceano, 3 rios (194, 82 e 97 pontos), lago gelado, 1 zona |
| Início | Carmesin (305,3; −1.730,2; 79,8 m) |
| Clima | 12 regiões |
| Flora | 3.781 blocos, **637.889 instâncias** (2,3× o 20k) |
| Fauna | **3.089 animais**: ovelha 977, galinha 699, cabra 531, cavalo 270, lobo 249, beagle 158, raposa 156, cão-da-neve 49 |
| Streaming | `RuntimePartitionLHGrid`, células de 252 m, alcance de 1.536 m |
| Verificação | 12 regiões no chão esperado, com 3 fora da tolerância (ver abaixo); 79 saltos > 6 m em 20 m em 1.524 amostras |
| Fotos | `Docs/Evidencias/Mundo30k/f1_{cima,obliqua,carmesin,velmora}.png` |

- **Fora da tolerância na verificação:** a altura medida no centro da região difere da média esperada.
  - Asterion: 202 m contra 278 m (montanha de gelo).
  - Seraph: 39 m contra 31 m (dunas).
  - Obsidiano: 106 m contra 96 m (terreno rochoso).
  - São as três regiões de relevo mais acidentado; a amostra de um ponto cai num vale ou numa duna. `[NÃO VERIFICADO no jogo]`
- **Fotos:**
  - Velmora mostra floresta densa.
  - Carmesin mostra campo aberto: o miolo das cidades fica sem plantas até a Fase 2.
  - A vista oblíqua ficou dentro da neblina, como no 8k (a câmera alta fica na camada de nuvens).
- **Memória:** foi preciso reiniciar o editor **3 vezes**, depois da água, da flora e da fauna. Cada passo pesado deixa
  20 GB ou mais reservados. O roteiro parou sozinho em cada vez (folga abaixo de 6 GB) e foi retomado com
  `DESDE=NN`, abrindo o mapa antes (`Tools/Mundo/abrir_mapa_perfil.py`).

**Mapa de 20 km (reserva), criado em 2026-12-12 de 17:05 a 17:27 e salvo `[VERIFICADO: evidencias/FASE_1/20k_editor_*.txt]`**
| Passo | Resultado |
|---|---|
| Relevo | `Paisagem_20k`, 676 proxies de streaming, material `M_Terreno_8k` |
| Água | oceano, 3 rios (129, 55 e 64 pontos), lago gelado, 1 zona |
| Início | Carmesin (302,8; −1.143,7; 76,6 m) |
| Clima | 12 regiões (`EZWeatherRegion`) |
| Flora | 1.758 blocos, 278.624 instâncias |
| Fauna | 1.468 animais (ovelha 412, galinha 499, cabra 143, cavalo 129, beagle 103, raposa 94, lobo 68, cão-da-neve 20) |
| Streaming | `RuntimePartitionLHGrid`, células de 252 m, alcance de 1.536 m |
| Disco | `L_Eclipse_Mundo_20k.umap` e 3.996 atores externos, 0,6 GB |

- Verificação e fotos do 20k não rodaram: o editor não respondeu a tempo às 17:27, porque estava ocupado.
  O roteiro agora espera até 2 min.
- Memória: durante a criação, o editor chegou a 18,9 GB de RAM. Depois disso ficou com **54,5 GB reservados**
  (commit) e o Windows com 0,6 GB de folga.
  - O Prédios HD, que usa o editor agora, foi avisado para reiniciá-lo antes de importar.
  - O 30k (2,3× a área) precisa de um editor recém-aberto.

## 4. O que falta (nesta ordem)
1. ~~Dados~~ (22:00), ~~compilar~~ (22:33), ~~criar o 30k~~ (23:18), ~~HLOD~~ (23:24) e ~~N1 no menu~~ (23:28).
   O editor foi devolvido às 23:25 ("ok céu").
2. N2 (FPS) numa vaga com o editor fechado (seção 5), comparando com o clássico.
3. Fazer o commit dos arquivos desta fase no `feature/eclipse-zero-expansao-mundo` e pausar para a aprovação da
   Fase 2.

## 5. Medições
**N1: menu de verdade no jogo standalone** (`UnrealEditor -game`, sem o editor), 2026-12-12 às 23:27, com
`Docs/eclipse-zero/evidencias/FASE_1/medir_fase1.sh menu` `[VERIFICADO: evidencias/FASE_1/medir_menu_*.txt e fase1_menu_*.log]`
| Teste | Resultado |
|---|---|
| Novo jogo (`-EZHero=kael`) | OK: o menu abre o `L_Eclipse_Mundo_30k` em **24,8 s**; o mundo está pronto 40 s depois de abrir o jogo (menu incluído). Foto: `medir_menu_novo.png` (Kael nível 1 no mundo) |
| Continuar (`-EZContinue`) | OK: carrega o save de 11-29 (feito no `L_Eclipse_Mundo`) no 30k em 23,5 s, **sem teleportar**: "Salvamento do mapa L_Eclipse_Mundo carregado em L_Eclipse_Mundo_30k: posição mantida no início." |
| Saves | Intactos (11-29 01:03); cópia em `Saved/Backups/saves_fase1`. Sem `-EZAutoTest`. |

Avisos e erros do log do jogo, nenhum causado pela Fase 1:
- **128 erros `LogPython`:** o `init_unreal.py` do plugin experimental StateTreeToolset da engine falha no modo `-game`.
- **5 avisos de herói não encontrado** (`DA_Hero_Guerreiro`, `Mago`, `Assassina`, `Patrulheira`, `Guardiao`): são os
  heróis de classe da sessão Carmesim, que ainda não foram criados.
- **Avisos de classes só do editor** (`HLODBuilderInstancingSettings`, `WaterBrushManager`): normais no `-game` sem
  cozinhar o conteúdo.
- **Aviso da água:** a malha do oceano passa do limite de ladrilhos de 1.024 da plataforma. É o mesmo aviso do HLOD;
  vale medir o custo da água no N2.

**N2: FPS** `[NÃO VERIFICADO]`: as 3 medições (30k em Carmesin, 30k em Velmora e o clássico) foram **abortadas** com
menos de 1,5 GB de RAM física livre.
- O jogo no 30k passa de ~11 GB, e o editor compartilhado ficou aberto (12,7 GB, em uso pela sessão do céu).
- Juntos, não cabem nos 32 GB.
- Agora o roteiro exige 12 GB livres para começar.
- Falta uma vaga de ~20 min com o editor fechado, pedida ao coordenador da fila. Comandos:
  - `bash Docs/eclipse-zero/evidencias/FASE_1/medir_fase1.sh fps fps30k_carmesin /Game/EclipseZero/Maps/L_Eclipse_Mundo_30k ""`
  - `bash Docs/eclipse-zero/evidencias/FASE_1/medir_fase1.sh fps fps30k_velmora /Game/EclipseZero/Maps/L_Eclipse_Mundo_30k ",ez.IrPara -447720 334080"`
  - `bash Docs/eclipse-zero/evidencias/FASE_1/medir_fase1.sh fps fps_classico /Game/EclipseZero/Maps/L_Eclipse_Mundo ""`

**HLOD do 30k** `[VERIFICADO: evidencias/FASE_1/30k_hlod.txt]`: 283 atores, 0 erros, 9 avisos, 4 min 50 s; pico de 10 GB
de RAM. Os 30k ocupam 958 MB em `__ExternalActors__` (8.083 arquivos).

## 6. Riscos
| Risco | Mitigação |
|---|---|
| O mapa grande ainda não tem as cidades (Aurora, Velmora jogáveis); elas são a Fase 2 | Decisão do usuário. Com a chave desligada, volta o clássico. |
| Memória no editor: o 30k tem 637.889 plantas e 3.089 animais, e os scripts deixam 20+ GB reservados por passo | Aconteceu: 3 reinícios. O roteiro para com menos de 6 GB de folga e retoma com `DESDE=NN`. |
| Memória no jogo: o `-game` no 30k passa de ~11 GB; com o editor aberto, não cabe em 32 GB | Medir o FPS com o editor fechado. No build empacotado (cozido) deve ser menor; medir na Fase de otimização. |
| Disco: 35 GB livres (23:24) | O 30k ocupa ~1 GB (958 MB de atores externos). O 20k pode ser apagado depois que o 30k for aprovado (0,6 GB). |
| Densidade igual à do 8k: no 8k, o alcance de 1,5 km dobrou a game thread por causa da fauna | A fauna tem simulação por distância (BUGS 2026-11-27). Medir no N2. |
| Água: a malha do oceano passa do limite de 1.024 ladrilhos da plataforma (aviso `LogWater`) | Medir no N2; se pesar, aumentar o tamanho do ladrilho da WaterZone ou reduzir a área do oceano. |
| `Retorno à Aurora` (T) no mundo novo: não há portal da Aurora | O jogo já trata: "O portal da Aurora não está neste mundo" `[VERIFICADO: EZTravelSubsystem.cpp:215]`. |

## 7. Reverter
- `bEnableWorldExpansion=False` em `Config/DefaultGame.ini`, ou em Project Settings: o jogo volta ao `L_Eclipse_Mundo`.
- Os mapas novos não alteram nenhum outro mapa. O 2 km e o 8k ficam intactos.
