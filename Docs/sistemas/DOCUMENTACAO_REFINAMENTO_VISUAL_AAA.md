# Refinamento visual AAA — poderes, muralhas, cyberpunk e cidade abandonada
Prompt: [Docs/prompts/REFINAMENTO_VISUAL_AAA.md](../prompts/REFINAMENTO_VISUAL_AAA.md) (2026-11-29). Ordem: auditoria →
1 poderes → 2 muralhas (junto com [MURALHAS_E_PORTOES.md](../prompts/MURALHAS_E_PORTOES.md)) → 3 cyberpunk →
4 cidade abandonada → 5 otimização. Área de comparação aprovada pelo usuário **antes** de aplicar no mundo.

## 1. Auditoria (2026-11-29, nada alterado)
Ferramentas (editor, PIE parado; resultados em `Saved/auditoria_aaa/`):
- `Tools/Auditoria/levantar_mundo.py` → `levantamento.json` (1.152 atores carregados por prefixo/classe, muros/torres).
- `Tools/Auditoria/auditar_malhas.py [pasta]` → `malhas.json` (126 malhas de `/Game/EclipseZero/Buildings`: triângulos,
  vértices/triângulo, LODs, Nanite, UVs, normais da importação, materiais e texturas).
- `Tools/Auditoria/uso_malhas.py` → `uso.json` (carrega pelo World Partition os 679 atores da Metrópole e de Carmesin;
  onde cada malha está, escala e altura no mundo).
- Fotos de antes (SceneCapture no PIE, 15 h): `Saved/auditoria_aaa/fotos/antes_metro.png`, `antes_carmesin.png`,
  `antes_aurora.png`.

Classes do prompt: 1 geometria insuficiente · 2 normais incorretas · 3 simplificado demais · 4 material incorreto ·
5 textura de baixa resolução · 6 UV inadequado · 7 falta de relevo · 8 iluminação · 9 importação · 10 LOD/Nanite ·
11 efeitos/animações incompletos.

### 1.1 Poderes do Kael — classes 11, 4
| Achado | Medida | Causa |
|---|---|---|
| Animação acaba antes do efeito | `DT_Attacks`: Corte (`volt`) 0,07+0,07+0,20 = **0,34 s**; Lâmina (`storm`) 0,06+0,58+0,24 = 0,88 s; Explosão (`plasma`) 0,32+0,08+0,36 = 0,76 s; Avanço instantâneo (some 0,1 s); Retorno 1,2 s | os poderes reaproveitam golpes de espada do original, feitos para combo rápido |
| Sem animação própria | `DA_Hero_Kael_MH.AttackAnims` não tem `volt`/`storm`/`plasma` → caem no golpe leve/pesado genérico, **acelerado até 1,8×** para caber na janela (`PlayAttackAnim`) | nunca foram criadas animações de conjuração |
| Sem preparação/carga/pós-efeito | dano sai em 0,12–0,32 s; efeitos duram 0,2–0,75 s | só existe a fase "golpe" |
| Efeitos simples | nenhum Niagara de magia; só planos e esferas com material aditivo (`EZArcaneWave`, `EZArcaneFx`) e luz pontual | primeira versão (2026-11-29) |
| Cor errada | Corte vermelho, Lâmina rosa, Explosão laranja, Avanço carmim | decisão anterior ("azul = portais"); **o usuário definiu agora: magia do Kael é AZUL** |
| Recursos disponíveis | Niagara: `_SplineVFX` (10, raio/energia em spline), `A_Surface_Footstep` (15), templates do motor (8) e NiagaraFluids; MCP tem `NiagaraToolset_System` (criar sistema/emissor/módulo); animação por IK em código (`Tools/Animacao/golpes_kael.py`) | — |

### 1.2 Muralhas — classes 1, 3, 4, 6, 7
| Onde | O que é | Causa do "bloco preto" |
|---|---|---|
| Aurora: praça (muros N/O/L) e Bairro da Muralha (3 lados) | `AEZCityBlock` com `/Engine/BasicShapes/Cube` esticado em lâminas de **1,2 × 49 × 6,5 m** | caixa sem arquitetura (1, 3, 7) |
| mesmo | material `M_EZCor`: cor chapada via Custom Primitive Data, sem textura, normal, rugosidade variada ou AO | material placeholder (4); a cor do original é muito escura → preto sob o sol |
| mesmo | UV 0–1 do cubo espalhado em 49 m | nenhuma textura poderia ser aplicada sem esticar (6) |
| Carmesin / Velmora | `SM_muro_ruinas_placa` (6,3 mil tri, 1024², 300 px/m): placas de ruína do original, sem muralha urbana | não há muralhas de verdade nas outras cidades |
Não é normal invertida nem textura perdida: é geometria provisória com cor chapada.

