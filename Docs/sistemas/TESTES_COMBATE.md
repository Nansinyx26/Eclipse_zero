# Testes de combate e animação (no jogo)

Todos rodam no PIE, pelo editor, sem depender da janela estar em primeiro plano.

## Ferramentas
| Ferramenta | Uso |
|---|---|
| `Tools/Testes/teste_combo.py <seq> <prefixo> [desbloquear]` | Aperta a sequência (L leve, H pesado, E esquiva, D dash) no ritmo do jogo e registra, quadro a quadro, o golpe, a animação e a sequência do combo. Fotografa cada golpe. `desbloquear` aprende as habilidades que os combos exigem (pela progressão, como no jogo). Resultado: `TESTE_COMBO {json}` no log. |
| `Tools/Testes/fps_fundo.py livre\|restaurar` | Com o editor em segundo plano o PIE roda a ~3 quadros/s e um golpe rápido (0,35 s) cabe num quadro só. `livre` tira o limite durante o teste; `restaurar` devolve a preferência original. |
| `Tools/Testes/hora.py <hora> [parar\|andar]` | Fixa a hora do relógio do mundo (o dia dura 10 min; à noite as fotos saem pretas). |
| `Tools/Testes/teste_kael_mh.py mover/parar/foto/estado/esquiva/dash/pular` | Movimento contínuo, fotos e estado do herói. |
| `Tools/Testes/foto_golpe.py <leve\|pesado> <prefixo>` | Fotos nos 8 quadros seguintes a um golpe. |
| `Tools/Testes/teste_lamina.py alvo <dist> <ângulo>` / `golpe <id> <prefixo>` | Traz um inimigo vivo do mapa (o Python não cria atores no PIE; `L_Eclipse_Mundo` tem lobos; o mundo de 8 km ainda não tem inimigos), deixa-o parado com 1000 de vida e dispara o golpe. Registra por quadro: tempo do golpe, lâmina em uso, tempo da animação, vida, distância e altura da lâmina, ponta no referencial do herói e erro entre a ponta amostrada e a real. Foto do quadro do acerto. |

## Resultado — Kael MetaHuman no mundo de 8 km (2026-11-22)
Mapa `L_Eclipse_Mundo_8k`, herói `DA_Hero_Kael_MH`, 10 h fixas. Evidências:
`Docs/Evidencias/Combate/locomocao_8k.png`, `Docs/Evidencias/Combate/combos_8k.png`.

| Teste | Resultado |
|---|---|
| Parado | `BS_Kael_Paragon` → guarda do Kwang (pernas abertas, mãos à frente) ✅ |
| Correndo para a frente (691 cm/s) | `BS_Kael_Paragon`: Sprint/Jog do Kwang, pernas alternando, braços balançando ✅ |
| Lateral | o herói vira para o movimento, então toca a corrida para a frente (esperado: `bOrientRotationToMovement`) |
| L, LL | light1 `Attack_C_Fast_Kael` → light2 `Attack_B_Slow_Kael` ✅ |
| LLL sem habilidade | volta a light1: **correto**, LLL exige `corte_duplo` (DT_Combos, igual ao original) |
| LLL (desbloqueado) | light1 → light2 → light3 `Attack_A_Fast_Kael` ✅ |
| LLLH | … → finisher `Ability_R_Kael` do Greystone (salto e golpe descendente) ✅ |
| LLH | … → spin `Ability_R_Kael` do Kwang (giro) ✅ |
| LH / LHL | uppercut `PrimaryAttack_A_Slow_Kael` (espada para o alto) → reverse `PrimaryAttack_D_Slow_Kael` ✅ |
| H / HH | heavy `PrimaryAttack_C_Slow_Kael` → slam `Ability_E_Kael` ✅ |
| E (esquiva) | `A_Kael_esquiva` (feita no projeto), 4,6 m ✅ |
| D (dash) | `A_Kael_dash` (feita no projeto), 4 m ✅ |
| EL / EH | thrust `A_Kael_thrust` / wave `Attack_A_Slow_Kael` ✅ |
| Pulo | `Jump_Apex_Kael` no ar ✅ |
| Depois do golpe | volta para `Idle_Kael` (guarda com a espada na mão) ✅ |

## Resultado — acerto pela lâmina e tempo (2026-11-22, `L_Eclipse_Mundo`, Lobo Raiz parado)
Evidência: `Docs/Evidencias/Combate/lamina_acertos.png` (varredura em verde, acerto em vermelho).

| Golpe | Alvo | Resultado | Tempo do golpe no acerto (fase ativa) | Tempo da animação (janela do corte) |
|---|---|---|---|---|
| light1 | frente 1,5 m (3×) | acertou 3/3 | 0,091–0,093 (0,06–0,15) | 0,177–0,180 (0,141–0,247) |
| light1 | direita 1,5 m | acertou (a lâmina passa pela direita) | 0,093 | 0,180 |
| light1 | costas 1,5 m (2×) | errou ✅ | — | — |
| light1 | esquerda 1,5 m | errou ✅ | — | — |
| light1 | frente 2,8 m | errou ✅ (fora do alcance da lâmina) | — | — |
| light2 | frente | acertou | 0,096 (0,06–0,15) | 0,167 (0,139–0,209) |
| light3 | frente | acertou | 0,146 (0,06–0,15) | 0,171 (0,141–0,212) |
| heavy | frente / costas | acertou / errou ✅ | 0,241 (0,22–0,32) | 0,224 (0,205–0,308) |
| uppercut | frente | acertou | 0,142 (0,07–0,17) | 0,245 (0,171–0,274) |
| reverse | frente | acertou | 0,094 (0,07–0,19) | 0,225 (0,205–0,307) |
| thrust | frente 1,7 m | acertou | 0,045 (0,03–0,17) | 0,117 (0,108–0,144) |
| charged | frente | acertou | 0,091 (0,05–0,17) | 0,281 |
| spin (área circular) | costas | acertou (área do original, sem lâmina) | 0,090 | 0,284 |

Amostrador × lâmina real: 0 cm de diferença em todos os quadros, menos o primeiro do golpe (a malha ainda mostra a
pose anterior porque a animação só é avaliada no quadro seguinte).

## Observações
- Na finalização (Greystone Ability_R) o corpo salta dentro da animação e a cápsula fica no chão (sem root motion).
- A lâmina só foi testada no Kael; os outros heróis passam a usá-la se tiverem malha de arma.
- Câmera de foto contra o sol: as silhuetas ficam escuras. É questão de luz, não da animação.

## Azure Nightblade (2026-11-27, `L_Eclipse_Mundo`, Lobo Raiz parado)
| Golpe | Alvo | Resultado | Tempo do golpe | Tempo da animação |
|---|---|---|---|---|
| light1 | frente 1,5 m | acertou | 0,089 | 0,175 (0,141–0,247) |
| light1 | costas 1,5 m | errou ✅ | — | — |
| light1 | lado 60° | acertou | 0,091 | 0,177 |
| heavy | frente 2,6 m | acertou | 0,327 | 0,305 |
| heavy | frente 4 m | errou ✅ (fora do alcance) | — | — |
| spin | frente 1,8 m | 2 acertos | 0,090 / 0,603 | 0,385 / 0,693 |
| uppercut | frente 1,8 m | acertou | 0,189 | 0,335 (0,171–0,309; um quadro de PIE depois) |
Janelas remedidas com a ponta em +Z: só uppercut (fim 0,274 → 0,309) e spin (início 0,272 → 0,373) mudaram.

