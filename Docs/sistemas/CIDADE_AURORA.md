# Refúgio da Aurora (cidade principal), interiores, rotina e relógio do mundo

Porte de `js/mundo/cidade.js`, `bairro.js`, `rotina.js` e `tempo.js` do original. Sessão 7.
Construtor: `Tools/Mundo/construir_cidade.py` (idempotente, tag `EZC_aurora`). Teste: `Tools/Testes/teste_aurora.py`.

## Dados (lidos do jogo rodando: `Data/WebExport/runtime/`)
`CIDADE` (8 distritos, povo, GLB das estações e bancas, `recuo`), `BAIRRO` (7 prédios, medidas, rua, interiores,
povo), `ROTINA` (12 agendas), `CONVERSAS` (3), `RESMUNGOS`, `WORLD_TEMPO` (dia de 600 s, começa às 9 h),
`WORLD_ZONES` (`aurora`, `aurora_bairro`, `aurora_<interior>`: moradores com persona). Extrator: `extrair_runtime_web.mjs`.

## Onde fica (provisório)
Vale plano do terreno atual, ao norte de Velmora: praça com canto em (120 m, −260 m); bairro a leste, do outro lado
da rua da passagem; interiores 60 m abaixo do bairro, 40 m entre si. No mapa-múndi do original a Aurora fica a
leste de Velmora (entre Carmesin e Nexus); a posição final vem com o terreno do mundo inteiro.
O jogo começa na praça (o Mercado Afundado de Carmesin, início do original, ainda não existe).

## Praça (zona `aurora`, 49,4 m)
- **8 distritos** (Ferreiros, Armaria, Tecnologia, Engenharia, Guilda, Missões, Armazém, Alojamento) nas fachadas norte
  e oeste. O original os monta em 3D por caixas (`Cidade.modelo3D`); aqui `AEZCityBlock` faz o mesmo: parede e telhado
  com as cores do original, porta escura, luz da porta, fileiras de janelas acesas, faixa do letreiro e o nome do
  distrito; chaminé, antena, bandeiras e listras onde o original tem.
- **Torre da Aurora** no canto (8,8 m, a luz no alto), anéis de pedra, **Chama da Aurora**, 4 ruas, 12 postes
  (lampião do kit do bairro no lugar do poste desenhado), muralhas N/O/L com a passagem para o bairro (0,17) e a
  saída leste (0,55); o sul é a rua aberta.
- Estações dos distritos e 3 bancas do mercado com os GLB do original (`CIDADE_GLB`), tamanho pelo `ESTRUTURAS_INDICE`.
- 14 moradores (11 do `CIDADE_POVO` + Lúcia, Bruno, Guardião do Mundo). **Sálvio** é mercador (loja da sessão 6).

## Bairro da Muralha (`aurora_bairro`, 46,1 m)
- 7 prédios do **kit de arquitetura do original** (`assets/models/arquitetura/*.glb`, Blender em metros, Nanite):
  Quartel, Taverna do Javali Dourado, Conselho (norte); Hospedaria, Viveiro dos Alves, 2 casas (oeste).
  Distribuição igual a `Bairro.aoLongo` (larguras somadas, vãos iguais); giro = giro do original − 90°.
- Portas na marca `portas[0]` do JSON de cada modelo (`ponto_modelo`: Blender x → X, y → −Y).
- Lampiões nos vãos e os objetos de `BAIRRO_RUA` (poço, carroça, fenos, cercado, estandartes, boneco, barris…).
- 6 moradores (Tobias, Rui, Marta, Nina, Jorge, Osvaldo).

## Interiores (`BAIRRO_INTERIORES`)
Taverna, Hospedaria, Conselho, Quartel, Viveiro: sala do tamanho do original (10–11 tiles), piso/paredes nas cores do
tema (`interior`, `interior_pedra`), teto que só aparece de baixo (a câmera isométrica vê de cima), luzes do tema,
lareira acesa, mobília do kit nas posições do original e o fundo escuro em volta. 2 moradores por interior.
`AEZDoor`: "[E] Entrar · TAVERNA DO JAVALI DOURADO" → escurece, leva para dentro, clareia; "[E] Sair · BAIRRO DA
MURALHA" volta para a rua diante da porta. Casas fechadas: "[E] Bater" mostra a fala do morador.
O pub Pulso Neon (`metro_pub`) também está nessa lista do original, mas é de Metrópole: fica para a região dele.

## Relógio do mundo (`UEZWorldClockSubsystem`)
Hora 0–24, dia de 600 s reais, começa às 9 h; fase MADRUGADA/AMANHECER/DIA/ENTARDECER/NOITE na HUD ("10:10 · DIA").
O sol (primeira luz direcional móvel) nasce às 6 h e se põe às 19 h. Virar o dia soma `WorldDay` (estoque do mercador).
Salvamento v5 guarda a hora. Testes: `AEZPlayerController::SetWorldHour/GetWorldHour`.

## Rotina dos moradores (`AEZNpcCharacter::Schedule`)
Cada passo da `ROTINA`: início, fim, atividade (trabalho, patrulha, guarda, sentar, dormir, conversar, cantar, casa,
fora), lugar, posição, giro, rota. Mudou o passo: vai andando se é perto; troca de lugar (rua ↔ interior) ou volta
de casa aparece direto. Casa/fora: some (sem aviso de conversa). Dormir: deitado na cama, "Zzz…"; acordar com [E]
só rende um resmungo. Conversas entre moradores (`CONVERSAS`): balão com a fala de quem tem a vez, a cada 3,5 s.
Com esqueleto (sessão 8): anda até o assento ou a cama e senta/deita com as poses do rigging
(`RIGGING_ANIMACAO.md`). Sem esqueleto, a estátua deita e quem senta fica de pé ao lado do assento.

## Pendente
Fregueses da taverna viva (`taverna_viva.js`) e Horário do Bardo com a cantiga dublada; serviços dos distritos (forja,
armaria, laboratório, guilda, missões, armazém, alojamento/descanso); portões das regiões; teletransporte (T);
planta da cidade no mapa (M); texturas HD no piso e nas paredes; animais da cidade; gestos dos moradores (comer, beber, cantar).
