# Relatório de testes

| Data | Tarefa | Teste | Resultado | Evidência |
|---|---|---|---|---|
| 22/11 | T-002 | Locomoção e todos os combos no mundo 8 km | aprovado | `Docs/Evidencias/Combate/combos_8k.png`, `locomocao_8k.png` |
| 22/11 | T-003 | Acerto pela lâmina: frente/lados/costas/longe, 12 golpes | aprovado | `Docs/Evidencias/Combate/lamina_acertos.png`, `TESTES_COMBATE.md` |
| 23/11 | T-005 | HUD em 1920×1080: normal, vida baixa, combo | aprovado | `Docs/Evidencias/HUD/` |
| 23/11 | T-011 | CSV Profiler 1440p (mapa 8 km, partida) | GPU 5,68 ms, quadro 16,7 ms (60 fps travado) | `%LOCALAPPDATA%/UnrealEngine/5.8/Saved/Profiling/CSV/Profile(20261123_172443).csv` |
| 23/11 | T-011 | CSV 1080p | inválido (dois jogos rodando) | — |
| 23/11 | T-006 | Grama e flores em Velmora (PIE, grama regenerada em volta do herói) | aprovado (funciona); visual abaixo da referência | `Docs/Evidencias/Mundo8k/grama_velmora6_jogador.png` |
| 27/11 | T-051/T-058 | Megaplants com Nanite Foliage no jogo (floresta de Velmora) | aprovado (copas cheias) | `Docs/Evidencias/Mundo8k/floresta_realista_3_pie_folhas.png` |
| 27/11 | T-051 | Desempenho na floresta, PIE no editor ~3792×2200 | GPU 26,9 ms · quadro 33,3 ms · GT 21 ms · RAM 12 GB (prévia, não é o benchmark) | `Saved/Profiling/CSV/Profile(20261127_172447).csv` |
| 27/11 | T-062 | Nascer; teleporte longe (z=0); 30 m e 15 m sob o chão; oceano | aprovado (pousa / resgata) | log `Proteção de queda`, `Tools/Testes/teste_queda.py` |
| 27/11 | T-058 | Vento nas copas: calmaria × brisa × tempestade (2 fotos com 1 s, mesma câmera) | aprovado (12 % × 41 % × 34 % de pixels mudando) | `vento_forte_quadro_a/b.png`, `Tools/Testes/diferenca_png.py` |
| 27/11 | T-051 | 1440p fora do editor, início (campo) | GPU 7,25 ms · GT 7,6 ms · 60 fps · 6,0 GB | `Saved/Profiling/CSV/Profile(20261127_174115).csv` |
| 27/11 | T-051 | 1440p fora do editor, floresta densa | GPU 9,87 ms (p95 10,5) · GT 11,3 ms · 60 fps · 6,2 GB | `Saved/Profiling/CSV/Profile(20261127_175122).csv` |
| 27/11 | T-051/T-062 | 6 biomas: pousar com segurança e fotografar | aprovado (sem low-poly, herói no chão em todos) | `Docs/Evidencias/Mundo8k/bioma_*.png` |
| 27/11 | T-023 | Acerto pela lâmina com a Nightblade (frente, costas, lado 60°, 2,6 m, 4 m, spin, uppercut) | aprovado (acerta/erra como esperado; light1 no mesmo tempo da espada antiga) | `L_Eclipse_Mundo`, `Tools/Testes/teste_lamina.py` |
| 27/11 | T-023/T-024 | Espada na mão, nas costas e aura azul parada/em golpe | aprovado | `Docs/Evidencias/Espada/` |
| 27/11 | T-070 | Terreno seco → chuva forte 50 s (umidade 1,0) → nevasca 100 s (neve 1,0) | aprovado (escurece/brilha, poças, neve cobre) | `Docs/Evidencias/Clima/terreno_*.png` |
| 27/11 | T-070 | Chuva forte, tempestade elétrica (2 relâmpagos/20 s), neve leve, poeira, neblina densa após a correção da neblina | aprovado (dia chuvoso cinza, não mais azul-noite) | `Docs/Evidencias/Clima/clima3_*.png` |
| 27/11 | T-070 | Regiões: Carmesin=campo, Asterion=neve (7 climas), Seraph=deserto (Overcast → Clear em 40 s) | aprovado | log `Clima: região …` |
| 27/11 | T-070 | Qualidade 0 → 1 emissor; −1 (Épico) → 4 | aprovado | `Tools/Testes/clima.py` |
| 27/11 | T-070 | Tempo de quadro no PIE limpo × tempestade | sem diferença (33,8 ms nos dois; editor limitado) — benchmark real pendente | — |
| 27/11 | T-055 | Metrópole v3: descer pela porta, praça, vista alta, coluna holo, subir pela porta | aprovado (iluminada; 0 resgates; abrigado lá dentro) | `Docs/Evidencias/Metropole/v3_*.png` |