### 1.3 Prédios cyberpunk (Metrópole) — classes 2, 3, 5, 6, 9
| Malha | Uso | Tri | v/tri | Textura | px/m no mundo |
|---|---|---|---|---|---|
| `SM_estrutura_cbp_6` | 11 torres, escala 16,7, 33 m | 11,4 mil | 1,78 | 1024², **sem normal** | 31 |
| `SM_hotel_neon` | 8 torres, 32,5 m | 11,5 mil | 2,0 | 1024² | 31 |
| `SM_sobrado_pos_punk` | 10 torres, 32 m | 6,5 mil | 1,63 | 1024² | 32 |
| `SM_estrutura_cbp_3` / `cbp_7` / `cbp_1` | 8 / 7 / 12 torres, 28–32 m | 11,5–13 mil | 1,8–2,0 | 1024², **sem normal** | 32–36 |
| `SM_apartamento_urbano` / `SM_edificio_cyberpunk` | 8 / 13 torres, 31–32 m | 11–14 mil | 1,1–1,4 | 1024² | 32–33 |
| `Buildings/Cyberpunk/SM_Edificio_Cyberpunk` | (fora do mundo) | 17,9 mil | 0,98 | **32×32** | — |
- Origem: GLB do jogo web gerados por IA (materiais `Material_0`/`PrincipledMaterial`, texturas `Image_0..2`,
  `albedo`), com a malha **normalizada em ~2 m** e escalada 16–21× no mundo. Um atlas de 1024² cobre o prédio inteiro
  → ~32 px/m (alvo AAA perto da câmera: 256–1024 px/m) = borrado (5, 6).
- Topologia de malha gerada por IA (decimação em triângulos, sem bevel, 1,5–2 vértices por triângulo = muitas costuras
  e quinas duras); normais vindas do GLB (`recompute_normals` desligado). Resultado na foto: volumes "derretidos" e
  facetados (2, 3, 9). Nanite ligado em todas (não é a causa); 1 LOD.
- 4 das 8 torres não têm normal map (só cor + metal/rugosidade).

### 1.4 Cidade abandonada (Ruínas de Carmesin) — classes 3, 5, 6, 7
- 149 peças carregadas; prédios do original escalados ~5× (6–17 m): `SM_torre_antena` 61 px/m, `SM_torre_tomada` 81,
  `SM_bloco_17` 98, `SM_arranha_ceu_caido` 103 (**só cor**, sem normal/rugosidade), `SM_predio_de_guerra` 113 (**só
  cor**), `SM_estrutura_md_3`, `SM_sci_fi_clinic`, `SM_estrutura_cbp_2/5` sem normal map.
- Mesma origem (IA, atlas único, 10–15 mil tri). De longe a silhueta funciona (foto `antes_carmesin.png`); de perto,
  textura borrada, blocos grosseiros, sem rachaduras com geometria nem estados de dano.
- Já existe vegetação invadindo (3.692 instâncias) e hera (278) da sessão de terreno.

### 1.5 Outros achados
- Bairro de Aurora (kit do Blender do original: quartel, taverna etc.): 1–5 mil tri, sombreado chapado de propósito
  (v/tri ≈ 2), 70–116 px/m — estilo "low poly" do web, mesma família de problema (fora do escopo deste prompt).
- Editor ~1 GB acima do orçamento de memória de vídeo no PIE; medir desempenho no jogo empacotado.

## 2. Plano por prioridade
### P1 — poderes (começa agora)
1. **Sistema de 4 fases** no `UEZAbilityComponent`: preparação → carregamento → lançamento → pós-efeito, tempos por
   poder; energia gasta no início, recarga conta do lançamento; esquiva cancela a preparação/carga; golpes básicos
   intocados. Tempos iniciais:
   | Poder | Tipo | Prep. | Carga | Lanç. | Pós | Até o dano |
   |---|---|---|---|---|---|---|
   | Corte Arcano | rápido | 0,25 | 0,35 | 0,25 | 0,9 | ~0,7 s |
   | Lâmina Dimensional | carregado | 0,45 | 0,7 | 0,35 | 1,2 | ~1,3 s |
   | Explosão Arcana | carregado forte | 0,6 | 1,0 | 0,5 | 1,6 | ~1,8 s |
   | Avanço Dimensional | rápido | 0,2 | 0,1 | 0,15 | 0,8 | ~0,35 s |
   | Retorno à Aurora | especial | 0,8 | 1,6 | 0,6 | 1,2 (chegada) | ~3 s |
2. **Animações próprias** por IK (mesma base de `golpes_kael.py`), uma por poder, no comprimento exato das fases.
3. **Efeitos azuis em camadas** (Niagara + materiais): partículas atraídas na carga, energia na lâmina (fita no
   soquete da espada), runas e círculo, cristais, lâmina 3D com rastro e distorção, onda de choque, estilhaços,
   dissipação; luz controlada (sem estourar).
