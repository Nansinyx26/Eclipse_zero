# Poderes mágicos do Kael

Prompt: [Docs/prompts/PORTAIS_E_PODERES_KAEL.md](../prompts/PORTAIS_E_PODERES_KAEL.md) (Sistema B). O Retorno à Aurora
está em [DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md](DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md).

**Etapa atual (2026-11-29):** auditoria FEITA, nada alterado. Pela ordem do prompt, os poderes vêm DEPOIS da rede de
portais.

## 1. Auditoria — jogo original
### Ficha do Kael
Fonte: `js/data/characters.js` e `js/data/abilities.js`. A ficha tem 4 habilidades:

| Id | Nome | Tipo | Sistema |
|---|---|---|---|
| `kael_espada` | Espada Tempestade Nula | corpo a corpo | combos de espada |
| `kael_teleporte` | Teleporte | mobilidade | esquiva curta e invencível (dash) |
| `kael_explosao` | Explosão Eletromagnética | área | habilidade `ruptura_plasma` da árvore |
| `kael_furia` | Fúria Interior (suprema) | reforço | habilidade `sobrecarga` da árvore |

### Árvore de habilidades ativas
Fonte: `js/progression.js`, `SKILLS`.

| Id | Nome | Árvore | Energia | Recarga (s) |
|---|---|---|---|---|
| `arco_voltaico` | Arco Voltaico | elétrica | 18 | 3,2 |
| `corrente_relampago` | Corrente Relâmpago | elétrica | 28 | 7 |
| `campo_magnetico` | Campo Magnético | elétrica | 30 | 15 |
| `ruptura_plasma` | Ruptura de Plasma | elétrica | 42 | 11 |
| `eclipse_absoluto` | Eclipse Absoluto (suprema) | elétrica | 100 | — |
| `investida_sombria` | Investida Sombria | sombra | 15 | 5 |
| `salto_dimensional` | Salto Dimensional | sombra | 20 | 6 |
| `tempestade_laminas` | Tempestade de Lâminas | espadachim | 28 | 9 |
| `sobrecarga` | Sobrecarga | núcleo | 25 | 16 |
| `escudo_energia` | Escudo de Energia | núcleo | 30 | 18 |
| `sincronizacao` | Sincronização ZERO | núcleo | 40 | 40 |

- Técnicas (sem botão, entram nos combos): Pulso Fantasma, Corte Duplo, Lâmina Giratória, Corte do Vazio, Revés do
  Horizonte, Sentença do Eclipse.
- Retorno à Aurora: tecla T, `Cidade.teleportar` (ver o documento dos portais).

## 2. Auditoria — Unreal
- **Portado:**
  - combos (`DT_Combos`);
  - esquiva e dash (`TryDodge`/`TryDash`, invencibilidade 0,22 s, recarga 0,55 / 1,2 s);
  - energia (`UEZAttributeComponent`: `Energy`, `MaxEnergy` 100, regeneração 2,5/s, `SpendEnergy`);
  - progressão e árvore (`UEZProgressionComponent`: `SkillLevels`, `LearnSkill`);
  - os golpes das habilidades ativas na `DT_Attacks` (volt, plasma, storm, lunge…). Disparados à mão
    (`Tools/Testes/teste_lamina.py golpe plasma`), já mostram rastro e anel de área.
- **NÃO portado** (registrado em [SISTEMA_COMBATE.md](SISTEMA_COMBATE.md)):
  - o sistema que dispara as habilidades (botão, gasto de energia, recarga);
  - o projétil do Arco Voltaico;
  - os reforços (Sobrecarga, Escudo);
  - o Retorno à Aurora.
- **Entrada:** não há ações de habilidade em `EZInputSet`. Hoje: mover, olhar, pular, esquiva, dash, caminhar,
  câmera, zoom, golpe leve e pesado, salvar, carregar, mochila e interagir.
- **Efeitos:** rastro da lâmina e anel de área (malhas procedurais), raio em C++. Ainda não há Niagara de magia.

## 3. Os 5 poderes pedidos × o que já existe
O prompt pede para não duplicar. Correspondência proposta, pela mecânica:

| Poder pedido | Habilidade do original com a mesma função | Energia / recarga do original |
|---|---|---|
| Corte Arcano | Arco Voltaico (golpe que lança um arco de energia) | 18 / 3,2 s |
| Lâmina Dimensional | Tempestade de Lâminas | 28 / 9 s |
| Explosão Arcana | Ruptura de Plasma (= "Explosão Eletromagnética" da ficha) | 42 / 11 s |
| Avanço Dimensional | Salto Dimensional (ou Investida Sombria) | 20 / 6 s (15 / 5 s) |
| Retorno à Aurora | Teletransporte para a cidade (T) | — (o original não cobra) |

