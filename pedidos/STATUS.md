# STATUS dos pedidos

Regras: `pedidos/REGRAS_PEDIDOS.md`. Pedidos anteriores a 2026-12-11 estão em `ESTADO_ATUAL.md` e `Docs/Tarefas/TAREFAS_MESTRE.md`.

| Pedido | Item | Status | Está no jogo? | Como conferir |
|---|---|---|---|---|
| 2026-12-11-fab-megascans-e-fase0.md | 1 Baixar superfícies Megascans da biblioteca Fab | CONCLUÍDO: 21 de 21 em 2K, salvas em disco em 2026-12-12 (64 texturas + 8 materiais, 547 MB em `Content/Fab/Megascans`), limite 1024 aplicado; 13 superfícies vieram sem material (só texturas) | Ainda não (ligação ao jogo é o item 4) | `python -I Tools/UnrealRemote/ez_remote.py Tools/Fab/megascans_pos_importacao.py verificar` |
| 2026-12-11-fab-megascans-e-fase0.md | 2 Análise da biblioteca Fab (o que serve ao jogo) | PARCIAL (Megascans listados e baixados; outros tipos da biblioteca ainda não listados) | Não se aplica | `Docs/sistemas/PACOTES_FAB.md` |
| 2026-12-11-fab-megascans-e-fase0.md | 3a MW Landscape Auto Material | CONCLUÍDO (já estava em `Content/MWLandscapeAutoMaterial` desde 2026-12-11 16:53; não reinstalado) | Não (nenhum mapa do jogo usa) | `Content/MWLandscapeAutoMaterial/Maps` |
| 2026-12-11-fab-megascans-e-fase0.md | 3b Advanced Landscape Auto Material no terreno | PENDENTE (já no projeto; editor em PIE de outras sessões) | Não | Terreno do `L_Eclipse_Mundo` |
| 2026-12-11-fab-megascans-e-fase0.md | 4 Texturas ligadas ao jogo | PENDENTE | Não | PIE no `L_Eclipse_Mundo` |
| 2026-12-11-fab-megascans-e-fase0.md | 5 Fase 0: relatório de auditoria | CONCLUÍDO, exceto o FPS do baseline (sem branch nem commit: o projeto não é repositório Git; baseline de log e memória medido em 2026-12-11 21:46–21:54; FPS e regressão 13.5 esperando o editor livre) | Não se aplica | `docs/eclipse-zero/FASE_0_RELATORIO.md` seção 5 e `docs/eclipse-zero/evidencias/FASE_0/` |
| 2026-12-12 (mensagem do usuário) | Repositório GitHub `Nansinyx26/Eclipse_zero` | CONCLUÍDO: Git local com LFS; `main` (base) e `feature/eclipse-zero-expansao-mundo` (Fase 0) enviados ao GitHub em 2026-12-12 (1.695 arquivos LFS conferidos); `Content/` fora (repositório público) | Não se aplica | `git ls-remote origin` |
| 2026-12-12-fase1-mundo20k.md | 1 Chave `bEnableWorldExpansion` e mapa do jogo (agora o 30k) | CONCLUÍDO: compilado (22:33); menu → novo jogo abre o 30k no jogo standalone (23:27) | Sim | `Source/EclipseZero/WorldExpansion/`, `evidencias/FASE_1/medir_menu_novo.txt` |
| 2026-12-12-fase1-mundo20k.md | 2 Save de outro mapa sem teleporte inválido | CONCLUÍDO: o Continuar carrega o save do clássico no 30k sem teleportar (23:28) | Sim | `EZSaveSubsystem.cpp`, `evidencias/FASE_1/medir_menu_continuar.txt` |
| 2026-12-12-fase1-mundo20k.md | 3 Criar o mundo expandido (relevo, água, início, clima, flora, fauna) | CONCLUÍDO: `L_Eclipse_Mundo_30k` (900 proxies, 637.889 plantas, 3.089 animais), 2026-12-12 23:18; o 20k fica de reserva | Sim | `MUNDO=30k bash Tools/Mundo/fase1_mundo.sh`, `evidencias/FASE_1/30k_*` |
| 2026-12-12-fase1-mundo20k.md | 4 Streaming e HLOD | CONCLUÍDO: streaming 252 m / 1.536 m; HLOD com 283 atores, 0 erros (23:24) | Sim | `evidencias/FASE_1/30k_hlod.txt` |
| 2026-12-12-fase1-mundo20k.md | 5 Medir N1 + N2 contra o baseline | N1 CONCLUÍDO (menu); N2 (FPS) PENDENTE: abortado por RAM com o editor aberto, precisa de vaga com o editor fechado | Não | `Docs/eclipse-zero/evidencias/FASE_1/medir_fase1.sh fps` |
| 2026-12-12-fase1-mundo20k.md | 6 Relatório e pausa para a Fase 2 | EM ANDAMENTO | Não se aplica | `Docs/eclipse-zero/FASE_1_RELATORIO.md` |
