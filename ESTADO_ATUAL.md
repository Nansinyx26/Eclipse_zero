# Estado atual · 2026-12-11

## Sessão 2026-12-11 (Fab/Megascans + prompt mestre v2.5) — onde parou
- **Pedido:** `pedidos/2026-12-11-fab-megascans-e-fase0.md`. Fluxo novo de pedidos em `pedidos/REGRAS_PEDIDOS.md`;
  andamento em `pedidos/STATUS.md`.
- **Prompt mestre v2.5** guardado em `Docs/prompts/PROMPT_MESTRE_ECLIPSE_ZERO_v2.5.md`. Ele manda fazer só a Fase 0 e
  parar em `APROVADO: FASE 1`. As 10 imagens de referência estão em `Reference/`.
- **Fase 0 FEITA:** `docs/eclipse-zero/FASE_0_RELATORIO.md`, com as perguntas 14–18 novas:
  - sem Git, então sem branch nem commit;
  - Ilhas Celestes não existem;
  - `MaxLevel = 100` contra o Lv 150;
  - mapa 4x = 8k?;
  - nomes dos biomas.
  - O baseline foi adiado: o editor estava em PIE de outras sessões.
  - **Aguardando `APROVADO: FASE 1`.**
- **Fab:**
  - O Unreal MCP tem o `FabToolset`: buscar, ler a biblioteca e instalar.
  - **BLOQUEADO no login:** `FabSignIn` foi chamado às 19:54, mas o usuário ainda não concluiu.
  - Depois do login:
    1. instalar o MW Landscape Auto Material;
    2. listar os Megascans (vendedor `o-cbf5bbfdb340d6a839b5520cb31328`) e baixar por bioma em 2K, dentro do orçamento
       de disco (91 GB livres).
  - Detalhes em `Docs/sistemas/PACOTES_FAB.md` (seção 2026-12-11).
- **Advanced Landscape Auto Material:**
  - já está em `Content/Advanced_Auto_Material`, mas não é usado;
  - aplicar no terreno do `L_Eclipse_Mundo` **sem perder a grama 3D e o clima** do `M_Terreno_Floresta`;
  - precisa do editor sem PIE.
- **Fase 0, baseline (21:55):**
  - medido só pelo log do editor:
    - abertura: 20 s, com 6 avisos e 14 erros;
    - partida do PIE: 21,5 s, com 3 avisos;
    - memória em PIE: 14,1 GB, com pico de 17,3 GB;
  - FPS **não medido**:
    - outra sessão estava em PIE;
    - o jogo standalone ao mesmo tempo não cabe na RAM (2,6 GB livres).
  - Script pronto: `docs/eclipse-zero/evidencias/FASE_0/baseline_fase0.sh`, para rodar com o editor livre.
  - O editor reiniciou às 21:46 e perdeu o login do Fab (não há `User logged in` no log).
- **Retomar (20:15):**
  - Login do Fab reaberto às 20:10:46 (portal), ainda sem `User logged in` no `LogFab`.
  - **Só chamar `SearchFabMyLibrary` depois dessa linha aparecer no log.** Às 20:04 uma chamada sem login foi seguida de
    `QUIT_EDITOR`.
  - Análise do `MM_Adv_MM_Landscape_30` feita (`Tools/Fab/analisar_auto_material.py`):
    - 533 nós, Material Attributes;
    - camadas `Base_Layer`, `Material_A/B`, `Intermediate`, `Cliff_Painted`, `No_Grass`;
    - grama própria com 10 tipos.
  - Próximo: script `Tools/Fab/terreno_auto_adv.py`:
    1. copiar o mestre;
    2. trocar a grama dele pelo bloco `EZ_Grama_Pesos` de `Tools/Mundo/criar_grama_mundo.py`;
    3. clima por `BreakMaterialAttributes`, com o código de `Tools/Clima/clima_terreno.py`;
    4. aplicar no `L_Eclipse_Mundo` com `voltar`.
- **Atenção:** outras sessões do Claude usam o mesmo editor ao mesmo tempo (NPCs MetaHuman, prédios cyberpunk, calça do
  Kael). Não parar o PIE delas; editar assets só com o editor livre.

# Estado anterior · 2026-12-06
- **2026-12-12, madrugada:**
  - **Megascans:** as 21 superfícies baixadas em 2K para `/Game/Fab/Megascans/Surfaces` (lista em `Docs/sistemas/PACOTES_FAB.md`).
## Fase 1 do prompt mestre: mundo de 30 km (2026-12-12, 23:40) — onde parou
- **Pedido:** `pedidos/2026-12-12-fase1-mundo20k.md`. **Relatório:** `Docs/eclipse-zero/FASE_1_RELATORIO.md`.
- **O jogo abre o `L_Eclipse_Mundo_30k`:** 29.972 m de lado, um terreno com quad de 4 m, 900 proxies, 637.889 plantas,
  3.089 animais, streaming 252 m / 1.536 m e HLOD com 283 atores.
  - Desliga com `bEnableWorldExpansion=False` (`Config/DefaultGame.ini`).
  - O 20k (`L_Eclipse_Mundo_20k`) fica de reserva até o 30k ser aprovado.
- **Testado no jogo standalone:** o menu → novo jogo abre o 30k (24,8 s), e o Continuar carrega o save do clássico sem
  teleportar.
- **Pendente:**
  - FPS (N2): precisa de uma vaga com o editor FECHADO, porque o jogo no 30k usa mais de 11 GB. Comandos no relatório,
    seção 5.
  - Commit da fase.
  - Aprovação da Fase 2.
- **Roteiro:** `MUNDO=30k bash Tools/Mundo/fase1_mundo.sh dados|editor|hlod|build`.
  - Para sozinho se a folga de memória cair abaixo de 6 GB.
  - Retoma com `DESDE=NN`; foram 3 reinícios do editor na criação do 30k.
- **Fila do editor:** devolvido às 23:25 ("ok céu" para local_4ff62a8a). O coordenador é local_f05817c4.

    - Falta gravar em disco e limitar a 1024: `Tools/Fab/megascans_pos_importacao.py aplicar`, com o PIE desligado.
    - Um vigia em segundo plano ia rodar isso quando o PIE de outra sessão desligasse; conferir com `verificar`.
  - **MW Landscape Auto Material:** já estava instalado (`Content/MWLandscapeAutoMaterial`).
  - **Git:**
    - local, com LFS;
    - `main` = base (commit 1468708);
    - `feature/eclipse-zero-expansao-mundo` = relatório da Fase 0 (88b15cd);
    - remoto `origin` público; os dois ramos foram enviados em 2026-12-12, com a aprovação do usuário.
    - Credencial: o `gh` foi configurado só neste repositório (`credential.https://github.com.helper`).
    - Não trocar de branch: as outras sessões usam a mesma pasta.
  - Próximo: ligar as superfícies ao jogo (camadas do terreno com o Advanced/MW Auto Material, muros e telhados das
    cidades), com o editor livre.

## Sessão 2026-12-11 (Kael: mãos + inventário) — onde parou
- **Só a mão MetaHuman: FEITO.** As fotos no jogo (`Docs/Evidencias/Kael_Luvas/maos_camadas_folha.png`, `maos_antes_depois_*.png`)
  mostraram que a máscara de cor de vértice da manopla `Armored_Gauntlet_fix` NÃO esconde mais a mão dela no jogo: os
  dedos ~4 cm maiores apareciam por cima da luva MetaHuman. A manopla saiu da ficha `DA_Hero_Kael_V2` (agora 7 peças).
  A malha não foi apagada. Reverter: `Tools/ArmorPipeline/ue_so_mao_mh.py voltar` (backup em
  `Saved/Backups/so_mao_mh_2026-12-11/`).
- **Inventário com tirar/vestir armadura: FEITO, compilado (Build.bat Succeeded) e testado no PIE.** Teclas B e I; título
  INVENTÁRIO; coluna ARMADURA com o Elmo, cada peça da ficha ([VESTIDA]/[ TIRADA ]) e VESTIR TUDO/TIRAR TUDO. O manto pausa
  o tecido enquanto está tirado. O corpo MetaHuman só aparece quando sai uma peça da nova lista `SkinLayerArmorPieces`
  (subarmadura, calça, botas, luvas). As peças tiradas ficam no save (versão 7). Teste:
  `Tools/ArmorPipeline/teste_inventario_armadura.py` (status em `Saved/ArmorPipeline/inventario/status.json`: os 11 passos
  corretos). Backup do C++ em `Saved/Backups/inventario_armadura_2026-12-11/`.