4. Área de testes, fotos por fase, custo, e só então ligar no jogo normal.
### P2 — muralhas
Kit modular de muralha em Blender com geometria real (blocos, ameias, merlões, contrafortes, torres, passarela, arcos,
portão) + materiais PBR de pedra com variação por cidade; descobrir a cor certa por cidade; comparar com a caixa atual.
### P3 / P4 — cyberpunk e cidade abandonada
Os modelos de IA não têm conserto por material (a geometria é o problema). Caminhos a decidir com o usuário depois da
área de testes: remodelar no Blender seguindo o desenho de cada prédio do original, ou montar com os pacotes Fab já no
projeto (`SoulCity` para cyberpunk, `OvergrownFactoryENV` + `RustyCarsFree` para abandonado), preservando os originais.
**Atualização 2026-12-05:** a geometria ruim é a REDUÇÃO do jogo web; as fontes inteiras existem → caminho escolhido = HD da fonte com Nanite (§5).

## 3. P1 — poderes do Kael: FEITO (2026-11-29, compilado e testado no PIE do L_Eclipse_Mundo)
### 3.1 Sistema de 4 fases (`UEZAbilityComponent`)
- Estado `EEZCastPhase` (Prep → Charge → Release → After) com tempos por poder (`FEZAbilityDef.PrepTime/ChargeTime/
  ReleaseTime/AfterTime`); dano no início do lançamento; recarga conta do lançamento; energia gasta ao começar.
- Responsividade: esquiva/dash na preparação ou carga **cancela** (devolve 50% da energia); no lançamento a esquiva
  espera; no pós-efeito o jogador já anda (corta o fim da animação). Golpe leve bloqueado durante a conjuração.
  Velocidade durante preparação/carga: Corte 35%, Lâmina 20%, Explosão 0 (plantado), Avanço 50%.
- O herói vira para onde a câmera olha ao conjurar (exceto Avanço, que segue o movimento); espada nas costas vai
  direto para a mão (`EnsureWeaponInHand`).
| Poder | Prep. | Carga | Lanç. | Pós | Até o dano | Total |
|---|---|---|---|---|---|---|
| Corte Arcano | 0,25 | 0,35 | 0,25 | 0,9 | 0,6 s | 1,75 s |
| Lâmina Dimensional | 0,45 | 0,7 | 0,35 | 1,2 | 1,15 s | 2,7 s |
| Explosão Arcana | 0,6 | 1,0 | 0,5 | 1,6 | 1,6 s | 3,7 s |
| Avanço Dimensional | 0,2 | 0,1 | 0,15 | 0,8 | 0,3 s | 1,25 s |
| Retorno à Aurora | 0,8 | 1,6 | 0,6 | chegada 1,2 | 3,0 s | 4,2 s |
Antes: 0,34 / 0,88 / 0,76 / instantâneo / 1,2 s, com golpes genéricos acelerados até 1,8×.

### 3.2 Animações próprias (`Tools/Animacao/golpes_kael.py`, função `poderes()`)
`A_Kael_poder_corte` (mira com a mão esquerda, espada sobe sobre o ombro, corte diagonal com passo, segura o fim),
`_lamina` (lâmina deitada atrás, mão esquerda carregando, agacha, varredura larga com passo), `_explosao` (ergue a
espada com as duas mãos, base larga, crava a espada no chão, levanta devagar), `_avanco` (arrancada / pouso agachado),
`_retorno` (espada cravada, mãos no punho, mão esquerda sobe ao céu), `_chegada` (ajoelhado → guarda). Tocadas em tempo
real (`AEZHeroCharacter::PlayPowerAnim`), sem acelerar. Prévias em palitos: `Data/Combate/anims/poder_*_previa.png`.

### 3.3 Efeitos azuis em camadas
- **Niagara** (`/Game/EclipseZero/VFX/Poderes/Niagara`, criados pelo MCP NiagaraToolset; parâmetros de usuário Cor,
  Quantidade, Velocidade, Raio…):
  `NS_EZ_Poder_Estouro` (faíscas para todo lado com fitas de rastro, base RadialBurst), `NS_EZ_Poder_Fluxo` (fluxo
  em laço: velocidade negativa = energia atraída; positiva + gravidade para cima = partículas pairando no pós-efeito),
  `NS_EZ_Poder_Fita` (fita de luz: ponta da espada, pontas das lâminas, caminho do Avanço), `NS_EZ_Poder_Cristais`
  (estilhaços em malha `SM_PortalCristal` + `M_EZ_CristalArcano`).
- **Materiais** (`Tools/Poderes/criar_materiais_particulas.py`): `M_EZ_Particula` (ponto aditivo com núcleo claro),
  `M_EZ_ParticulaFita`, `M_EZ_CristalArcano` (corpo azul escuro, borda fresnel); brilho limitado (sem estourar).
