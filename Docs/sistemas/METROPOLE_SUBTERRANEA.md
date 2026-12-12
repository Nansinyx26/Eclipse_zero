# Metrópole Tecnológica subterrânea (T-055, pedidos P-17 e P-41)

Estado em 2026-11-27: **cidade visível, iluminada e com entrada/saída testadas no jogo** (versão 3). Faltam
moradores, interior `metro_pub`, Cofre Ômega e medição de desempenho (ver §4).

## 1. Como é construída
`python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/construir_metropole.py [mundo=20k] [limpar]` (editor, PIE
parado). Idempotente: apaga e recria tudo com a tag `EZC_metropole`. Backup da v1: `Saved/bak_clima/construir_metropole.py.bak_v1`.
- Fonte: dados do jogo original (`WORLD_ZONES`, `ESTRUTURAS_ZONAS`, `ESTRUTURAS_INDICE`) e
  `docs/ESTRUTURAS_E_MUNDO.md §4` do original: cidade sob o teto de uma caverna, luz que não segue o sol, sem chuva,
  vapor dos dutos, neon no teto.
- Caverna de 474 × 474 m, piso a −250 m, teto a 36 m, sob a região Metrópole (−2729, 1202). 9 zonas do original
  (Porto Aéreo, Torres de Vidro, Trilhos Suspensos, Mercado Neon, Praça Central, Distrito Industrial, Subníveis,
  Arcologia Verde, Núcleo Ômega), de 99 a 158 m cada.
- `AEZAmbientZone` (desliga a neblina do mundo aberto e abriga do clima) e `PostProcessVolume` só da caverna
  (exposição 0,6–2,5, viés +0,6, bloom 1,4).

## 2. Versão 3 (ajuste de 2026-11-27)
| Antes (v1) | Agora |
|---|---|
| 45 luzes de 60 cd a 33 m (≈ 0,05 lux no chão: preto) | 152 luzes: teto 3.000 cd, postes 400–500 cd a 7,5–8 m (ruas em grade de ~60 m, zonas de ~35 m) |
| piso quase preto, plano liso | asfalto escuro levemente colorido por tema, juntas a cada 10 m, meio-fio claro |
| 40 estruturas do original em tamanho real, perdidas na caverna | as mesmas 40, prédios (≥ 5 m) ×1,5, mais **68 torres** do original (edifício cyberpunk, cbp 1/3/6/7, apartamento urbano, hotel neon, sobrado pós-punk) de 23–33 m nas bordas das zonas, voltadas para dentro, com rua de 36 m no meio de cada lado; 60 % com faixa vertical de neon |
| centro da praça vazio | coluna holográfica do original (Aurora) com 14 m e anel de 32 placas de luz no chão |
| vapor com extinção 1 (parede cinza) | extinção 0,02 (vapor rente ao chão) |

Nenhuma malha nova foi inventada: torres e coluna são modelos do jogo original já importados
(`/Game/EclipseZero/Buildings/Estruturas`, `/Arquitetura/coluna_holo`); caixas só para chão, postes, neon e caverna.

## 3. Testes (PIE, `Docs/Evidencias/Metropole/`)
| Teste | Resultado | Evidência |
|---|---|---|
| Descer pela porta da superfície | herói na Praça (−2729, 1249, −249), abrigado (sem chuva) | log do teste |
| Praça com a câmera atrás do herói | prédios, neon e chão iluminados (antes preto) | `praca_vapor_fraco_a.png` × `v3_praca_b.png` |
| Vista alta | 9 zonas com torres e postes; ruas entre as zonas | `v3_panorama.png` |
| Peça central | coluna holo + anel | `v3_coluna.png` |
| Subir pela porta da praça | herói na superfície (−2725, 1202, 31), 0 resgates | log |

## 4. Pendências
- Moradores (hacker, operário, comerciante do original) e rotina; interior `metro_pub`; Cofre Ômega no Núcleo Ômega
  (zona sem estruturas no original).
- Desempenho com 152 luzes sem sombra: medir fora do editor (`-game`, 1440p).
- Monotrilho/viaduto dos Trilhos Suspensos ainda no chão em tamanho real (deveriam ficar elevados).
- Teto e paredes da caverna são caixas escuras lisas (rocha de verdade: Iceland/Rocks gratuitos já no projeto).
- Mundo de 20 km: rodar o script com `mundo=20k` quando o mapa existir.