- **Falta:** refazer as fotos do inventário iluminadas (o teste já põe a câmera do lado do sol; as de
  `Docs/Evidencias/Kael_Inventario/` saíram em silhueta). Conferir de perto se aparece pele do corpo atravessando a
  subarmadura com a calça ou as luvas tiradas. A sessão separada "calça fantasy_pants × tassets" continua a P1 da calça.

## Sessão 2026-12-06 (Kael: céu + capa) — onde parou
- **Céu: 6 astros visíveis de dia e de noite** no `L_Eclipse_Mundo` (pedido "não consigo ver as luas e planetas");
  órbitas sem colisão (1000 h). Doc `Docs/sistemas/DOCUMENTACAO_SISTEMA_ORBITAL.md` §10. Pendentes: brilho da lava,
  decisão de arte do dia pálido (perspectiva aérea), estrelas.
- **Capa do Kael (P0 da lista do usuário): FEITA e testada no herói jogável.** Cópia `Manto_do_Abismo_Rachado_fix`
  (solta, 6 cm do corpo, laterais atrás, gola presa só na nuca, pesos sem pelve/braços, abas internas ocultas por máscara),
  tecido `tecido/manto_fix.json` (Max Distance 0→30 cm, Backstop só nas normais para fora, amortecimento 0,3, gravidade
  0,6), já na `DA_Hero_Kael_V2`. Fotos antes/depois e corrida/giro/parada em `Docs/Evidencias/Kael_Tecido/`. Reverter:
  `ue_trocar_manto_fix.py voltar`. Falta conferir o balanço jogando com o editor em foco (o teste rodou a ~2 quadros/s).
  Medição: tassets do `Fantasy_Armor` não atravessam calça/corpo (0 em repouso; 3/20.924 pontos a 1,9 cm com a coxa a
  45°) — as "placas atravessando as coxas" eram as abas do manto antigo.
- **Luvas (P1): FEITAS e testadas no jogo** — escolha do usuário "mão MetaHuman + luva": manopla `Armored_Gauntlet_fix` só com
  o bracelete visível (máscara) + peça `Luvas_MetaHuman` (mão real do corpo, couro escuro com veias azuis). Ficha com 8 peças.
  Reverter: `ue_luvas_mh.py voltar`. Detalhes em `Docs/sistemas/KAEL_METAHUMAN.md` (Luvas e elmo).
- **Elmo: FEITO** — pedido "só ele surgindo já tá bom": sem animação de mãos (`HelmetAnim` vazio), materializa e evapora com
  `NS_Kael_Elmo_Evaporar`. Reverter: `ue_elmo_sem_anim.py voltar`.
- **Espada nas costas (P2): FEITA e testada no jogo.** `WeaponBackTransform` do DA: cabo 6,7 cm mais para trás e ponta
  inclinada 4° para trás (socket `Sword_Back` intacto). Folga mínima: manto −16,1 → 4,0 cm, ombreiras 1,3 → 11,0 cm.
  Fotos antes/depois em `Docs/Evidencias/Kael_Espada/espada_antes_depois_*.png`. Reverter: `ue_espada_costas_fix.py voltar`.
  **Colisão manto × espada: FEITA** — cápsula `Espada_Costas` (corpo novo `spine_05`) no `PHYS_Kael_Manto_Colisao`; na parada
  brusca o manto não cobre mais a lâmina. Reverter: `ue_capsula_manto_espada.py voltar`. Detalhes em
  `Docs/sistemas/DOCUMENTACAO_RIG_ARMADURA_E_ESPADA_KAEL.md` (fim da seção de sockets).
- **Calça × tassets (P1): EM ANDAMENTO (2026-12-11).** Nas poses reais da corrida a calça fura os tassets do `Fantasy_Armor`
  (3.959 pontos em 18 quadros, até 7,4 cm). Cópia `fantasy_pants_fix` (só pesos, 100 % dos tris) reduz para 856 (máx. 5,2 cm);
  ainda NÃO importada nem na ficha. Usuário apontou "objeto entre as pernas": a calça tem membrana entre as coxas até ~51 cm
  (`Saved/ArmorPipeline/calca/entre_pernas.json`). Passos e scripts: `Docs/sistemas/DOCUMENTACAO_RIG_ARMADURA_E_ESPADA_KAEL.md`
  (a escrever) e nota `calca_tassets_2026-12-11.md` na pasta de notas das sessões.
- **Fila da lista do usuário:** P1 saia/tassets (os tassets do `Fantasy_Armor` já são 100 % coxa; investigar a calça
  `fantasy_pants`, que usa ossos corretivos), P1 emissivo unificado (o emissivo vem do azul da textura; peça sem azul não
  brilha — decisão de arte), P2 testes de animação (pulo).
  Ainda: coldre e animação de sacar/guardar do v2 (hoje a troca é instantânea), efeitos de poder, câmera do controle.
- **Atenção PIE:** com a janela do editor minimizada o mundo do PIE não avança (tempo 0,0, sem animação); restaurar a janela
  sem foco antes de testar. O ponto `ez.IrPara 12889 -19420` agora fica na sombra das muralhas novas: fotos em `9130 -18052`.

## Pendências de todos os prompts (levantadas em 2026-12-05, na ordem de execução)
Fontes: histórico da sessão (prompts colados e enfileirados), `Docs/prompts/*.md`, `Docs/Tarefas/TAREFAS_MESTRE.md`.
- **Decisões do usuário (2026-12-05):** texturas 4K só no Kael (armadura, espada, coldre), NPCs/inimigos 2048,
  props/cenário 1024; sockets `hand_r_sword` e `sword_holster` só na malha do corpo do Kael v2 (esqueleto
  compartilhado não muda); cabelo = o encaracolado do Kael antigo, cor natural; golpe com a espada guardada saca
  automático e a tecla R saca/guarda. Meshy (créditos) e escala da cabeça só com autorização. O `Docs/DECISOES.md` foi
  desfeito a pedido do usuário: as decisões ficam aqui.
- **0. Compilação completa: FEITA** (05/12 15:39, Build.bat Succeeded; antes a DLL era de 04/12 e
  `EZHeroCharacter.cpp`/`EZAppearanceComponent.cpp` só tinham ido por Live Coding).
- **Prompt de 12 etapas (o mais recente; manda na ordem; absorve as etapas 3–7 do prompt de rig/espada):**
  2 memória de vídeo — FEITOS: LODs extras nas 8 malhas de multidão (LOD0 intacta); limites de textura
  (`Tools/VRAM/limites_textura.py`, 121 texturas, volta com `voltar`); Nanite já cobria 162 de 197 malhas (as 35 sem são
  folhagem leve, máx. 28 mil tri); medida na praça Aurora e no campo (BUGS_E_SOLUCOES, "Video memory has been
  exhausted"; fotos `Docs/Evidencias/Antes_Depois/vram_*_depois.png`). **Falta: skin cache das multidões** (~2 GB em
  LOD0 de NPCs/lobos fora da tela; aguarda o usuário escolher a correção) · 3 sockets `hand_r_sword`/`sword_holster` ·
  4 mão fechada nos golpes (camada de dedos; Corte Arcano, Lâmina e Avanço Dimensional) · 5 sombra do jogador e motion
  blur · 6 cabelo encaracolado · 7 materiais da armadura · 8 pele, pescoço e gola · 9 rim light, braseiro e grading ·
  10 cenário da cidade · 11 idles, R sacar/guardar com montages e AnimNotify, coldre visível · 12 testes antes/depois
  (inclui os testes A–F do prompt de rig) e documentação.