- **`AEZPowerFx`** (novo, C++): acompanha o herói pelas fases — energia atraída na lâmina ou no peito, fita na ponta da
  espada que engrossa na carga, círculo de runas que cresce/acende/pulsa, cristais orbitando que surgem na carga e são
  lançados no lançamento, luz azul baixa (6–14 cd) que volta ao normal, partículas pairando no pós-efeito.
- **Onda (`AEZArcaneWave`)**: 3 crescentes (um de pé + dois inclinados ±25°) + plano no chão = volume; 3 fitas de luz
  (pontas e centro); segue o relevo; ao terminar ou bater em parede **se fragmenta** em faíscas e cristais.
- **Explosão**: runas de 10 m + 8 cristais na carga; onda de choque 7 m, esfera, 140 faíscas e 26 cristais no
  lançamento; dano em área de 5 m (100, empurrão 520, lançamento 380, atordoa 0,9 s).
- **Avanço**: implosão + faíscas na partida, fita que percorre o caminho enquanto o Kael está "fora", estouro e cristais
  na chegada.
- **Retorno à Aurora**: canal de 3 s com animação de concentração, runas 4,8 m, 6 cristais, energia atraída e a coluna
  de luz (agora azul); clarão azul; chegada com animação, faíscas e cristais.
- Cores: Corte azul elétrico (0,2; 0,55; 1), Lâmina ciano (0,12; 0,8; 1), Explosão azul profundo (0,18; 0,4; 1),
  Avanço branco-azulado (0,45; 0,68; 1), Retorno azul-portal (0,3; 0,65; 1).

### 3.4 Testes
- Fases conferidas pelo `teste_poderes.py` (campos `fase`, `fase_alfa`, `conjurando`): PREP → CHARGE → AFTER → NONE;
  novo uso durante a conjuração recusado ("Agora não"); recarga começa no lançamento.
- Retorno: do campo ao sul até a praça de Aurora (149,8; −245,7), barra 30% → 61% → 82%.
- Fotos por fase em câmera lenta (`Tools/Testes/fotos_fases.sh <poder> <slomo> <prefixo> <t...>`):
  `Saved/Screenshots/Poderes/{corte,lamina,explosao,avanco,retorno}_*s.png`.
### 3.5 Custo (PIE no editor, campo aberto, um poder a cada 4 s; `custo_poder_um.sh <n> 4.0`)
| Caso | GPU mediana | GPU p95 | Observação |
|---|---|---|---|
| Base | 21,7–28,1 ms | 22–29 ms | varia com a memória de vídeo do editor |
| Corte Arcano | 30,8 | 40,3 | sem pico de sombra (160 chamadas) |
| Lâmina Dimensional | 27,3 | 42,3 | idem |
| **Explosão Arcana** | **51,6–93,8** | **139–142** | quadro p95 250 ms; VRAM sobe ~1,7 GB (10,5–10,8 GB para orçamento ~9,7) |
A Explosão está cara: é o principal pendente do P1. Suspeitas a testar, uma de cada vez: 140 faíscas com fitas
(RadialBurst gera uma fita por partícula, simulação na CPU), círculo de runas de 10 m + anel de 14 m transparentes
cobrindo a tela, e o mesmo salto de +1,7 GB de VRAM visto antes nas rajadas (pode ser coisa do editor: medir no jogo
empacotado / `-game`).

### 3.6 Pendente do P1
- Coluna de luz do Retorno estoura um pouco em branco-azulado: baixar o brilho.
- Esfera da Explosão ainda grande (~3 m); distorção de ar (refração) não feita (custo); tremor de câmera.
- **Custo da Explosão (§3.5)**; medir no jogo empacotado; aprovação visual do usuário.

## 4. P2 — muralhas: APLICADO EM AURORA (2026-12-06; aprovado pelo usuário), kit e comparação de 2026-12-05
As muralhas de Aurora **foram trocadas pelo kit** (§4.7), com os 4 lados da praça e do bairro fechados. A área de
comparação continua montada no `L_Eclipse_Mundo`, ao norte de Aurora (−Y é norte na convenção do `construir_cidade.py`).

