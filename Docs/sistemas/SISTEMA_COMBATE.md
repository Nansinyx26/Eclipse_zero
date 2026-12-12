# Sistema de combate (estado em 2026-11-22)

O combate do jogo original já está portado em C++ (`Source/EclipseZero/Combat/`). **Não duplicar.**
- **Componente:** `UEZCombatComponent`.
- **Golpes (`DT_Attacks`):** preparação, ativo, recuperação, fração de encadeamento, forma de acerto em arco/linha/círculo, dano, empurrão, lançamento, atordoamento, avanço (lunge), tremida de câmera e multi-acerto.
- **Combos (`DT_Combos`):** sequências L/H/D por estilo. Kael: `L, LL, LLL, LLH, LLLH, H, LH, LHL, HL, HH, DL, DH`. Vários exigem habilidades aprendidas.
- **Defesa e mobilidade:** esquiva com invencibilidade (0,22 s) e dash.
- **Hitstop:** a coluna `Hitstop` existe na `DT_Attacks`, mas **nenhum código a usa ainda**.

Cada golpe tem animação própria:
- `UEZHeroDefinition::AttackAnims` (golpe → animação), mais a guarda (`CombatIdleAnim`) e o dash (`DashAnim`).
- Detalhes em `SISTEMA_ANIMACOES.md`.

## Tempo do golpe × animação (2026-11-22)
- **A janela do corte:** `UEZHeroDefinition::AttackHitWindows` guarda, por golpe, o trecho da animação em que a ponta da espada passa rápido (segundos: X início, Y fim).
  - É medida por `Tools/Animacao/janela_corte.py [gravar]`: espada posta na mão como no jogo, velocidade da ponta ≥ 45% do pico.
- **Como o herói alinha a animação:** `AEZHeroCharacter::PlayAttackAnim` começa a animação no ponto `Início` e na velocidade `Rate` que fazem a janela coincidir com a fase ativa do golpe.
  - Rate = (Y − X) / Ativo, entre 0,6 e 2.
  - Início = X − Rate × Preparação. Se der negativo, começa do 0 com Rate = X / Preparação.
  - Os tempos de jogo (preparação, ativo, recuperação) continuam os do original.
- **Fim do golpe:** a continuação da animação dura no máximo 0,35 s além do golpe. Andar depois que o golpe acabou corta a continuação, para o herói não deslizar.

## Acerto pela lâmina (2026-11-22)
- **Quais golpes usam a lâmina:** os de arco e de estocada (`Shape` Arc/Capsule), com a espada na mão.
  - Acertam só se a lâmina passar pelo corpo do alvo durante a fase ativa.
  - Os golpes circulares (Circle: giro, slam, finalização) continuam com a área do original, que é a onda de impacto.
  - Projéteis e inimigos também continuam como antes.
- **Lâmina:** `AttachWeapon` calcula a lâmina pelo eixo mais longo da malha da arma.
  - A ponta é a extremidade mais longe da mão; a base fica a 25% do pomo.
  - `UEZCombatComponent::SetBlade` recebe a lâmina.
- **Amostrador, independente da taxa de quadros:** a cada golpe o herói instala `SetBladeSampler`.
  - O amostrador avalia a animação, osso a osso da raiz até a mão (`UAnimSequence::GetBoneTransform`), no tempo Início + Rate × t.
  - A cada quadro, o combate monta a varredura da lâmina a cada 1/120 s **dentro da fase ativa** entre o quadro anterior e o atual (`BuildBladeSweep`).
  - Testa a varredura com subpassos de até 20 cm na ponta.
  - Sem isso, um engasgo de 0,1 s pulava o corte inteiro: a lâmina "saltava" de trás para trás.
  - Conferido no jogo: a ponta amostrada coincide com a ponta real (0 cm).
- **Corpo do alvo:**
  - No plano: cápsula + `BladeHitRadius` (30 cm).
  - Na altura: do pé até `BladeVerticalReach` (80 cm) acima do topo. Um corte horizontal na altura do peito passa acima de um lobo de 94 cm.
- **Ângulo:** só vale até `BladeMaxAngle` (100°) da direção do golpe. As guardas das capturas seguram a espada para trás, e sem esse limite o início do corte acertava quem estava atrás.
- **Depuração:** `ez.Combate.MostrarLamina 1` desenha a varredura (verde) e os acertos (esfera vermelha).
- **Testes:** `Tools/Testes/teste_lamina.py` e `TESTES_COMBATE.md`.

## Rastro da lâmina e efeito de área (2026-11-22)
- **Rastro** (`AEZHeroCharacter::BladeTrail`, `UpdateBladeTrail`): faixa entre a base e a ponta da espada, montada com
  o mesmo amostrador da lâmina (120 amostras/s), do fim da preparação até 0,06 s depois da fase ativa, em coordenadas
  do mundo; dura `BladeTrailLife` (0,18 s), esmaecendo. Cor: CoreColor → Color do golpe (DT_Attacks, azul no Kael).
- **Área** (`AreaFx`, `UpdateAreaFx`): golpes `Circle` (giro, slam, finalização e o poder Ruptura de Plasma) soltam no
  início da fase ativa um anel no chão que se expande até `Radius` (deslocado `Offset`) com uma parede de choque baixa.
- **Material** `/Game/EclipseZero/VFX/M_RastroLamina` (`Tools/VFX/material_rastro.py`): sem iluminação, translúcido
  (o aditivo ficava branco no chão claro), cor e alfa do vértice, mais forte na ponta e na borda nova.
- **Substituição do Niagara (registrada):** o pedido era um rastro Niagara. O Python da 5.8 não edita emissores
  Niagara (renderizadores e entradas de módulos não estão expostos), e um ribbon largo orientado pela lâmina exigiria
  montar o emissor à mão no editor do Niagara. O rastro e a área são malhas procedurais (`ProceduralMeshComponent`)
  alimentadas pela varredura da lâmina. Faíscas e impactos em Niagara continuam pendentes.
- Evidências: `Docs/Evidencias/Combate/rastro_lamina.png`, `rastro_area.png`.
- **Poderes do Kael:** as habilidades ativas do original (Arco Voltaico `volt`, Ruptura de Plasma `plasma`, Tempestade
  de Lâminas `storm`, Investida Sombria `lunge`, Campo Magnético, Sobrecarga…) estão na DT_Attacks, mas o sistema que as
  dispara (botão, energia, recarga, projétil do Volt, buffs) **ainda não foi portado**. Disparados direto pelo combate
  (`teste_lamina.py golpe plasma`), já mostram rastro e (plasma) o anel de área.

## Pendente
- Rastro Niagara azul sincronizado com a lâmina (dá para usar a mesma varredura).
- Hitstop (a coluna da DT existe). Se for feito desacelerando a malha, o amostrador tem de levar isso em conta.
- Animation Blueprint com misturas e notifies, Motion Warping até o alvo, esquivas direcionais, câmera de combate com alvo, sons por notify.
- Outras classes (Lyra arco, Drakos, Sera, Orion) com linguagem própria. A lâmina vale para qualquer herói com malha de arma, mas só foi testada no Kael.
- Docs a criar quando houver conteúdo: `SISTEMA_HABILIDADES.md`, `SISTEMA_ARMAS.md`.