- **Depois, fila anterior na ordem em que chegou:** `Docs/prompts/PROMPTS_MAO_PLANETAS_CASTELO.md` (1 hand rig completo
  em todos os jogáveis, 2 planetas no céu, 3 Castelo Real de Aurora) → refinamento AAA (custo da Explosão Arcana, P2
  muralhas — **aplicado em Aurora em 2026-12-06** (4 lados da praça e do bairro), falta levar às outras cidades —, P3
  cyberpunk, P4 cidade abandonada — **lote 1 (cbp_6 + bloco_17) TROCADO no mundo em 2026-12-11**
  (aprovado: lotes, textura ≤1024; backup em Saved/Backups/predios_hd); lotes 2 e 3 com GLBs prontos, falta importar;
  ver DOCUMENTACAO_REFINAMENTO_VISUAL_AAA §5.7) → tecido (LOD/desempenho, outros
  heróis) → central de tarefas `Docs/Tarefas/TAREFAS_MESTRE.md` (parada em 27/11).

## Sessão 2026-12-05 — RIG, ARMADURA, MÃOS E ESPADA DO KAEL v2 (prompt mestre novo, prioridade)
- Prompts: `Docs/prompts/KAEL_RIG_ARMADURA_ESPADA.md` (mestre) + `Docs/prompts/KAEL_ESPADA_COLDRE.md` (espada + coldre do Desktop).
- **Auditoria FEITA, relatório de causas em `Docs/sistemas/DOCUMENTACAO_RIG_ARMADURA_E_ESPADA_KAEL.md`.** Causas: peças rígidas
  com pesos de pele + ossos corretivos do MetaHuman (95–100 % dos vértices misturados); transformações da espada do `kael_rig`
  reaproveitadas no MetaHuman (espada na cintura/perna); sem pose de empunhadura (Single Node, sem dedos); mão esquerda
  20–25 cm à frente no idle (animação redirecionada); saque/guarda ausentes na v2. Elmo rígido (100 % `head`).
- Feito sem mexer no existente: 29 animações do Kael redirecionadas para o MetaHuman (`RTG_Kael_MetaHuman`,
  `/Game/EclipseZero/Animations/Kael/Espada_MH/*_MH`); espada (741.504 tri) e coldre (1.499.740 tri) pré-processados no
  Blender (`Tools/SwordHolster/preprocessar.py`, `Data/SwordHolster/`).
- Decisões do usuário: plano aprovado; espada nova **no coldre, vertical, no centro das costas**, ~100 cm; coldre por cima
  do manto (manto preso sob as alças).
- **Etapa 1 (pesos rígidos) FEITA e validada no PIE** (peitoral, ombreiras, manoplas, botas; 0 vértices movidos; backups em
  `Saved/ArmorPipeline/backup_pesos/`). Evidências: `Docs/Evidencias/Kael_Rig_Auditoria/pesos_antes_depois.png`,
  `pesos_rigidos_closes.png`, `jogo_limites_folha.png`.
- Corrigido no caminho: peças cortadas nos closes (limites de culling) em `EZHeroCharacter.cpp`/`EZAppearanceComponent.cpp`
  **por Live Coding — fazer a compilação completa (Build.bat, editor fechado) antes de reabrir o editor.**
- Testes no estúdio: editor não pode estar minimizado (`pie.py estado` → `PIE_TEMPO`); rodar `ue_armadura_estudio.py seguir`
  a cada PIE novo.
- **Etapa 2 (sockets) FEITA e validada no jogo, já com a espada nova** (`SM_Kael_Sword`, Nanite, 741.504 tri,
  `M_Frostmourne_Master`/`MI_Sword`): sockets `Sword_Grip_R` (hand_r) e `Sword_Back` (spine_05, provisório até o coldre) na
  malha do corpo; `DA_Hero_Kael_V2` aponta para eles; `DrawnBlend` 0/1 pelo C++ (Live Coding). Medido no PIE: cabo na palma,
  guarda 8 cm além do indicador; ponta nas costas a 80 cm do chão. Detalhes: §6 do relatório; scripts em
  `Tools/SwordHolster/`; evidências `Docs/Evidencias/Kael_Espada/jogo_*`.
- **Próximo:** etapa 3 (poses de mão: relaxada + empunhadura, camada de dedos) → idle → sacar/guardar → coldre → testes A–F.

## Sessão 2026-12-04 — KAEL v2 (corpo inteiro MetaHuman) + armaduras Meshy
- **Feito e testado no PIE (estúdio `L_Estudio_Retrato`):** `MHC_Kael_Veyron_Corpo` (cópia; original intacto): corpo
  187 cm musculoso, cabelo espetado **preto**, barba cheia, mão com 108 ossos; vestido com Fantasy Armor + fantasy_pants
  + Botas Alta-Fenda (100 % dos triângulos, Nanite, veias azuis emissivas), acompanhando andar e golpe.
  Fotos: `Docs/Evidencias/Kael_Rosto/kael_v2_armadura_folha.png`. Detalhes: `Docs/sistemas/KAEL_METAHUMAN.md` (Kael v2).
- **Armadura completa no Kael v2, testada no PIE (estúdio):** peitoral, calça, botas (par), manoplas (par) e manto,
  100 % dos triângulos, acompanhando andar e golpe; veias em `EmissiveIntensity` 0,6. Cintura fechada, botas cobrindo
  o pé (cano até o joelho). Foto: `Docs/Evidencias/Kael_Rosto/kael_v2_armadura_folha.png`.
- 2026-12-04/05: o editor caiu por falta de VRAM (reaberto); 64 pedaços do terreno do `L_Eclipse_Mundo` ficaram sujos
  por um "Compilar tudo" do terreno (grama/materiais físicos) e foram **salvos com a aprovação do usuário**.
- Sessão das muralhas (P2) parou pelo limite de uso antes de reimportar o kit; retomada e concluída até a área de
  comparação no mesmo dia (ver abaixo).
- **2026-12-05 — tecido no manto (protótipo do prompt `Docs/prompts/FISICA_ROUPAS_CHAOS_CLOTH.md`):** manto do Kael v2
  simulando com Chaos Cloth e **validado em movimento real no PIE** (andar, correr, giro, parada, salto, esquiva, golpes;
  `Tools/ArmorPipeline/teste_movimento_tecido.py`, preset v2 mais pesado). C++ novo
  `Source/EclipseZero/Armor/EZClothLibrary` (cria tecido da seção + preset), preset `Tools/ArmorPipeline/tecido/manto_pesado.json`.
  Doc: `Docs/sistemas/DOCUMENTACAO_FISICA_DAS_ROUPAS_CHAOS_CLOTH.md` (falta: herói jogável, vento, LOD, outros heróis).
- Kael v2 completo no estúdio (PIE): camisa por baixo, peitoral, calça, botas, manoplas, Tassete (braços), manto com tecido e
  elmo (cabelo escondido). Fotos `Docs/Evidencias/Kael_Rosto/kael_v2_completo_folha.png` e `kael_v2_elmo_final.png`.
  **Kael v2 é o herói jogável** (`DA_Hero_Kael_V2`, `BP_Hero_Kael`): armadura modular + manto com tecido + **elmo na tecla H com
  animação**; testado no PIE do `L_Eclipse_Mundo` (parado, elmo, corrida). Fichas antigas: `?Hero=Kael_MH`, `?Hero=Kael_Classico`.
  **Falta:** redirecionar poderes e sacar/guardar espada para o MetaHuman (hoje desligados no v2), calibrar a espada,
  qualidade/desempenho do tecido, outros heróis. **Vento no tecido feito** (`UpdateClothWind`, `ez.Vento`).
- Botas: pé alargado (`alargar_pe` no encaixe) — a bota esquerda não fechava o pé; agora fecha dos dois lados.
- **Falta / decisões do usuário:** validar o tecido em todas as situações + vento; subarmadura/elmo (opcionais); levar ao herói do jogo (slots de armadura no C++ + animações do Kael redirecionadas para
  `metahuman_base_skel`); roupa da ficha (henley/cargo/coturno) não existe no Creator; git.