### 4.1 Kit (Blender 5.2, `Tools/Muralhas/gerar_kit_muralha.py`, saída `Data/Muralhas/*.glb`)
| Peça | Tamanho | Tri (Nanite) | Asset |
|---|---|---|---|
| Reta | 8 × 2,4 m, passarela a 7 m, parapeito com 5 merlões | 34 mil | `/Game/EclipseZero/Buildings/Muralhas/Reta/SM_Muralha_Reta` |
| Contraforte | pilar em talude, 1,6 m, até 6,2 m | 2,5 mil | `…/Contraforte/SM_Muralha_Contraforte` |
| Torre redonda | raio 3,4 m, 13 m, talude, seteiras, mísulas, coroa | 65 mil | `…/Torre_Redonda/SM_Muralha_Torre_Redonda` |
| Portão | 11 × 3,2 m, arco de aduelas 4 × 5,6 m, nicho do brasão | 44 mil | `…/Portao/SM_Muralha_Portao` |
| Folhas do portão | madeira + ferragens (peça separada) | 6 mil | `…/Portao_Folhas/SM_Muralha_Portao_Folhas` |
| Grade levadiça | ferro (peça separada, sem Nanite) | 1,9 mil | `…/Portao_Grade/SM_Muralha_Portao_Grade` |
- Cada pedra é um bloco chanfrado de verdade sobre um núcleo de argamassa, não uma textura sobre caixa.
- Os dados por pedra vão em **UV1 = (tom, sujeira)** e **UV2 = (musgo, 0)**, porque a importação glTF descarta as
  cores de vértice (BUGS 2026-12-05). UV0 é uma projeção de caixa a 1 m, com deslocamento sorteado por pedra.
- Colisão pela própria malha (`CTF_USE_COMPLEX_AS_SIMPLE`).
- Malhas grandes (reta, portão e torre) com campo de distância 2× e 32 cards do Lumen.
- Total em disco: 4,4 MB, **sem textura nova**.

### 4.2 Materiais (`Tools/Muralhas/importar_kit_muralha.py [materiais|<Peca> ...]`)
- **`M_EZ_PedraMuralha` (230 instruções).**
  - Cor: detalhe de `T_Stone_01_BCD` (FC_Coastal) normalizado pela média medida (cinza linear 0,26), com `Contraste`
    0,7, × cor da pedra (CorA→CorB pelo tom do bloco).
  - Sujeira perto do chão, musgo localizado.
  - Normal de `T_Stone_01_NAOR`, amostrado como cor linear: o XY é atenuado por `ForcaNormal` (0,4) antes de
    reconstruir o Z.
  - AO: juntas de baixo × metade do AO da textura.
- **Instâncias:**
  - `MI_EZ_Pedra_Aurora`: calcário claro e quente;
  - `MI_EZ_Pedra_Cinza`: vilas;
  - `MI_EZ_Pedra_Escura`: fortalezas;
  - `MI_EZ_Argamassa`.
- **`M_EZ_SuperficiePBR` (208 instruções):** `MI_EZ_FerroVelho` (T_OldRust) e `MI_EZ_MadeiraPortao` (T_Wood_Walnut).
- Cor das muralhas atuais, lida do `aurora_bairro_base`: (0,064; 0,052; 0,041) linear, quase preta. É a causa do
  "bloco preto" da auditoria.

### 4.3 Área de comparação (`Tools/Muralhas/area_comparacao.py montar|desfazer`)
- **Local:** centro x = 200 m, y = −360 m; chão a 1,3 m. Tudo tem a tag `EZ_TesteAAA_Muralha` e o rótulo
  `TesteAAA_Muralha_*`.
- **Peças:**
  - **réplica da muralha atual:** cubo 16 × 1,2 × 6,5 m, `M_EZCor` na cor real;
  - **kit:** reta + contraforte + reta + torre + portão, com folhas fechadas e grade meio erguida;
  - **iluminação de teste:** 2 tochas iguais em cada lado (luz pontual quente, 120 cd, 15 m), só para comparar à
    noite.
- **Salvamento:** só os pacotes dos atores da área (World Partition).
- **Remoção:** `desfazer` apaga tudo.

### 4.4 Fotos (PIE, `Tools/Muralhas/fotos_muralha.sh 1.32`)
As fotos estão em `Saved/Screenshots/Muralhas/` e em `Docs/Evidencias/Muralhas_AAA/`. A folha de contato é
`folha_contato_kit_vs_atual.png`.
- **Manhã (9 h) e tarde (17 h):**
  - **kit:** calcário claro com fiadas desencontradas, arco de aduelas, cornija, nicho, torre redonda com seteiras e
    coroa, folhas de madeira atrás da grade;
  - **réplica:** uma caixa marrom-escura lisa.
- **Noite (22 h):** sob as mesmas tochas, o kit mostra cada pedra e a réplica vira uma mancha laranja. Sem tocha, o
  campo fica preto.
- **Chuva (10 h):** névoa e chuva funcionam sobre o kit. A pedra ainda não fica molhada (sem escurecimento nem
  brilho).
- **Achado de iluminação (fora do P2):**
  - o sol ilumina as faces −Y (norte) de manhã e as +Y (sul) à tarde; ao meio-dia fica quase a pino;
  - as faces verticais na sombra ficam quase pretas em qualquer prédio, como a casa vizinha e o chão sob a torre
    (`mosaico_horas_sol.png`);
  - por isso as fotos usam 9 h para a face externa (−Y, norte) e 17 h para a interna (+Y);
  - antes de aplicar o kit nas cidades, vale revisar a luz de céu e a GI do mundo.