## 4. Plano proposto (depois dos portais)
1. `UEZAbilityComponent` (C++) no herói:
   - lista de habilidades da ficha (`DA_Hero_Kael*`): id, golpe da `DT_Attacks`, energia, recarga, nível exigido;
   - teclas 1–4 + R (suprema) + T (Retorno);
   - gasta energia, recarga por habilidade, bloqueia durante golpe ou esquiva.
2. HUD: ícones com recarga (como o botão AURORA do original).
3. Efeitos por poder:
   - golpe da `DT_Attacks` + rastro e anel que já existem;
   - projétil do arco e brilho do avanço em C++/material;
   - sons do original.
4. Testes no PIE, um poder por vez: energia, recarga, dano, cancelamento, colisão do avanço.

## 5. Decisão do usuário (2026-11-29)
Os **nomes novos**, sobre a mecânica, a energia e a recarga das habilidades equivalentes do original (tabela do §3), sem
duplicar habilidade. Avanço Dimensional = Salto Dimensional (20 de energia, 6 s). Retorno à Aurora = 25 de energia,
90 s.

## 6. Implementação (2026-11-29, compilada e testada no L_Eclipse_Mundo)
| Poder | Tecla | O que faz | Energia | Recarga |
|---|---|---|---|---|
| Corte Arcano | 1 | golpe `volt` + onda crescente curta (7 m, 2.600 cm/s, 3 m de largura, 35 de dano) | 18 | 3,2 s |
| Lâmina Dimensional | 2 | golpe `storm` + 3 ondas em leque ±14° (22 m, 3.200 cm/s, 40 de dano cada, atravessam inimigos) | 28 | 9 s |
| Explosão Arcana | 3 | golpe `plasma` (dano/empurrão do original) + círculo de runas na carga (0,32 s) + onda de choque | 42 | 11 s |
| Avanço Dimensional | 4 | teletransporte de 7,5 m com varredura da cápsula (pára antes de parede), 0,35 s invulnerável | 20 | 6 s |
| Retorno à Aurora | T | canalização de 1,2 s (UEZTravelSubsystem, ver portais) | 25 | 90 s |

- **C++:** `Abilities/EZAbilityComponent` (definições, `TryActivate`, motivo de bloqueio, recarga, `bUnlockAll` = true por
  enquanto), `Combat/EZArcaneWave` (onda: plano de pé + plano deitado, segue o relevo a 1 m do chão, pára em superfície
  íngreme ≥ 53°, um acerto por inimigo), `Combat/EZArcaneFx` (círculo, choque, implosão/explosão),
  `UI/EZAbilityBarWidget` (barra), teclas em `EZInputSet` (`Ability1..4`).
- **Um poder cancela** o golpe atual (espada → magia sem esperar a recuperação) e a canalização do Retorno à Aurora.
- **Sons:** gravações do original (`assets/sfx/gerados`) → `/Game/EclipseZero/Audio/Poderes/SW_Poder_*`.
- **Materiais:** `M_EZ_OndaArcana` (crescente aditivo) e `M_EZ_EsferaArcana` (borda fresnel), por
  `Tools/Poderes/criar_recursos_poderes.py`; o círculo e o choque reaproveitam `M_EZ_PortalRunas` e `M_EZ_AnelLuz`.

## 7. Ícones da barra (pedido do usuário com imagem de referência, 2026-11-29)
- Decisões: **desenho local** (sem serviço externo nem custo), **azul como a referência**, Retorno continua no **T**.
- `Tools/UI/gerar_icones_poderes.py` (Python + PIL, fora da Unreal) desenha em 1024 px com camadas de brilho e reduz
  para 256: Corte = crescente na diagonal com rastro; Lâmina = três crescentes em leque com cópias-fantasma; Explosão =
  estouro radial sobre o círculo de runas; Avanço = silhueta correndo com espada e imagens-fantasma; Retorno = figura de
  manto no arco do portal com coluna de luz. Saída `Data/UI/Poderes/icone_*.png` (+ `previa_icones.png`).
- `Tools/UI/importar_icones_poderes.py` → `/Game/EclipseZero/UI/Poderes/T_Poder_*` (grupo UI, sem mipmaps).
- Barra: cada quadrinho 112×120 com o ícone de fundo, tecla no canto superior esquerdo, custo ("18 EN") no direito,
  sigla e nome numa faixa embaixo; recarga = ícone escurecido + segundos no meio; sem energia = azulado + custo em
  vermelho; bloqueado = cinza + "BLOQ."; canalizando = % no meio. `GetIconCount()` para testes.