- **2026-12-05 — P2 muralhas: kit na área de comparação, AGUARDANDO APROVAÇÃO.**
  - **Onde está:** `L_Eclipse_Mundo`, x = 200 m, y = −360 m, ao norte de Aurora (−Y = norte); tag `EZ_TesteAAA_Muralha`.
  - **O que tem:**
    - réplica da muralha atual (cubo + `M_EZCor` quase preto);
    - kit novo: reta, contraforte, torre redonda, portão com folhas e grade;
    - 2 tochas de teste em cada lado.
  - **Assets:** `/Game/EclipseZero/Buildings/Muralhas/` (6 malhas Nanite, materiais `M_EZ_PedraMuralha` e
    `M_EZ_SuperficiePBR` + 6 MIs; 4,4 MB, sem textura nova).
  - **Evidência:** fotos de manhã, tarde, noite e chuva em `Docs/Evidencias/Muralhas_AAA/`; custo ≤ 0,5 ms de GPU.
    Detalhes em `Docs/sistemas/DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md` §4.
  - **Achado:** faces verticais na sombra ficam quase pretas em todo o mundo (sol quase a pino ao meio-dia, pouca luz
    de céu). Revisar a luz de céu/GI à parte.
- **2026-12-06 — P2 muralhas APLICADAS em Aurora** (aprovado pelo usuário; ele pediu também o lado sul fechado).
  - **No mapa:** 68 peças do kit (tag `EZ_Muralha_Aurora`, pasta `EclipseZero/Aurora/Muralhas`): 45 retas, 6 torres,
    13 contrafortes, 4 portões abertos (2 no leste da praça, 1 no sul da praça na rua até Carmesin, 1 no sul do bairro
    na rua de ligação). Praça e bairro fechados nos 4 lados.
  - **Muros antigos:** as 8 caixas dos `EZCityBlock` ficam neutralizadas (não removidas: o script de pisos usa
    índices); backup `Saved/bak_muralhas/muros_aurora_original.json`; desfazer com
    `Tools/Muralhas/aplicar_muralhas_aurora.py desfazer`. **Se o `construir_cidade.py` rodar de novo, rodar
    `aplicar_muralhas_aurora.py aplicar` depois.**
  - **Testado no PIE:** colisão 45/45 muros e 12/12 travessias de portão; fotos antes/depois de manhã e de tarde em
    `Docs/Evidencias/Muralhas_AAA/Aurora/`; kit sem custo mensurável (escondido × visível). Detalhes em
    `Docs/sistemas/DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md` §4.7.
  - **Falta:** pedra molhada na chuva, tochas de verdade nos portões, kit nas outras cidades, luz de céu/GI.
- Fila depois disso: espada + coldre, planetas, Castelo Real de Aurora, P3 cyberpunk, P4 cidade, custo da Explosão.

## Sessão 2026-11-29/30 — REFINAMENTO VISUAL AAA (prompt novo, prioridade sobre a fila antiga)
- Prompt: [Docs/prompts/REFINAMENTO_VISUAL_AAA.md](Docs/prompts/REFINAMENTO_VISUAL_AAA.md). Relatório e andamento:
  [Docs/sistemas/DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md](Docs/sistemas/DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md).
- **Auditoria FEITA** (§1): muralhas de Aurora = cubo do motor esticado + cor chapada (`M_EZ_Cor`); torres cyberpunk =
  modelos de IA do web, 1024² para 30 m (~32 px/m), sem normal map em metade; Carmesin igual em escala menor; poderes sem
  animação própria e com golpes de 0,3–0,9 s. Ferramentas `Tools/Auditoria/*.py`, dados `Saved/auditoria_aaa/`.
- **P1 poderes FEITO** (§3): magia AZUL, 4 fases por poder, 6 animações novas, 4 Niagara + 3 materiais, `AEZPowerFx`,
  onda com volume/rastro/fragmentação, Retorno cinematográfico de 3 s. Fotos `Saved/Screenshots/Poderes/*_Ns.png`.
- **ABERTO:** Explosão Arcana cara no editor (GPU mediana 52–94 ms, VRAM +1,7 GB) → investigar antes de seguir;
  coluna do Retorno estourando; aprovação visual do usuário.
- **PRÓXIMO:** P2 muralhas (kit modular com geometria real + PBR, área de comparação antes de aplicar) → P3 cyberpunk →
  P4 cidade abandonada (decidir: remodelar no Blender ou usar SoulCity/OvergrownFactory já no projeto).
- Fila antiga (correr e pular, peças medievais, NPC Bento) fica depois do refinamento.

## Sessão 2026-11-29 (noite) — PODERES DO KAEL FEITOS
- **4 poderes + barra com ícones: compilados e testados no PIE do L_Eclipse_Mundo.** Doc completo:
  [Docs/sistemas/DOCUMENTACAO_PODERES_MAGICOS_KAEL.md](Docs/sistemas/DOCUMENTACAO_PODERES_MAGICOS_KAEL.md) §6–11.
  - 1 Corte Arcano, 2 Lâmina Dimensional, 3 Explosão Arcana, 4 Avanço Dimensional, T Retorno à Aurora.
  - Dano, energia, recarga, sem energia, parede no Avanço e cancelamento do Retorno conferidos (tabela §8).
  - Ícones azuis desenhados por código (pedido do usuário com imagem de referência):
    `Tools/UI/gerar_icones_poderes.py` → `/Game/EclipseZero/UI/Poderes/T_Poder_*`.
  - Fotos: `Saved/Screenshots/Poderes/` (câmera lenta: `Tools/Testes/foto_poder.sh`).
  - Corrigido no caminho: arco da onda de lado (UV do Plane), luzes rosa fortes, esferas gigantes, onda que morria
    no morro e componentes Static animados (picos de GPU; mesma correção no `EZLightColumn` dos portais).
- **PENDENTE dos poderes (menor):**
  - ~1 em cada 3 Explosões/Lâminas ainda redesenha o cache de sombras no editor (36–54 ms num quadro; mediana igual);
    próximo passo: criar os efeitos com spawn adiado ou reaproveitar atores, e medir no jogo empacotado;
  - na liberação da Explosão aparece o anel azul-claro original da Ruptura de Plasma junto do círculo dourado;
  - animações próprias de magia (hoje usa os golpes `volt`/`storm`/`plasma`); árvore de habilidades (`bUnlockAll`).
- **AVISO do editor:** memória de vídeo ~1 GB acima do orçamento no PIE ("Video memory has been exhausted"); medidas de
  GPU no editor oscilam (base 20 → 37 ms ao longo da sessão). Medir no empacotado.
- **PRÓXIMO da fila:** correr e pular → peças medievais na Aurora → muralhas → NPC Bento.

## Sessão 2026-11-29 (tarde) — fila atual
1. **FEITO: terreno, vegetação e estruturas flutuantes**, no mapa do jogo L_Eclipse_Mundo.
   - Prompt: [Docs/prompts/TERRENO_VEGETACAO_ESTRUTURAS.md](Docs/prompts/TERRENO_VEGETACAO_ESTRUTURAS.md).
   - Doc: [Docs/sistemas/TERRENO_VEGETACAO_ESTRUTURAS.md](Docs/sistemas/TERRENO_VEGETACAO_ESTRUTURAS.md).
   - FEITO:
     - varredura dos 1546 atores;
     - 345 estruturas flutuando/enterradas corrigidas (origem: Z = altura da malha);
     - árvores Web e kit simples trocados por espécies realistas (25 espalhadores + 20 avulsas);
     - grama (Landscape Grass + máscara de exclusão) criada.
   - Também FEITO:
     - grama visível no jogo (Aurora, Velmora, Carmesin) com chão mais verde;
     - vegetação invadindo Carmesin (3692 instâncias);
     - 77 HLOD reconstruídos.
   - Também FEITO (pedido "hera e textura antes"):
     - 278 heras em 59 ruínas;
     - chão com textura (grama, terra, terra com pedras) sob o clima.
   - Também FEITO (pedido "ajustar mais o terreno"):
     - caminhos de terra entre as cidades;
     - flores silvestres;
     - rochas na escala certa;
     - tocos trocados;
     - encostas em pedra cinza;
     - custo igual ao anterior.
   - FALTA (menor): medir no jogo empacotado.
   - PRÓXIMO: ~~poderes do Kael~~ (feito, ver acima) → correr e pular.
   - Regra do usuário: tudo no **jogo normal** (L_Eclipse_Mundo), não em fase de teste.