### 4.5 Custo
Medido em PIE no editor, com o herói a 30 m da área e tudo na tela (`Tools/Muralhas/custo_muralha.sh`, 255 quadros
por estado, sem limite de quadros em segundo plano):

| Estado | GPU mediana | GPU p95 | Quadro | Game thread |
|---|---|---|---|---|
| Tudo visível | 21,2–21,4 ms | 21,9–22,1 | 50,8 ms | 28,0 ms |
| Kit escondido (só réplica) | 20,8 ms | 21,4 | 50,7 ms | 27,8 ms |
| Nada da área | 21,0 ms | 21,6 | 50,9 ms | 28,2 ms |
- **Kit:** ≤ 0,5 ms de GPU, dentro do ruído; não pesa na game thread.
- **O que gasta:**
  - 187 mil triângulos Nanite na tela;
  - 4 luzes pontuais (só no teste);
  - nenhuma textura nova.
- **Falta:** medir no jogo empacotado e com muitos trechos de muralha (a cidade inteira).

### 4.6 Correções feitas no caminho (detalhes em BUGS_E_SOLUCOES, 2026-12-05)
1. Material de pedra não compilava: amostrador Normal num NAOR que é cor linear.
2. Cores de vértice descartadas na importação: dados movidos para UV1/UV2.
3. Editor sem VRAM (D3D12 E_OUTOFMEMORY) ao importar o kit inteiro com o mundo aberto: importar em partes, com o
   editor no mapa vazio.
4. Albedo baixo e relevo exagerado: detalhe normalizado e XY do normal atenuado.
5. Torre saía quadrada: o núcleo era uma caixa cujas quinas atravessavam o anel de pedras; agora é um cilindro.
6. Folhas, grade e tochas eram postas em cima do portão: o traço do chão batia nas peças já colocadas e agora as ignora.
7. Grade erguida passava do parapeito: baixada para +1,5 m.

### 4.7 Aplicação em Aurora (2026-12-06, `Tools/Muralhas/aplicar_muralhas_aurora.py auditar|aplicar|desfazer`)
- **Aprovação:** o usuário aprovou a troca ("Aprovar e aplicar") e, ao ver o primeiro resultado, pediu as muralhas
  que faltavam ("AURORA AINDA TA FALTANDO MURALHA"): o lado sul da praça e do bairro, aberto desde o
  `construir_cidade.py`, também foi fechado.
- **No mapa:** 68 `StaticMeshActor` com a tag `EZ_Muralha_Aurora`, rótulos `Muralha_Aurora_*` e pasta
  `EclipseZero/Aurora/Muralhas`:
  - 45 retas (escala X de 0,75 a 1,19 para fechar cada trecho), 6 torres redondas, 13 contrafortes e 4 portões;
  - portões abertos (sem folhas nem grade): os 2 do muro leste da praça (passagem para o bairro e saída para as
    regiões) e 2 novos no sul (praça em x = 0,5 do lado, a rua até Carmesin; bairro em x = 0,3, a rua de ligação);
  - face de dentro do kit alinhada com a do muro antigo: o espaço interno não muda;
  - sem torre a < 8 m da torre da Aurora (quina noroeste da praça) e a < 8 m de um portão (quina sudoeste do bairro,
    que tapava a passagem leste da praça): ali a quina fica em ângulo reto;
  - sem contrafortes no muro sul do bairro (a rua de ligação corre rente a ele por fora).
- **Muros antigos:** as 8 caixas de muro dos `EZCityBlock` `aurora_praca` e `aurora_bairro_base` **não saem da
  lista** (o `Tools/Pisos/aplicar_pisos_aurora.py` usa índices de caixa); ficam neutralizadas (1 cm, 3 m abaixo do
  chão, sem colisão). Backup das caixas originais em `Saved/bak_muralhas/muros_aurora_original.json`; `desfazer`
  apaga o kit e devolve as caixas.
- **Se o `construir_cidade.py` rodar de novo:** ele recria as caixas de muro; rode `aplicar_muralhas_aurora.py
  aplicar` depois.
- **Teste de colisão (PIE, `Tools/Muralhas/teste_colisao_aurora.py`):** esfera de 35 cm a 1 m do chão atravessando
  cada peça. 45/45 retas bloqueiam; 12/12 travessias dos 4 portões (centro e ±1,2 m) passam livres.
- **Fotos (PIE, `Tools/Muralhas/fotos_aurora.sh antes|depois 0.07`):** 8 vistas de manhã (9 h) e de tarde (17 h) em
  `Saved/Screenshots/Muralhas/Aurora/`; folhas antes/depois e a aérea em `Docs/Evidencias/Muralhas_AAA/Aurora/`.
  As faces na sombra (passagem por dentro à tarde, leste do bairro de manhã) seguem quase pretas: é a luz do mundo
  (§4.4), não o kit.