## 8. Testes (PIE no L_Eclipse_Mundo, `Tools/Testes/teste_poderes.py`)
| Teste | Resultado |
|---|---|
| Corte Arcano no lobo a 5 m | vida 143 → 108, energia 100 → 82, recarga 3,2 s, barra "recarga 3" |
| Lâmina Dimensional a 12 m | vida 143 → 63 (2 ondas acertaram), energia −28, recarga 9 s; a 11 m em outro lobo: morto (+14 XP) |
| Explosão Arcana a 3 m | lobo com 63 → 0 (morto), energia −42, recarga 11 s |
| Avanço Dimensional em campo | 7,5 m, herói andando no chão (MOVE_WALKING), z estável |
| Avanço contra parede a 4,5 m | andou 3,89 m e parou a 0,61 m da parede (fora dela) |
| Sem energia (5) | `TryActivate` falso, barra "sem energia" nos 5 quadrinhos |
| Recarga | 2º uso do Corte falso, barra "recarga 3" |
| Energia 35 | só a Explosão (42) "sem energia", o resto "pronto" |
| Poder durante o Retorno | canalização 0 → cancelada, sem cobrar energia nem recarga do Retorno |
| Ícones | `GetIconCount()` = 5 depois do PIE iniciar |

Fotos: `Saved/Screenshots/Poderes/*.png` (câmera lenta com `Tools/Testes/foto_poder.sh <poder> <slomo> <espera> <saída>`).

## 9. Ajustes visuais depois das fotos (2026-11-29)
- **Onda:** arco estava de lado (UV do Plane: U = X local = altura no plano de pé) → UV trocado no material.
- **Luzes:** cena ficava rosa → onda 8 cd (raio 4 m), faísca de impacto sem luz, choque 30 cd, círculo 12+30 cd, raio
  das luzes ≤ Radius×1,5+200.
- **Esferas:** impacto 35 (era 120), explosão 120 (era 260), avanço 110 (era 150), escala uniforme e brilho 1,8.
- **Choque/runas:** brilho do anel 1,3 (era 2,5) e pulso da liberação 0,45 (era 1,5).
- **Onda no relevo:** segue o chão a 1 m e só pára em superfície íngreme (antes morria em morro).
- Na liberação da Explosão aparece também o **anel de área original da Ruptura de Plasma** (azul-claro, cor do jogo
  web, `EZHeroCharacter` → `AreaRings`), junto do círculo dourado. Decisão visual pendente: manter ou tingir com a cor
  do poder.

## 10. Custo (PIE no editor, `Tools/Testes/custo_poderes.sh` e `custo_poder_um.sh`)
- Antes da correção: rajadas com Lâmina/Explosão davam picos de 65–130 ms (sombras 168 → 1.212 chamadas). Causa:
  componentes Static animados → corrigido com `Movable` (também no `EZLightColumn` dos portais).
- Depois, em ritmo realista (um poder a cada 1,2 s, herói parado em campo aberto): base 20,8 ms; Explosão 21,7 ms e
  Lâmina 21,0 ms de mediana; p95 ~31 ms porque ~1 em 3 disparos ainda redesenha o cache de sombras virtuais (36–54 ms
  num quadro).
- O golpe `storm` sozinho (giro da Tempestade, que já existia) custa ~+19 ms enquanto dura em rajada; o golpe leve, ~+5.
- O editor está ~1 GB acima do orçamento de memória de vídeo; as medidas oscilam. **Medir no jogo empacotado.**

## 11. Pendências
1. Eliminar o redesenho de sombras que sobrou: criar `AEZArcaneFx` com spawn adiado (malha definida antes de registrar)
   ou reaproveitar os atores; medir no empacotado.
2. Animações próprias de magia (hoje: golpes `volt`, `storm`, `plasma` da `DT_Attacks`).
3. Liberar poderes pela árvore de habilidades (`bUnlockAll` = true por enquanto).
4. Decidir a cor do anel de área original da Explosão.

## 12. Refinamento AAA (2026-11-29, mesmo dia)
O usuário pediu poderes mais longos e bonitos e definiu a **magia do Kael como AZUL**. Os poderes agora têm 4 fases
(preparação, carregamento, lançamento, pós-efeito), animação própria e efeitos Niagara em camadas; as cores e os
tempos das tabelas acima foram substituídos. Detalhes, tempos e testes:
[DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md](DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md) §3.