2. **Portais + Retorno à Aurora: FEITOS e TESTADOS no PIE.**
   - Doc: [Docs/sistemas/DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md](Docs/sistemas/DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md).
   - Maiúsculas acentuadas (`FText::ToUpper`) compiladas em 2026-11-29.
3. Depois: poderes do Kael (4 nomes novos sobre a mecânica do original) → correr e pular → peças medievais na Aurora
   → muralhas → NPC Bento.

## Sessão 2026-11-29 — onde parou
- **Peças modulares (P4) FEITAS e APLICADAS na Metrópole (2 mapas), testadas no PIE.** Detalhes em
  [Docs/sistemas/PAVIMENTACAO_CIDADES.md](Docs/sistemas/PAVIMENTACAO_CIDADES.md), seção P4.
  - 8 peças geradas no Blender (4 medievais, 4 cyberpunk). Escadas sem Nanite (com Nanite a colisão virava um bloco).
  - Demo na `L_Demo_Pisos`, já dentro do `Demo_Chao`. Colisão conferida: degrau do topo e plataformas a 50,2 cm.
  - C++ novo: `AEZPieceInstancer` (HISM, com materiais por slot).
  - Na Metrópole (`Tools/Pisos/aplicar_pecas_metropole.py [desfazer] [mapa=8k]`):
    - ~2000 meio-fios técnicos e ~2000 canaletas com grade no contorno das 9 zonas;
    - contorno de neon virou LED rente ao piso;
    - 154 tampas;
    - 2 plataformas de carga com degraus técnicos no Distrito Industrial;
    - concreto escurecido só lá.
  - Custo de GPU: +0,07 ms.
- **PORTAIS + PODERES DO KAEL: auditoria FEITA (2026-11-29), nada alterado.** Prompt em
  [Docs/prompts/PORTAIS_E_PODERES_KAEL.md](Docs/prompts/PORTAIS_E_PODERES_KAEL.md). Relatórios:
  - [Docs/sistemas/DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md](Docs/sistemas/DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md);
  - [Docs/sistemas/DOCUMENTACAO_PODERES_MAGICOS_KAEL.md](Docs/sistemas/DOCUMENTACAO_PODERES_MAGICOS_KAEL.md).
  - O original já tem:
    - portais (placa roxa no centro das zonas `portal`; ativa ao entrar; viagem pelo mapa);
    - o Retorno à Aurora (tecla T, canalização de 1,2 s, sem custo nem recarga);
    - 11 habilidades ativas com energia e recarga. Na Unreal os golpes estão na `DT_Attacks`, mas falta o sistema
      que dispara.
  - Bases visuais do original: `arco_braseiros` (já importado) e `arco_neon`.
  - Decisões do usuário (2026-11-29):
    - Metrópole: portal só na Praça Central;
    - Retorno à Aurora: 25 de energia e 90 s de recarga;
    - poderes com os nomes novos sobre a mecânica do original.
  - Próximo: A1–A6 (rede de portais), B0 (Retorno), poderes.
- **Depois de portais e poderes do Kael (pedido do usuário, 2026-11-29):** CRIAR A MOVIMENTAÇÃO DE CORRER E PULAR.
- **Depois:**
  - peças medievais na Aurora;
  - muralhas e portões;
  - NPC Bento com MetaHuman;
  - decisões 2–4 dos MetaHumans pendentes com o usuário.

## Sessão 2026-11-28 — onde parou
- **Pavimentação das cidades (prompts 01–04, em andamento)** — [Docs/sistemas/PAVIMENTACAO_CIDADES.md](Docs/sistemas/PAVIMENTACAO_CIDADES.md).
  Feito e testado no PIE: 9 pisos medievais 2K gerados de geometria real no Blender (`Tools/Blender/gerar_pisos.py`),
  mestre `M_EZ_Piso` (Nanite Tessellation = relevo real, poças nas juntas/depressões, ondulação, secagem, neve, musgo),
  nível de demonstração `L_Demo_Pisos`. Medievais ajustados e APLICADOS na Aurora (praça em lajes, caminhos em espinha,
  bairro em paralelepípedo; `Tools/Pisos/aplicar_pisos_aurora.py [desfazer]`; rodar de novo se reconstruir a Aurora).
  Pisos CYBERPUNK (8, com metal e linhas de guia emissivas) FEITOS na demo e testados com neon na chuva.
  Cyberpunk APLICADO na Metrópole (2 mapas; `Tools/Pisos/aplicar_pisos_metropole.py [desfazer] [mapa=8k]`).
  Próximo: peças (meio-fio, degraus, canaleta), decais, Velmora; depois muralhas e NPC Bento. **Muralhas e portões:
  começar DEPOIS da pavimentação** (pedido do usuário; prompt em `Docs/prompts/MURALHAS_E_PORTOES.md`).
  NPCs MetaHuman: auditoria FEITA (Docs/sistemas/DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md). Usuário APROVOU o protótipo
  com o Bento usando MetaHuman — fazer DEPOIS da pavimentação (2026-11-28).
- **NPCs MetaHuman (prompt-mestre): Etapa 1 (auditoria) feita, nada alterado no projeto** —
  [Docs/sistemas/DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md](Docs/sistemas/DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md),
  dados em `Data/Mundo/auditoria_npcs_metahuman.json` (`Tools/Mundo/auditar_npcs_metahuman.py`, sem editor). Original:
  104 NPCs em 30 zonas, 91 com voz (596 falas). Unreal: 86 atores (61 personagens), 0 MetaHuman, 14 duplicados, 29
  corpos de gênero trocado, sem NavMesh. Aguarda o usuário: aprovar a Etapa 2 (protótipo: Bento, o taverneiro),
  escolher a origem das roupas, liberar/colar o tutorial da Epic.
- **Clima mudando o mundo (prompt-mestre do céu/clima; prioridade do usuário)** — auditoria, diagnóstico, plano e
  progresso em [Docs/sistemas/DOCUMENTACAO_SISTEMA_CLIMATICO_E_CEU.md](Docs/sistemas/DOCUMENTACAO_SISTEMA_CLIMATICO_E_CEU.md).
  Fato-chave: o jogo abre o `L_Eclipse_Mundo` (2 km, Aurora/Velmora); o mapa de 8 km só tem a Metrópole subterrânea.
  Feito e testado no PIE: cidade molhando (M_EZCor, cópia M_GLTF_EZ com 141 MIs reparentadas, M_Terreno_Floresta),
  poças que secam depois da rua, interiores da Aurora abrigados (zona nova), raio visível em C++
  (`AEZLightningBolt`), trovão com atraso pela distância (sons derivados do thunder.mp3 do original), vento forte com
  som, bandeiras tremulando (2 de parede no distrito, 2 estandartes de rua). Teste completo na mesma câmera: seca →
  encharcada em 75 s → raios a 0,7/1,5/3 km → secando (1 min: poças; 2,5 min: rua seca; 5,5 min: tudo seco).
  Bug corrigido: manchas de "neve" com neve 0 (terreno e cidade). Pendente da área: Data Asset/save, benchmark.