- **Custo (PIE, `Tools/Muralhas/custo_aurora.sh depois alternar`):** herói no sul da praça olhando para o nordeste,
  com a janela do editor restaurada:

  | Estado | GPU mediana | Quadro | Game thread |
  |---|---|---|---|
  | Kit visível | 115,0 / 120,5 ms | 117,5 / 122,7 ms | 32,4 / 44,6 ms |
  | Kit escondido (Aurora sem muralha) | 131,7 ms | 132,1 ms | 32,4 ms |

  O kit não tem custo mensurável (esconder o kit mostra mais cena atrás e o quadro até piora). A medida "antes", com
  as caixas antigas, foi feita com a janela do editor **minimizada** (GPU 22,8 ms) e **não é comparável**. Os
  ~115 ms de GPU são o editor com a janela restaurada, não o jogo: medir no jogo empacotado.

### 4.8 Próximo
- **Ajustes visuais pendentes:**
  - pedra molhada na chuva;
  - tochas de verdade (suporte + chama) nos portões;
  - variação de cor por cidade (Cinza/Escura ainda sem uso);
  - luz de céu/GI do mundo (faces na sombra quase pretas).
- **Outras cidades:** o mesmo kit nas muralhas das demais cidades, com a mesma comparação antes/depois.
- A área de comparação (tag `EZ_TesteAAA_Muralha`) pode ser desmontada com `area_comparacao.py desfazer` quando o
  usuário não precisar mais dela.

## 5. P3/P4 — prédios HD (fonte inteira com Nanite): PROTÓTIPOS NA ÁREA DE COMPARAÇÃO, aguardando aprovação (2026-12-05/06)
### 5.1 Causa
O mundo usa as versões **reduzidas** do jogo web (`assets/models/estruturas/<id>.glb`, ~11–16 mil tri, atlas 1024).
O `tools/blender/cenario/estruturas.py` do original faz Decimate COLLAPSE até 16 mil tri. No `bloco_17` (6,6 M → 16 mil)
o prédio virou cacos. As **fontes inteiras** continuam no clone `C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin`
(`assets/estruturas_ambiente/...`, `assets/extra/Meshy_AI_*.glb`). O clone em `Downloads` só tem ponteiros LFS.
Mapa id → fonte: `Saved/auditoria_aaa/fontes_alta_resolucao.txt`. Soma ≈ 48 M tri (Metrópole ~13 M, Carmesin ~35 M).
Portanto o problema era a redução, não o modelo: não precisa remodelar nem usar pacotes Fab (§2, P3/P4).

### 5.2 Pipeline (originais intocados; malhas NOVAS)
1. `Tools/Blender/estruturas_hd.py <fonte.glb> <saida.glb>`, com o Blender 5.2 em `-b --factory-startup`.
   - Repete o `importar()` do original: junta as malhas, aplica as transformações, base em z = 0 e centro em X/Y.
   - **Pula a redução.**
   - Grava sem Draco e converte WebP → JPEG 95, porque o Unreal não lê nenhum dos dois.
   - Saída em `SourceArt/Estruturas_HD/<id>.glb`.
2. `Tools/Predios/importar_hd.py <id>`, no editor no **mapa vazio** `/Engine/Maps/Entry`. Com o mundo aberto, o
   editor estoura a VRAM.
   - Importa com o Interchange para `/Game/EclipseZero/Buildings/Estruturas_HD/<id>/SM_<id>_HD`.
   - Liga o Nanite com `keep_percent_triangles` 1,0.
   - Reparenta as MIs de `M_GLTF` (plugin) para `M_GLTF_EZ`, que tem o clima.
   - Compara a caixa com a da reduzida.
3. Caixa HD × reduzida: diferença ≤ 0,7 cm. Dá para trocar a malha nos atores sem reposicionar.

### 5.3 Protótipos
| id | região | reduzida | HD | texturas HD | disco (uasset) |
|---|---|---|---|---|---|
| `estrutura_cbp_6` | Metrópole (11 usos, escala até 16,7) | 11.436 tri | 1.499.829 tri (fallback 71.613) | albedo + MR 4096 | 39 MB + 34 MB |
| `bloco_17` | Carmesin (2 usos, escala 5,7) | ~16 mil tri | 6.621.231 tri (fallback 31.901) | cor, MR e normal 2048 | 266 MB + 13 MB |

### 5.4 Área de comparação (`Tools/Predios/area_comparacao.py montar <x_m> <y_m> <id>... | desfazer`)
- Montada em x = 200 m, y = −470 m, com a tag `EZ_TesteAAA_Predio`.
- Cada id ocupa uma fileira, com a atual (oeste) e a HD (leste) lado a lado, na escala do mundo.
- Prédios reais intocados.
- Fotos no PIE às 17 h (`foto_ponto.py`), em `Saved/auditoria_aaa/predios_hd/`.
  - Quadro geral: `comparacao_predios_hd.jpg`.
  - Pares lado a lado: `*_perto_lado_a_lado.jpg`.
