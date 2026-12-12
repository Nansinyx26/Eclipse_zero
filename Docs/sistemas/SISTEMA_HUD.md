# HUD do jogo (2026-11-23)

Porta da HUD do jogo original (`js/hud.js`, quadro "HUD EM JOGO" da folha de referência) para `UEZHUDWidget`
(`Source/EclipseZero/UI/EZHUDWidget.*`). Painéis, barras e radar são desenhados em `NativePaint` com primitivas do
Slate (`FEZHudPainter`: polígonos com gradiente, recorte de barra, linhas, anéis, texto). Medidas (`HUDV`) e cores
(`PAL` de `js/config.js`) são as do original, escaladas pela altura da tela (720 → 1).

| Área | Conteúdo | Dados |
|---|---|---|
| superior esquerdo | retrato circular (anéis na cor-tema, 4 arcos, emblema "NV n"), nome · título, VIDA (seta, gradiente #5a0a1e→#ff2e55, marcações a cada 10%, barra fantasma branca, pulso abaixo de 30%), ENERGIA (corte diagonal, #0c2a66→#3d8bff; cheia: #1a4fae→#d6ecff com brilho e "PRONTO"), ESQUIVA (recarga), pontos de habilidade (losango dourado), EXP (#9b7dff) | atributos, progressão, `GetDodgeReadyFraction`, `HudPortrait` da ficha |
| superior direito | radar (gira com a câmera: "para cima" = para onde a câmera olha), N/L/S/O, anéis, marcações, varredura, inimigos (vermelho; longe = seta na borda), moradores (dourado), seta do herói; painel com a hora do mundo | `AEZEnemyCharacter` vivos, `AEZNpcCharacter`, relógio |
| direita | contador de combo ("N GOLPES", some 2 s depois do último acerto) | `UEZCombatComponent::OnHitLanded` |
| centro | nome da técnica, mensagens, aviso de interação, "VOCÊ CAIU" (textos UMG) | como antes |

Retrato do Kael: `/Game/EclipseZero/UI/T_Kael_RetratoHUD` (`Tools/UI/importar_retrato.py`, recorte do rosto do
MetaHuman definitivo em `Data/UI/kael_retrato_hud.png`), ligado em `HudPortrait` de DA_Hero_Kael_MH e DA_Hero_Kael.
Outros heróis sem retrato: disco na cor-tema.

**Ainda não portado** (falta o sistema no Unreal): losangos das habilidades com teclas e o Eclipse Absoluto (sistema
de poderes), fragmentos de memória, painel de missão/setor, barra de chefe, legendas de diálogo no estilo do original.

**Teste:** `Tools/Testes/foto_hud.py <prefixo>` (cena pela câmera do jogador + `RenderToTarget` da HUD, funciona com
a janela do editor minimizada) e `python Tools/Testes/compor_hud.py <prefixo>`. Evidências: `Docs/Evidencias/HUD/`
(normal, vida baixa, combo).