- **Sacar e guardar v5 LIGADOS e TESTADOS NO JOGO (2026-11-28, noite)** (pedido "animação de guardar e pegar espada
  ainda errada"; o usuário decidiu: espada continua nas COSTAS). `Tools/Animacao/gerar_sacar_guardar.py` gerou
  `A_Kael_sacar_espada` (1,0 s, pega aos 0,40 s) e `A_Kael_guardar_espada_v5` (1,4 s, engate aos 0,62 s);
  `Tools/Animacao/ligar_sacar_guardar.py` ligou as duas nas fichas `DA_Hero_Kael_MH` e `DA_Hero_Kael`
  (DrawAnim/DrawAttachTime 0,4, SheatheAnim/SheatheAttachTime 0,62). C++ (`EZHeroCharacter`): com a espada nas costas,
  golpe leve/pesado primeiro toca o SACAR, prende a arma na mão na pega e solta o golpe guardado 0,12 s depois
  (`StartDraw`, `PendingAttack`); inimigo chegando também saca com a animação. Teste com a tecla de verdade
  (`Tools/Testes/apertar.py LightAttack`, injeta no Enhanced Input): sacar → arma na mão aos 0,4 s → Attack_C_Fast
  (`Docs/Evidencias/Sacar_v5/folha_sacar_v5.png`, `zoom_pega.png`: mão sobe por cima do ombro até o cabo). Guardar v5
  de lado e de trás: espada desce na diagonal alinhada com a bainha, entra reta, mão solta no fim
  (`Docs/Evidencias/Guardar_v5/folha_guardar_v5*.png`). Filmar: `Tools/Testes/filmar_sacar.sh` e `filmar_guardar.sh`.
  Não verificado de perto: o fechar dos dedos na pega do sacar (fotos escuras) — é o "continuar ajustando dedo".
- **Cabelo com vento LIGADO e TESTADO** (`AEZHeroCharacter::UpdateHairWind`, 10 Hz, só grooms `Hair_*`; simulação
  ligada no asset do groom Broccoli Fade, backup `Saved/bak_dedos/*.antes_simulacao`). Medido
  (`Tools/Testes/cabelo_vento.py`): limpo ≈ 1,1 m/s de ar no cabelo, tempestade ≈ 9 m/s; sobrancelha, barba, bigode e
  cílios sem simulação (presos ao rosto). Fotos: o contorno do cabelo muda quadro a quadro na tempestade (corte curto
  e cacheado: movimento sutil) — `Docs/Evidencias/Cabelo_vento/zoom_cabelo_tempestade.png`.
- **Editor travado em "Restaurar Pacotes"** depois de matar o processo: resolvido movendo o registro (ver BUGS).
- **Pendências feitas (2026-11-28, tarde)**:
  - Vegetação molhada/neve: `Tools/Clima/clima_vegetacao.py` aplicado em 10 mestres (arbustos GV, flores/grama
    StyleHex, Mobile44, amieiro, QuarrySlate, Overgrown ×2) e na cópia do mestre das Megaplants
    (`/Game/EclipseZero/Clima/MA_Foliage_Trees_EZ`; 9 instâncias religadas; o mestre do plugin não foi tocado).
    Materiais com "Use Material Attributes": Break → clima → Make, todos os outros pinos (WPO do vento) passam direto.
    Fotos na floresta de Velmora: seca / neve nas copas / molhada (`Docs/Evidencias/Clima/veg_folha.png`).
  - Metrópole v4 estava SEM salvar (só a v3 no mapa): reconstruída e conferida (moradores, bar, cofre na lista de
    atores do World Partition, nada sujo). Bar Pulso Neon e cofre fotografados por dentro
    (`Docs/Evidencias/Metropole/v4_interiores.png`).
  - Lobo Sombra Neon importado do original (`Tools/Import/importar_lobo_neon.py` → `BP_Enemy_LoboNeon`, 15 animações)
    e colocado nos acampamentos do Cofre Ômega (14 lobos; `v4_cofre_lobos.png`). Sentinela neon, executor e atirador
    seguem sem modelo (no original são variantes coloridas de drone/legionário/caçador, que não existem na Unreal).
- **Punho fechado no cabo (v2 da pegada, pedido "dedos ainda abertos, polegar errado")**: a mão estava na GUARDA da
  espada, não no cabo, e os dedos dobravam só 110–135°. `ajustar_pegada.py punho deslizar aplicar`: dedos com punho
  anatômico fixo (indicador 70/90/55°, médio 75/95/60, anelar 80/100/62, mínimo 85/100/65, polegar 35/40/30) e a
  espada deslizada 6,9 cm no próprio eixo até o centro do cabo (trecho estreito junto da guarda, achado pela geometria
  da malha) ficar sob os nós. Ajuste fino por dedo foi descartado: os ossos do Meshy têm tamanhos irregulares. Guardar
  agora `A_Kael_guardar_espada_v4`. Backups `Saved/bak_dedos/*.antes_punho`. No jogo: mão em punho abaixo da guarda
  (`Docs/Evidencias/Maos/punho_*`).
- **Pegada da espada ajustada** (pedido "ajustar a pegada"): medição (`Tools/Testes/medir_pegada.py`) mostrou o cabo
  passando pela base dos dedos e 31° fora do plano da palma (dedos fechavam no vazio, 4–7 cm do cabo).
  `Tools/Animacao/ajustar_pegada.py aplicar` girou a espada 31° na mão (cabo deitado na palma, 15° com a fileira de
  nós) e a empurrou 5 cm para a palma (WeaponHandTransform das 2 fichas; backup `Saved/bak_dedos/*.antes_pegada`);
  `ajustar_pegada.py dedos` escolheu ângulos distribuídos por dedo (`Saved/pegada.json`), gravados por
  `fechar_mao_kael.py todas` (que agora lê esse arquivo e usa o idle desarmado como referência). Resultado medido na
  animação: falanges a 1,7–2,8 cm do eixo (antes 4–7), polegar 1,2–1,7 cm por cima. Guardar regenerado como
  `A_Kael_guardar_espada_v3` (depende do encaixe) e ligado nas fichas. Conferido no jogo: mão fechada no cabo e lâmina
  natural na guarda e nos golpes (`Docs/Evidencias/Maos/pega2_*`).
- **Dedos do Kael** (pedido "fazer os dedos"): `Tools/Blender/rig_dedos_corpo.py` criou 15 ossos de dedo por mão no
  corpo original (nomes do manequim, mesmos do esqueleto) → `Data/Rigged/kael_rig_dedos.glb` → malha
  `/Game/EclipseZero/Characters/Heroes/Kael/Dedos/kael_rig_dedos` (mesmo esqueleto; `importar_dedos_kael.py ligar|voltar`;
  a ficha `DA_Hero_Kael_MH` agora usa ela; o `kael_rig` original intacto). `Tools/Animacao/fechar_mao_kael.py todas`
  gravou a mão direita fechada (dedos 75/85/55°, polegar 25/35/30°) em 25 animações com espada (guarda, golpes,
  habilidades, dash, corrida armada, variações de combate; no guardar v2 fecha até 0,62 s e abre até 0,8 s). Backups
  das animações em `Saved/bak_dedos/`. Conferido: mão em punho no editor (`Docs/Evidencias/Maos/ed_mao_guarda.png`);
  no jogo a mão envolve o cabo, mas as fotos estão escuras. Mão esquerda sem mudança (aberta).
- **Guardar a espada v2** (pedido "guarda todo torto / fica na pose de continuar segurando / dedos não seguram"):
  `A_Kael_guardar_espada_v2` (`Tools/Animacao/gerar_guardar_espada.py`): mão gira até o encaixe das costas (sem pulo
  na troca), corpo passa da guarda de combate para o idle desarmado depois do engate (0,62 s). Fichas apontam para a
  v2 (`ligar_idles_kael.py guardar=... tempo=0.62`). A v1 (`A_Kael_guardar_espada`) ficou com 260 quadros por uma
  regravação que quebrou no meio — não usar. **Locomoção com a espada guardada** = `BS_Idle_Walk_Run_Kael` (campo
  novo `StowedLocomotionBlendSpace` em C++, `Tools/Animacao/ligar_locomocao_guardada.py`); antes usava o conjunto
  Paragon/Kwang (braço de quem segura). Filmagem no jogo: `Tools/Testes/filmar_guardar.sh <pasta> [lado]`
  (`Docs/Evidencias/Guardar/`). **Dedos**: a malha original não tem peso nos ossos de dedo (mão = 1 osso); as mãos
  são de luva preta com dedos separados (`Docs/Evidencias/Maos/`) — próximo passo: pesar os dedos e pôr o fechar da
  mão nas animações com a espada.
- **Armadura do Kael (T-021): REVERTIDA a pedido do usuário** ("armadura toda quebrada, voltar pro original"). A ficha
  `DA_Hero_Kael_MH` usa de novo o `kael_rig` original (conferido no PIE). O trabalho fica guardado, sem uso:
  `Data/Kael/Armadura_Reduzida`, `Data/Rigged/kael_armadura_rig.glb`, `/Game/EclipseZero/Characters/Heroes/Kael/Armadura`,
  pipeline em `Docs/sistemas/ARMADURA_KAEL.md`. O esqueleto do Kael ganhou 30 ossos de dedo (thumb..pinky_01..03_l/r):
  inofensivo para a malha original. Problemas vistos pelo usuário: luva de ponta-cabeça (corrigido), dedos do corpo
  atravessando a luva, depois sem dedos (luva de meio-dedo), "toda quebrada" no jogo. Não retomar sem o usuário pedir.
- **Camisa tática**: só 2 imagens de referência (manga curta/longa, logo KAEL); não há modelo 3D.
- **Metrópole v4** (`construir_metropole.py`): 11 moradores do original (Praça: Raia, Vega, Dra. Lia, Kai, Brutus,
  Nova, Braga, Mercador; Mercado: Inês, Silas; bar: Kira), bar **Pulso Neon** (21 m, 31 móveis do original, portas
  Mercado ↔ bar), **Cofre Ômega** em 3 andares (43/46/49 m, portas Núcleo → 0 → 1 → 2 → Núcleo). Portas testadas
  (chega e fica abrigado); fotos do bar/cofre saíram pretas (câmera fora da sala) — conferir visualmente. Inimigos do
  cofre (sentinela neon, executor, atirador, lobo neon: 56) sem modelo na Unreal — o lobo neon tem GLB no original
  (`assets/Creatures/Enemies/lobo_sombra_neon`), falta importar.
- **Benchmark do clima** (`Tools/Testes/bench_clima.sh`, CSV em `%LOCALAPPDATA%/UnrealEngine/5.8/Saved/Profiling/CSV`):
  floresta 1440p — limpo 60 fps (GPU 10,05 ms, GT 15,6); chuva forte 60 fps (GPU 10,2–11,5 ms, GT 14,9–15,4).
  Tempestade, nevasca, neblina e poeira NÃO medidos (o jogo disputou a máquina com o Blender). A game thread (~15 ms)
  é o limite para os 60 fps — próxima otimização.
- **Vegetação molhada/neve**: `Tools/Clima/clima_vegetacao.py` escrito, ainda NÃO rodado.
- **Idle do Kael trocado** (pedido "trocar idle estranho"): poses dos idles conferidas por foto
  (`Tools/Testes/foto_pose_editor.py`, folhas em `Docs/Evidencias/Idles/`). Saíram Looter (mão no rosto, corpo
  torcido), Guard (braço segurando lança inexistente) e Tavern (curva o tronco a 55–67 %). Exploração agora: só
  `A_Thief_suspicious_idle_Kael` (ereto, observa em volta) alternando com o idle-base. Backup das fichas em
  `Saved/bak_idles/`. Para mais variedade: cortar o trecho ereto do Tavern (0–50 %) numa cópia.

## Metrópole subterrânea T-055 (2026-11-27) — onde parou
v3 reconstruída (`Tools/Mundo/construir_metropole.py`): 152 luzes em candelas reais, PostProcessVolume na caverna,
68 torres do original nas bordas das zonas, prédios ×1,5, calçamento com juntas, coluna holo na Praça. Portas de
descer/subir testadas. Falta: moradores, metro_pub, Cofre Ômega, desempenho. `Docs/sistemas/METROPOLE_SUBTERRANEA.md`.

## Clima dinâmico T-070 (2026-11-27) — onde parou
`UEZWeatherSubsystem` com 14 estados, regiões (`AEZWeatherRegion`, 12 no mapa 8k via `Tools/Clima/regioes_clima.py`),
terreno molhado/poças/neve (`Tools/Clima/clima_terreno.py`, nós Custom no M_Terreno_8k; backup em `Saved/bak_clima/`),
neblina acinzentada no mau tempo, qualidade `weather.quality 0-3`. Tudo testado no PIE com fotos em
`Docs/Evidencias/Clima/` (clima3_*, terreno_*). Falta: vegetação e construções lendo a MPC, som do trovão (T-090),
Data Asset dos presets, salvar o clima no save, benchmark fora do editor, mapa 20k (rodar `regioes_clima.py mundo=20k`).
Detalhes: `Docs/sistemas/DOC_CLIMA_DINAMICO.md`.

## Central de tarefas (2026-11-27) — onde parou
Painel `Docs/Tarefas/TAREFAS_MESTRE.md`; **cada detalhe de cada prompt em `Docs/Tarefas/CHECKLIST_DETALHADO.md`**
(168 itens; regerar com `python -I Tools/Tarefas/gerar_checklist.py`). Feito nesta sessão: **T-051 validada** (árvores realistas nos 6 biomas, folhas
via Nanite Foliage, vento via Dynamic Wind + `UEZWindSubsystem`/`ez.Vento`, floresta a 60 fps em 1440p), proteção
contra cair do mapa (`UEZFallGuardComponent`, testada; `ez.IrPara x y` para ir a qualquer ponto).
Também: **T-023/T-024 validadas** (Azure Nightblade no Kael
com aura azul parada e em golpe). **Em andamento: T-040/T-041** (idles e guardar a arma; ver REGISTRO — compilar completo antes de reabrir o
editor, há mudança só em Live Coding). Depois: (idles e guardar arma, P-39), T-052 (grama).
Recursos recebidos: armadura em partes (`Data/Kael/Armadura_Partes`), espada (`Desktop/Meshy_AI_Azure_Nightblade_…glb`),
referência visual de Drako/Lyra/Orion/Sera (`Docs/sistemas/REFERENCIA_VISUAL_ELENCO.md`).

## Referência permanente: Documentação PC (2026-11-23)
Os dois PDFs em `Documentacao/` guiam o desenvolvimento (só Windows PC nesta fase). Comparação completa e o que falta:
`Docs/sistemas/COMPARACAO_DOCUMENTACAO_PC.md`. Resumo do que falta: baseline com métricas; vertical slice (castelo
modular explorável, torre no horizonte, cachoeira, planeta/luas, vegetação PCG); rastro Niagara curvo/translúcido com
faíscas; mãos com dedos; HUD Premium (bússola, coordenadas, atalhos, missões, chat, barra de habilidades, consumíveis);
menu com Créditos; cidades no mundo 8 km; cyberpunk; NPCs; builds PC. Pendente decisão: mapa 20 km agora × depois do
vertical slice (Doc 02 §9.2).

## Critério de conclusão (adendo)
Ver `Docs/PLANO_MIGRACAO.md` e `Docs/PARIDADE.md`. O projeto **não** está pronto: faltam regiões, cidades, criador,
mapa mundial, missões, habilidades ativas, interfaces e builds.

## O que funciona (editor, PIE em L_Eclipse_Mundo — o editor agora abre nele)
- **Kael** (padrão): corpo/casaco/animações originais + rosto e cabelo MetaHuman **pela imagem de referência do usuário**
  (`Docs/Referencias/Kael/`): base Mateo, traços esculpidos pelos contornos medidos na imagem, barba curta cheia com
  bigode, sobrancelhas grossas; **definitivo (2026-11-22): pele clara, olhos azuis, cabelo Broccoli Fade 2 preto**; cabeça presa ao pescoço, espada mão/costas.
  Estúdio de retrato `L_Estudio_Retrato` e expressões do Core Data. Detalhes, o que falhou e pendências:
  `KAEL_METAHUMAN.md` (sessão 12).
- **Locomoção corrigida** (Kael e moradores andam/correm com as pernas, não deslizam).
- **Câmeras:** 3ª pessoa é a inicial (atrás, zoom 1,2–7,5 m, giro suave, câmera de combate mais perto com a espada na
  mão); isométrica mais baixa (−40°, 11,5 m, zoom 6,5–22 m). Tecla V alterna.
- **Gráficos:** perfis Low/Medium/High/Epic/Ultra + Android Low/Mid/High; botão GRÁFICOS no menu; pós-processo do
  mundo (exposição, motion blur reduzido). `GRAFICOS_UNREAL.md`.
- **Menu principal estilizado** com a capa do original (`T_Capa`), selo, título, epígrafe, botões no estilo do site
  original (carmesim/ciano/dourado). Compilado; **não fotografado ainda**.
- **Mundo:** relevo novo (platôs por região, estradas, borda montanhosa), layout das 11 regiões (`Data/Mundo/layout.json`),
  Velmora remontada no lugar do layout, Carmesin construída (178 estruturas, 23 moradores, 9 baús, **sem inimigos**:
  os do original são modelos procedurais em JS). Aurora intacta.

## Mundo expandido (sessão 12) — onde parou
- **`L_Eclipse_Mundo_8k`**: paisagem de 8.128 m (256 células do World Partition), ilha pelo mapa artístico em escala
  única, regiões ×4, material com camadas e **parallax**, oceano/rios/lago (Water), **rede de caminhos ligando todas as
  regiões** (18 caminhos, 3 pontes marcadas), **flora** (~63 mil plantas em 339 blocos) e **fauna** (423 animais de 14
  espécies do original, vivos e fugindo do jogador). Início em Carmesin. Detalhes: `Docs/sistemas/MUNDO_8K.md`.
- As cidades ainda **não** foram reconstruídas no mapa novo (miolos planos vazios); o jogo abre o `L_Eclipse_Mundo` (2 km).
- **Árvores do Fab:** amieiros nus do City Sample (biblioteca Fab do usuário) já em uso nas terras sombrias/neve. O
  **Black Alder (Megaplants)** ainda não está no projeto nem no cache do Fab: falta o "Add to Project" pelo editor
  (Window → Fab); depois ligar PVE/Nanite Foliage e pôr nas florestas verdes. Na biblioteca há também o groom de
  MetaHuman "Nomad Wave Undercut" (opção de cabelo para o Kael, se o usuário quiser).

## Combate (sessão 12) — onde parou
- Golpes do Kael agora com **animações de captura do Paragon** (Kwang + Greystone, 67 importadas e redirecionadas),
  ligadas pelo movimento medido; guarda, reação, morte, pulo e locomoção (blend space novo) também. Testado no jogo
  (leve/pesado/guarda). `SISTEMA_ANIMACOES.md`, `ANIMATION_IMPORT_REPORT.md`, `ANIMATION_MANIFEST.csv`.
- **Testado no mundo de 8 km:** locomoção (guarda e corrida), todos os combos do Kael, esquiva, dash, EL, EH e pulo
  (`Docs/sistemas/TESTES_COMBATE.md`, `Tools/Testes/teste_combo.py`). Corrigido: blend space em pose de referência.
- **Pacote de 573 animações:** não está no computador nem na biblioteca Fab local; aguardando o usuário adicioná-lo.
- **Acerto pela lâmina + tempo alinhado (feito e testado):** golpes de arco/estocada acertam pelo traço real da espada
  (amostrado da animação a 120 Hz, independente da taxa de quadros); a janela do corte de cada animação coincide com a
  fase ativa. Testado contra lobo parado: frente acerta, costas/esquerda/longe erram (`TESTES_COMBATE.md`).
- **Rastro azul e anel de área (feito e testado):** malha procedural pela varredura da lâmina (não Niagara: ver
  SISTEMA_COMBATE.md); golpes de área soltam anel que se expande no raio do golpe.
- **HUD portada do original (feita e testada):** retrato, VIDA/ENERGIA anguladas, esquiva, EXP, radar com inimigos e
  moradores, hora, contador de combo (`Docs/sistemas/SISTEMA_HUD.md`).
- **Fila de pedidos do usuário (2026-11-23), na ordem:** (1) esqueleto das mãos e dedos do Kael (o `kael_rig` só tem
  `hand_r`, sem dedos); (2) mais efeitos azuis nos poderes do Kael com o **Free Spline VFX** (já em
  `Content/_SplineVFX`: 10 sistemas Niagara em spline; usar `BP_SplineVFX_ElectricLightning` na lâmina e em volta do
  Kael; parâmetros `User._ColorHue`, `_Width`, `_Brightness`, `Progress`, `MainPowerStrength`, `Jitter`) e céu do
  **Good SKY** (`Content/GoodSkyV3`); Niagara Fluids ativado no .uproject (instruções do autor do pacote); (3) pedido grande de cidades seguras com NPCs
  femininas, cidade cyberpunk subterrânea e vegetação (auditoria feita: `Docs/sistemas/NPCS_FEMININOS.md`);
  Overgrown Factory já no projeto para a cidade abandonada; ML Deformer Sample não está no disco (é projeto separado).
- Próximo também: portar o sistema de poderes do Kael (habilidades ativas do original); faíscas/impactos Niagara; hitstop; rastro Niagara azul;
  Animation Blueprint com misturas; parry (Deflect) e ataque aéreo (slots novos no combate).

## Rosto do Kael (sessão 12) — definitivo: olhos azuis, pele clara, Broccoli Fade 2 preto (KAEL_METAHUMAN.md)
- Base **Victor** (preset mais próximo da foto, medido), contornos da foto esculpidos, barba curta cheia + bigode,
  cabelo `Hair_S_SideSweptFringe` encorpado (fios 0,016 cm, raiz 1,6; pedido do usuário após o BobMessy), olhos castanho-esverdeados, pele oliva. Fotos: `Docs/Evidencias/Kael_Rosto/kael_victor_*`.
- Pendentes: cicatriz; couro cabeludo mais escuro; Animation Blueprint do rosto (diálogo/lipsync).

## Pedidos do usuário em aberto (nesta ordem)
1. **Inventário e importação real de todos os assets** (pedido "BUSCA AUTOMÁTICA E EXPORTAÇÃO"): busca feita — 3 cópias
   do projeto web (`C:/EclipseZero/EclipseZero_Original`, `Downloads/game_ruinas_de_carmesin-main`,
   `Desktop/game_ruinas_de_carmesin-main`), GLBs soltos do Meshy em `Downloads` (armaduras, animais, NPCs) e cópias em
   `Desktop/animais/Nova pasta/Downloads*`, ZIPs (`game_ruinas_de_carmesin-*.zip` 4,9 GB, `armaduras*.zip`) e RARs.
   Falta: inventário com integridade, comparação com o que já está na Unreal, importação por categoria e os relatórios
   `ASSET_INVENTARIO_COMPLETO.csv`, `ASSETS_IMPORTADOS.md`, `ASSETS_PENDENTES.md`, `ASSETS_COM_ERROS.md`, `EXPORTACAO_UNREAL.md`.
2. **Mundo pelo mapa artístico** — **em andamento (sessão 12, pedido do usuário)** do usuário (ilha com oceano, montanha de gelo ao norte, floresta a oeste, porto na costa
   oeste, deserto a sudeste, terras sombrias/vulcânicas a nordeste, rios e cachoeiras). Nomes continuam os do original;
   mapeamento planejado: asterion→norte gelado, aurora→noroeste, velmora→oeste, lagoa→porto oeste, carmesin→centro,
   obsidiano→nordeste, ruinas→leste, cidademorta→extremo leste, seraph→sudeste, metropole→sudoeste. Plugin Water a ligar.
3. Estruturas da Carmesin flutuando no horizonte (traço até o chão) — conferir.
4. Combo 2/3, golpe pesado e pulo: confirmar com o editor em foco (o roteiro a 3 fps só confirmou o 1º golpe).
5. Animações de espada e transições suaves (hoje Single Node, troca seca) → Animation Blueprint.
6. Inimigos da Carmesin (exportar os modelos procedurais do original para GLB).

## Próximo passo exato (2026-11-28, noite)
1. ~~Clima mudando o mundo~~ FEITO (2026-11-28 noite; ver DOCUMENTACAO_SISTEMA_CLIMATICO_E_CEU.md §4). Resta da
   área: presets em Data Asset e clima no save.
2. Benchmark dos 4 climas que faltam (Thunderstorm, Blizzard, DenseFog, Duststorm) com a máquina livre — agora
   inclui raio, poças e bandeiras.
3. NPCs MetaHuman (prompt-mestre): auditoria e relatório com plano antes de qualquer mudança estrutural.
4. Dedos na pega do sacar (conferir de perto), game thread ~15 ms → 60 fps, outros heróis.

### Antigo (sessão 12): inventário
Inventário completo (`Tools/Inventario/inventario_completo.py`): varrer as pastas acima, checar integridade (cabeçalho
GLB/FBX, ZIP, imagens), comparar com `Docs/Inventario/importados.json`/Unreal, importar o que está pronto por categoria
para `Content/EclipseZero/...`, validar no Content Browser e gerar os 5 relatórios.
