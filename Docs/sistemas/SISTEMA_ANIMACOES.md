# Sistema de animações · auditoria (sessão 12, 2026-11-22)

Pedido do usuário: "SISTEMA AVANÇADO DE COMBATE, MOVIMENTAÇÃO, ESPADAS E HABILIDADES" — primeiro a auditoria.
Auditoria abaixo; decisão do usuário: **criar as animações no projeto** (seção "Golpes de espada do Kael").

## O que existe
| Onde | O quê |
|---|---|
| `Animations/Retarget/Kael` (29) | animações-base do manequim da Unreal redirecionadas para o `kael_rig`: idle, andar, correr (blend space 2D), pulo, `MM_Attack_01..03` e `MM_ChargedAttack` (**golpes desarmados: socos**), reação a impacto, morte |
| `Animations/Retarget/<npc>` (18 cada) | moradores: idle/andar/sentar etc. (Bardo, camponesa, comerciante, ferreiro, guarda, hacker, operário) |
| `Characters/MetaHumans/Animation` (29) | as mesmas animações-base para o esqueleto do MetaHuman |
| `Characters/Mannequins/Anims` | pacote do template: Unarmed, Rifle, Pistol, Death, HitReact |
| Core Data do MetaHuman | expressões faciais (raiva, tristeza, alegria, surpresa, medo) |
| `Weapons/Kael/kael_espada_oficial`, `Weapons/Lyra/lyra_arco` | armas só como malha estática |

## O que NÃO existe (lacunas)
- **Nenhuma animação de espada** (cortes, estocada, guarda, combos de espada), de arco (puxar/soltar), de magia
  (conjuração), de esquiva lateral/para trás, dash ou finalização.
- Nenhum Animation Blueprint dos heróis (o herói troca animação em Single Node; trocas secas).
- Nenhum Motion Warping, Montage de combate ou notifies de janela de combo.

## Caminhos possíveis (decisão pendente com o usuário)
1. Pacotes de animação de espada/arco/magia do Fab ou da Mixamo (precisam do login do usuário para baixar).
2. Golpes criados no próprio projeto: keyframes por código/Control Rig sobre o `kael_rig` (antecipação, golpe, impacto,
   recuperação), com Montages, notifies e Motion Warping. Qualidade abaixo de captura de movimento profissional.

## Golpes de espada do Kael (criados no projeto, 2026-11-22)
Ferramenta: `Tools/Animacao/golpes_kael.py` (Python do sistema) gera keyframes de corpo inteiro a 60 fps sobre a pose
real do `kael_rig` (`Data/Combate/kael_rig.json`): quadril e coluna com giro/inclinação, **mão direita por IK de dois
ossos com a direção da lâmina** (eixo da lâmina na mão = encaixe real da espada), mão esquerda por IK, pés plantados por
IK (passo opcional), cabeça compensando o giro. Fases de cada golpe nos tempos da `DT_Attacks` (preparação, ativo,
recuperação): guarda → antecipação → início do corte → impacto → follow-through → recuperação → guarda.
`Tools/Animacao/previa_golpe.py <nome>` desenha palitos (frente e lado); `importar_anims.py` cria
`/Game/EclipseZero/Animations/Kael/Espada/A_Kael_<nome>`; `ligar_golpes_kael.py` liga às fichas.

| Golpe (DT_Attacks) | Movimento | Duração |
|---|---|---|
| light1 | corte horizontal direita → esquerda | 0,37 s |
| light2 | corte horizontal esquerda → direita (revés) | 0,37 s |
| light3 | diagonal descendente | 0,53 s |
| uppercut | diagonal ascendente | 0,47 s |
| thrust | estocada com passo | 0,42 s |
| slam | vertical com as duas mãos, agachando | 0,77 s |
| heavy | diagonal ampla com preparação longa | 0,70 s |
| charged | segura atrás e libera corte forte | 0,60 s |
| reverse | revés amplo girando o tronco | 0,47 s |
| wave | corte largo e baixo (onda) | 0,43 s |
| spin | giro de 360° com a lâmina estendida | 0,75 s |
| finisher | ergue a espada e crava (finalização) | 0,80 s |
| guarda / esquiva / dash | guarda de combate em laço (2 s), esquiva para trás, dash à frente | |

**Testado no jogo** (PIE, estúdio): golpe leve toca `A_Kael_light1`, pesado `A_Kael_heavy`, depois a guarda
`A_Kael_guarda` com a espada na mão (`Docs/Evidencias/Combate/jogo_golpes.png`). Prévias em palitos: `Data/Combate/anims/*_previa.png`.

Limites atuais: nó único (troca seca entre animações; falta Animation Blueprint com mistura), sem Motion Warping, sem
notifies (janela de combo e som vêm dos tempos da DT_Attacks no C++), guarda com a lâmina mais vertical que o desenhado.
Regra: **número par de quadros a 60 fps** (a compressão reamostra a 30 fps; meio quadro derruba o editor).