- Resultado:
  - `cbp_6`: a HD tem janelas, letreiros, grades e quinas nítidas; a atual é facetada.
  - `bloco_17`: a atual é um bloco de cacos; a HD mostra o prédio (sacadas, janelas, trepadeiras, entrada).
  - Com textura igual (≤1024 residente), o ganho vem da geometria.

### 5.5 Custo (PIE, mesma vista, A/B alternado; `perfil_quadro.py`, `fps_fundo.py livre`)
- **GPU (mediana):** 19,8 ms sem prédios; 19,9 ms com os atuais; 20,2 ms com os HD (2ª rodada).
  - Ou seja, cerca de +0,3 ms para os dois prédios HD de perto.
  - Na 1ª rodada houve um pico (~95 ms) na primeira vez em que as HD apareceram: streaming do Nanite e dos campos de
    distância. Depois estabilizou.
- **VRAM:**
  - O `LocalUsedMB` ficou dentro do ruído (±60 MB).
  - Memreport: malha HD com 6,9 MB (`cbp_6`) e 2,0 MB (`bloco_17`) residentes, contra 0,65 e 0,78 MB das reduzidas.
  - O Nanite usa o pool fixo `ClusterPageData` de 528 MB, que não cresce.
  - Texturas HD residentes em 1024 (`cbp_6`) e 256 (`bloco_17`), porque o pool de streaming (~210 MB) está cheio.
- **Disco:** o conjunto inteiro (~48 M tri) deve ocupar ~2 GB de uasset no Content (editor). O C: tem 109 GB livres.

### 5.6 Próximo (depende da aprovação do usuário)
- **Aprovar o padrão:** trocar a malha nos atores do mundo, em lotes.
  - Ordem: 1º os dois protótipos (13 usos); depois a Metrópole; depois Carmesin.
  - Cada lote com backup, lista do que mudou, fotos antes/depois e VRAM.
- **Textura das HD:**
  - Pela decisão de 2026-12-05 (cenário em 1024), aplicar `max_texture_size` 1024. É reversível e a fonte fica no asset.
  - A outra opção é 2048 nas fachadas grandes, que precisa de autorização.
- **Lumen:**
  - Se aparecer parede preta na sombra, subir `distance_field_resolution_scale` e `max_lumen_mesh_cards`, como nas
    muralhas (§4.6).
- **Prédios restantes:** gerar e importar um por chamada, no mapa vazio.

### 5.7 Lote 1 aplicado no mundo (2026-12-11): estrutura_cbp_6 + bloco_17
- **Aprovação do usuário (2026-12-06):** trocar em lotes, com textura ≤ 1024.
- **`Tools/Predios/trocar_hd.py preparar`:** texturas HD com `max_texture_size` 1024; colisão complexa da HD vinda da
  malha reduzida (`complex_collision_mesh`), com a mesma regra de traço.
- **`trocar`:** 16 componentes trocados e salvos.
  - `cbp_6`: 11 torres na caverna da Metrópole (`metro_*_torre_estrutura_cbp_6`, z ≈ −250 m) e 3 componentes HLOD.
  - `bloco_17`: `avenida_bloco_17` e 1 componente HLOD.
  - Os prédios ficam descarregados no World Partition. O script carrega pelo rótulo `<zona>_<id>` e descarrega no fim.
- **Backup:** `Saved/Backups/predios_hd/20261211_215231/`. Lista: `troca_20261211_215231.json`.
  Para voltar: `trocar_hd.py voltar <json>`.
- **Fotos:** `Saved/auditoria_aaa/predios_hd/mundo/lote1_antes_depois.jpg`. Câmera absoluta na caverna:
  `foto_abs.py`, um mirar com z absoluto.
- **Colisão (PIE):** o traço simples e o complexo batem na fachada do `avenida_bloco_17` HD.
- **Custo (PIE, Metrópole):**
  - GPU 16,9 ms; VRAM 7.554 de 9.397 MB de orçamento;
  - pool do Nanite em 552 MB, igual ao de antes;
  - texturas HD residentes ≤ 1024.
- **Próximo:** lotes 2 (Metrópole, 18 prédios) e 3 (Carmesin, 13). Os GLBs já estão em `SourceArt/Estruturas_HD`.
  - Falta importar no mapa vazio, rodar `preparar` e `trocar`, e fazer as fotos.
  - Conferir antes os 4 prédios cujo tamanho difere mais de 2%: galpao_abandonado, ruinas_retomadas, estufa_cupula e
    estrutura_md_3.
