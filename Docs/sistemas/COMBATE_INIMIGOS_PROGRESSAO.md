# Combate, inimigos, progressão, HUD e salvamento

Porta dos sistemas de `js/combat.js`, `js/player.js`, `js/enemies.js`, `js/progression.js` e `js/save.js`.
Os números vêm das tabelas originais (extraídas para `Data/WebExport/`, importadas em DataTables).

## Classes (C++)
| Classe | Arquivo | Papel |
|---|---|---|
| `FEZAttackDef`, `FEZComboRow`, `FEZEnemyDef` | `Combat/EZCombatTypes.h` | Linhas das DataTables |
| `UEZAttributeComponent` | `Combat/EZAttributeComponent.*` | Vida, energia (regenera 2,5/s), invencibilidade, morte, time |
| `UEZCombatComponent` | `Combat/EZCombatComponent.*` | Golpes, combos, buffer, encadeamento, avanço, carga, acertos, crítico, energia por acerto |
| `UEZCombatStatics` | `Combat/EZCombatStatics.*` | Formas arco/círculo/cápsula (`Hitbox.test`), busca de hostis, aplicação do golpe |
| `IEZHittable` | `Combat/EZHittable.h` | `ReceiveCombatHit`: reação (atordoamento, empurrão, elevação) |
| `UEZCombatDirector` | `Combat/EZCombatDirector.*` | Fichas de ataque (2 + nível/2) e ângulos de cerco (`AIDirector`) |
| `AEZEnemyCharacter` | `Characters/EZEnemyCharacter.*` | Inimigo com a IA do Rastejador e animações por estado |
| `UEZProgressionComponent` | `Abilities/EZProgressionComponent.*` | Nível, XP (`45·L^1,5+55`), pontos, ganhos por nível, habilidades aprendidas |
| `UEZSaveGame`, `UEZSaveSubsystem` | `SaveSystem/*` | 5 espaços, reserva automática, versão |
| `UEZHUDWidget` | `UI/EZHUDWidget.*` | HUD em UMG montada em C++ |

## Assets
- `Data/Combat/DT_Attacks` (65 golpes), `DT_Combos` (66 linhas: combos, janela da esquiva "D", técnicas), `DT_Enemies` (5 tipos + 19 variantes).
- `Characters/Enemies/LoboRaiz/`: `corpo` (SkeletalMesh), esqueleto e 15 animações do GLB original; `BP_Enemy_LoboRaiz`.
- Mapa `L_Prototipo_Movimento`: 3 lobos (`Lobo_1..3`).
- Scripts: `Tools/Extracao/extrair_dados_web.mjs`, `Tools/Import/importar_dados_combate.py`, teste `Tools/Testes/teste_jogo_pie.py`.

## Regras do original preservadas
- Dano = base × multiplicador × aleatório(0,9–1,1); crítico 5% base, ×2. Energia por acerto = `fury` (ou 3) + dano × 0,06.
- Encadeia a partir de `ativo + recuperação × chainFrac`; buffer de um comando, 380 ms; graça do combo 0,4 s.
- Esquiva: invencível 0,22 s, cancela preparação/recuperação (nunca a fase ativa), abre a estocada por 0,32 s.
- Carga do pesado: nível 1 aos 0,4 s, nível 2 aos 0,95 s; empurrão × (1 + carga/2), elevação × (0,6 + carga × 0,6).
- Golpes do Kael que dependem de habilidade ficam travados até aprender (`light3` ← `corte_duplo`, `spin` ← `lamina_giratoria`…).
- Lobo de Raiz = Rastejador × (vida 1,3, dano 1,1, velocidade 1,15): 42 de vida, 9 de dano, 14 XP. Cerco a 70–105 u, aviso 0,42 s,
  bote 300 u/s por 0,12 s (arco 50 u, meio-ângulo 0,95), recuperação 0,42 s, recuo em 35% das vezes.
- Inimigos escalam por nível: vida +16%, dano +10%, velocidade +3%, agressividade +6%.

## Controles novos desta etapa
J / botão esquerdo / X·□ / RT: leve · K / Y·△: pesado (segurar = carregado) · F5 salvar · F9 carregar.

## Verificado (2026-11-20, PIE dirigido por Python, `Tools/Testes/teste_jogo_pie.py`)
- Lobos cercam, avisam, mordem (9 de dano), recuam; o Kael cai e volta ao início com vida cheia.
- Golpe leve: 10 e 11 de dano em dois lobos no mesmo arco. Combo L → LL encadeado (20 de dano).
- Derrotar 3 lobos: +42 XP. +500 XP: nível 3, 2 pontos, vida máxima 116.
- Salvar → mudar → carregar restaura nível, XP, vida e posição; também numa sessão de PIE nova.
- Evidência: `Docs/Evidencias/2026-11-20_pie_combate_hud.png`.

## Pendente
- Projéteis (Lyra, Orion com pistola, Sera): golpes com `Projectile` não acertam ainda.
- Hitstop, tremor de câmera, rastros e efeitos Niagara por golpe; animações do herói (depende do rigging).
- Defesa/aparar, mira travada, troca de arma, habilidades 1–4, suprema, granada.
- Legionário, Drone, Sacerdote e Caçador (IA própria; sem GLB no original). Traços das variantes (veneno, matilha…).
- Os 4 níveis de detalhe do lobo vieram como malhas separadas: juntar como LODs (Fase 15/16).