## Animações de captura do Paragon no Kael (2026-11-22)
Ver `ANIMATION_IMPORT_REPORT.md` e `ANIMATION_MANIFEST.csv`. Golpes ligados pelo **movimento medido** (`ligar_paragon_kael.py`):

| Golpe | Animação | Movimento medido |
|---|---|---|
| light1 | Greystone Attack_C_Fast | horizontal direita → esquerda, 0,6 s |
| light2 | Greystone Attack_B_Slow | esquerda → direita |
| light3 | Greystone Attack_A_Fast | diagonal descendente |
| uppercut | Kwang PrimaryAttack_A_Slow | diagonal ascendente |
| slam | Greystone Ability_E | vertical descendente |
| heavy | Kwang PrimaryAttack_C_Slow | diagonal descendente ampla (espada acima da cabeça) |
| charged | Greystone Attack_C_Med | horizontal ampla |
| reverse | Kwang PrimaryAttack_D_Slow | revés horizontal |
| wave | Greystone Attack_A_Slow | diagonal |
| spin | Kwang Ability_R | giro de 438° |
| finisher | Greystone Ability_R | golpe descendente final |
| thrust | A_Kael_thrust (criada no projeto) | estocada (não há estocada pura nesses heróis) |

Guarda = Kwang Idle; reação = Greystone HitReact_Front; morte = Greystone Death; pulo/queda = Kwang Jump_Start/Apex;
locomoção = `BS_Kael_Paragon` (Idle, Jog 4 direções a 375, Sprint a 650). As animações do Paragon são mais longas que os
tempos do combate original: o herói acelera no máximo 1,8× e o golpe seguinte interrompe o anterior.
**Testado no jogo:** leve → Attack_C_Fast_Kael, pesado → PrimaryAttack_C_Slow_Kael, depois Idle_Kael
(`Docs/Evidencias/Combate/paragon_golpes.png`). No mundo de 8 km também foram testados: locomoção (guarda parada,
corrida), todos os combos (L, LL, LLL, LLLH, LLH, LH, LHL, H, HH), esquiva, dash, EL, EH e pulo. Ver `TESTES_COMBATE.md`.
**Atenção:** um blend space montado pelo Python só funciona depois de aberto no editor de assets (ver BUGS_E_SOLUCOES);
`ligar_paragon_kael.py` já faz isso.

## Janela do corte e alinhamento (2026-11-22)
`Tools/Animacao/janela_corte.py gravar` mede em cada animação de golpe quando a ponta da espada corta e grava em
`AttackHitWindows` (DA_Hero_Kael_MH e DA_Hero_Kael). O herói começa a animação num ponto e numa velocidade que põem
esse trecho exatamente na fase ativa do golpe (ver `SISTEMA_COMBATE.md`). Rodar de novo sempre que trocar a animação de
um golpe ou o encaixe da espada na mão (WeaponHandTransform). Janelas atuais (s): light1 0,141–0,247; light2 0,139–0,209;
light3 0,141–0,212; uppercut 0,171–0,274; heavy 0,205–0,308; charged 0,235–0,37; reverse 0,205–0,307; wave 0,139–0,209;
slam 0,514–0,65; spin 0,272–0,509; finisher 0,891–0,925; thrust 0,108–0,144.

## Sacar e guardar a espada nas costas (v5, 2026-11-28)
- Gerador: `Tools/Animacao/gerar_sacar_guardar.py` (IK do braço direito por pontos-chave sobre o idle de combate):
  - `A_Kael_guardar_espada_v5` — 42 quadros, 1,4 s: arco por fora do ombro → espada alinhada 35 cm acima da bainha →
    desliza no eixo → engate aos 0,62 s (erro medido 0,0 cm) → corpo volta ao idle desarmado.
  - `A_Kael_sacar_espada` — 30 quadros, 1,0 s: mão sobe por cima do ombro, pega o cabo aos 0,40 s (0,0 cm).
- Dedos: `fechar_mao_kael.py espada` fecha o punho no guardar (até 0,72 s, abre até 0,95 s) e no sacar (0,36–0,46 s).
- Ligação nas fichas: `Tools/Animacao/ligar_sacar_guardar.py` (DrawAnim/DrawAttachTime 0,4; SheatheAnim/SheatheAttachTime 0,62).
- Jogo (`AEZHeroCharacter`): golpe com a espada guardada → `StartDraw` → arma na mão na pega → golpe pendente 0,12 s
  depois; inimigo perto também saca com a animação; golpe no meio do guardar cancela o guardar.
- Testes: `Tools/Testes/apertar.py LightAttack` (tecla real via Enhanced Input), `filmar_sacar.sh`, `filmar_guardar.sh`.
  Evidências em `Docs/Evidencias/Sacar_v5/` e `Docs/Evidencias/Guardar_v5/`.
- Não usar: v1 (260 quadros, corrompida), v2–v4 (substituídas), `AS_sheath_sword_*_Kael` (guardam na cintura).
