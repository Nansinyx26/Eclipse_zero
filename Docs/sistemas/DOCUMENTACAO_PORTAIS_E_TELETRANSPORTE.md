# Portais de teletransporte e Retorno à Aurora

Prompt: [Docs/prompts/PORTAIS_E_PODERES_KAEL.md](../prompts/PORTAIS_E_PODERES_KAEL.md) (Sistema A).

**Etapa atual (2026-11-29):** rede de portais e Retorno à Aurora IMPLEMENTADOS e TESTADOS no PIE (A1–A6 e B0, §5).
Pendente: recompilar com a correção de maiúsculas acentuadas, ícone de recarga do Retorno no HUD, sons.

## 1. Auditoria — jogo original (Ruínas de Carmesim, somente leitura)
### Portais (viagem rápida)
Fonte: `js/world.js` e `js/mundo/regioes.js`.
- Uma zona marcada `portal: true` ganha, no centro (`spot([0.5, 0.5])`), uma **placa luminosa roxa no chão**
  (`WorldProp('portal')`, cor 170,120,255). O aviso diz "PORTAL · VIAGEM RÁPIDA" e a ação [E] é "Viajar".
- **Ativação:** entrar pela primeira vez numa zona com portal o ativa (`state.portais`), com o aviso "Portal ativado ·
  <zona>".
- **Viajar:** usar o portal abre o MAPA em modo viagem (`World.openMap(true)`). Destinos possíveis:
  - os portais ativados de zonas já descobertas;
  - a zona de chegada (`hub`) de cada região aberta (a primeira ida a uma região nova é pelo portal);
  - a cidade principal (Aurora), sempre.
- **Morte:** o herói volta ao último portal com a vida cheia.

### Retorno à Aurora (já existe no original)
Fonte: `js/mundo/cidade.js`, `teleportar()`.
- Botão AURORA no HUD ao lado dos poderes, ou tecla **T**. Também pelo mapa: Enter sobre a Aurora.
- **Condições:** só no mundo aberto, fora da Aurora, sem inimigos acordados por perto, vivo.
- **Canalização de 1,2 s:** anéis, faíscas douradas subindo, coluna de luz e arco de progresso no botão. Andar,
  atacar, esquivar, levar dano ou um inimigo acordar **cancela** ("Teletransporte interrompido").
- **Saída:** clarão na tela e chegada na praça por uma coluna de luz que desce (1,1 s).
- Som `specialCharge` na carga e `dash` no clarão.
- **Sem custo de energia e sem recarga** no original.

### Cidades seguras e portais
Fonte: [CIDADES_SEGURAS.md](CIDADES_SEGURAS.md), gerado de `WORLD_ZONES`.

Zonas seguras com portal no original:

| Zona | Nome | Região | Na Unreal |
|---|---|---|---|
| `aurora` | Refúgio da Aurora (cidade principal) | Nexus | **construída** (L_Eclipse_Mundo, praça ~(120…160, −240…−260) m) |
| `velmora_clareira` | Clareira dos Sinais (hub) | Floresta de Velmora | estruturas e inimigos |
| `velmora_pedramusgo` | Vilarejo de Pedramusgo | Floresta de Velmora | estruturas e inimigos |
| `velmora_moinho` | Vilarejo do Moinho | Floresta de Velmora | estruturas e inimigos |
| `metro_centro` | Praça Central da Metrópole (hub) | Metrópole Tecnológica | **construída** (caverna, (−2729, 1202, −250) m) |
| `metro_porto` | Porto Aéreo | Metrópole Tecnológica | construída (zona da caverna) |
| `metro_subnivel` | Subníveis | Metrópole Tecnológica | construída (zona da caverna) |
| `mercado`, `lagoa_cais`, `nexus_portao`, `seraph_oasis`, `asterion_acampamento`, `obsidiano_posto`, `rc_cidadela`, `nz_santuario`, `cm_barricada` | hubs das outras regiões | — | não construídas |

- A imagem de referência cita "Valken" e "Eldoria". **Não existem no original** e não entram.
- A Aurora é a cidade principal: `cidade: true`, "NEXUS · CIDADE PRINCIPAL · BASE DA RESISTÊNCIA".

### Recursos visuais do original que servem de base (sem inventar geometria)
Em `assets/models/estruturas/`:
- `arco_braseiros`: arco de pedra com braseiros e estandartes. **Já importado** em
  `/Game/EclipseZero/Buildings/Estruturas/arco_braseiros`.
- `arco_neon`: pórtico tecnológico com faixas neon. Não importado.
- `altar_cristal`: o Altar de Cristal Dourado, corpo da Chama da Aurora. Já importado.
- `portao_setor`.

## 2. Auditoria — Unreal (Eclipse Zero, 5.8.4)
- **Não existe** rede de portais, viagem rápida, ativação de portal nem "Retorno à Aurora".
- **Existe** `AEZDoor` (`Source/EclipseZero/WorldSystem/EZDoor.h/.cpp`): porta com aviso [E], verbo e destino, que
  leva o herói com `TeleportTo` (`TravelNow`, com escurecer). Usada nas salas da Aurora e na entrada e saída da
  Metrópole.
- **Existe** `UEZFallGuardComponent`: segura o herói depois de qualquer teleporte até o chão do World Partition
  carregar (detecta salto > 20 m num quadro). Serve para portais e para o Retorno à Aurora.
- **Existe** `UEZSaveSubsystem` / `UEZSaveGame` (posição, rotação, progressão). Ainda não guarda portais ativados.
- **Existe** o HUD (`EZHUDWidget`), com vida, energia e avisos. O mapa do mundo em modo viagem ainda não existe.
- **Entrada** (`EZInputSet`): não há ação para teletransporte (T) nem para mapa (M).
- **Efeitos que existem:** rastro e anel de área procedurais do combate (`M_RastroLamina`), raio em C++
  (`AEZLightningBolt`), neon `M_EZCor` com brilho. Ainda não há Niagara de magia nem som de portal; o original tem
  `specialCharge`, `dash` e `memory`.

## 3. Plano proposto (aditivo; nada existente é removido)
| Passo | O quê | Como |
|---|---|---|
| A1 | `UEZTravelSubsystem` (C++) | Portais ativados, destinos, viagem com escurecer, `FallGuard` e chegada. Salvo no `UEZSaveGame` (lista de ids) |
| A2 | `AEZPortal` (C++) | Ator com id da zona (do original), ponto de chegada, [E] "Viajar", estados inativo/ativo/viagem (luz, runas, núcleo, superfície dimensional por material), ativação ao chegar perto pela 1ª vez |
| A3 | Estrutura monumental | `arco_braseiros` nas cidades medievais e `arco_neon` na Metrópole, como base. Somam-se superfície dimensional (material animado), cristais, runas emissivas e partículas. Na Aurora, versão especial junto da Chama (altar_cristal) |
| A4 | Seleção de destino | Painel no HUD: lista de destinos desbloqueados com nome, região e nível; Enter viaja; confirmação antes de partir |
| A5 | Colocação | Aurora (praça), Clareira dos Sinais e os 2 vilarejos de Velmora, Praça Central da Metrópole (+ Porto Aéreo e Subníveis, se aprovado). Só zonas reais e seguras do original |
| A6 | Testes no PIE | Ativar, viajar ida e volta, salvar e carregar com portais ativados, chegada sem cair, custo de GPU |
| B0 | Retorno à Aurora (habilidade do Kael) | Mesmo comportamento do original (T, canalização, cancelamentos, coluna de luz), mais o **custo e a recarga** pedidos. Proposta: 25 de energia e 90 s. Vermelho/dourado, para não confundir com o azul do portal |

## 4. Decisões do usuário (2026-11-29)
1. Metrópole: portal **só na Praça Central**. Rede inicial: Aurora (especial), Clareira dos Sinais, Vilarejo de
   Pedramusgo, Vilarejo do Moinho e Praça Central da Metrópole.
2. Retorno à Aurora: **25 de energia, recarga de 90 s**. Continua só fora de combate e cancela como no original.
3. Poderes: **nomes novos** (Corte Arcano, Lâmina Dimensional, Explosão Arcana, Avanço Dimensional) sobre a mecânica, a
   energia e a recarga das habilidades equivalentes do original.

## 5. Implementação (2026-11-29)
**C++** (`Source/EclipseZero/`):
- `WorldSystem/EZTravelSubsystem.h/.cpp` — `UEZTravelSubsystem` (subsistema de mundo com tick). Faz:
  - `ActivatePortal`, `GetDestinations` (ativados + cidade principal, sem o de origem) e `TravelTo` (escurece azul,
    leva à `Arrival` do destino, `FallGuard->HoldUntilGrounded`, clareia, aviso "Nome · Região");
  - Retorno à Aurora: `CanReturnToAurora`, `StartReturnToAurora`, `CancelReturn`;
  - valores: `ReturnEnergyCost` 25, `ReturnCooldown` 90 s, `ReturnChannelTime` 1,2 s, `CombatRadius` 15 m (inimigo
    vivo = em combate);
  - o Retorno cancela se o herói anda mais de 30 cm, perde vida, ataca, um inimigo chega ou ele morre. A energia só é
    cobrada no fim.
- `WorldSystem/EZPortal.h/.cpp` — `AEZPortal` (IEZInteractable). Tem:
  - `ZoneId`, `DisplayName`, `RegionName`, `ZoneLevel`, `bMainCity`;
  - componentes Arco, Superfície, Runas, Cristais (ISM), Partículas (ISM), Luz e Chegada;
  - ativa sozinho a menos de `ActivationRadius` (9 m; Aurora 11 m);
  - materiais dinâmicos com `Ativacao` suavizada (inativo → ativo em ~2 s) e `Pulso` (ativação, partida, chegada);
  - [E] "Viajar · PORTAL · <nome>" abre o painel.
- `WorldSystem/EZLightColumn.h/.cpp` — coluna de luz dourada com 3 anéis girando. Sobe durante a canalização e desce
  na chegada (1,1 s).
- `UI/EZTravelWidget.h/.cpp` — painel "VIAGEM RÁPIDA". Destinos com nome, região e nível (Aurora primeiro, em
  dourado); escolher pede **confirmação** (CONFIRMAR VIAGEM / VOLTAR).
  - `AEZPlayerController::OpenTravel/CloseTravel` (cursor e modo jogo+interface, como a conversa).
- Entrada: `IA_ReturnHome` = tecla **T** (`EZInputSet`), ligada a `AEZHeroCharacter::Input_ReturnHome`.
- Save v6: `UEZSaveGame::ActivatedPortals`, salvo e restaurado pelo `UEZSaveSubsystem`.

**Conteúdo:**
- Materiais (`Tools/Portais/criar_materiais_portal.py`, `/Game/EclipseZero/VFX/Portais/`):

  | Material | O que é |
  |---|---|
  | `M_EZ_PortalSuperficie` | translúcido: redemoinho sem emenda, fundo azul profundo, borda brilhante; `Forma` 0 = elipse, 1 = retângulo (`MI_EZ_PortalSuperficie_Neon`) |
  | `M_EZ_PortalRunas` | aros e glifos de traços com a energia circulando |
  | `M_EZ_PortalCristal` | fresnel; `MI_EZ_PortalCristal_Aurora` é a versão dourada |
  | `M_EZ_PortalParticula` | partículas flutuando por WPO |
  | `M_EZ_ColunaLuz` e `M_EZ_AnelLuz` | coluna e anéis do Retorno |

- Cristal facetado: `Tools/Portais/gerar_cristal.py` (Blender) → `/Game/EclipseZero/VFX/Portais/Cristal/SM_PortalCristal`.
- Arcos do original: `arco_braseiros` (cidades medievais) e `arco_neon` (Metrópole, importado agora em
  `/Game/EclipseZero/Buildings/Estruturas/arco_neon`).
- Colocação: `Tools/Portais/colocar_portais.py demo|mundo [desfazer]`, com tag `EZ_Portais` e portais **sempre
  carregados** no World Partition. O lugar sai de uma busca em anéis com traços: chão plano e livre para o arco e a
  chegada.

| Portal (L_Eclipse_Mundo) | Posição (m) | Arco | Altura |
|---|---|---|---|
| `aurora` Refúgio da Aurora (principal) | (157,0; −246,0; 0,07), voltado para a Chama | arco_braseiros, cristais dourados, 6 grupos | 9,5 m |
| `velmora_clareira` Clareira dos Sinais | (−807,2; −636,8; 2,95) | arco_braseiros | 7,6 m |
| `velmora_pedramusgo` Vilarejo de Pedramusgo | (−390,8; −624,9; 3,08) | arco_braseiros | 7,6 m |
| `velmora_moinho` Vilarejo do Moinho | (−810,8; −305,9; 2,94) | arco_braseiros | 7,6 m |
| `metro_centro` Praça Central da Metrópole | (−2729,2; 1167,0; −249,92) | arco_neon, superfície retangular | 8,2 m |

## 6. Testes no PIE (L_Eclipse_Mundo, 2026-11-29)
Ferramentas: `Tools/Testes/teste_portais.py` e `Tools/Testes/foto_portais.py ativar|foto`.
- **Portais:**
  - os 5 existem no PIE mesmo longe (sempre carregados);
  - a Aurora ativou quando o herói chegou perto; a Clareira também;
  - o painel na Aurora listou 0 destinos antes da Clareira e 1 depois;
  - na Metrópole listou os 4 outros (`Docs/Evidencias/Portais/painel_viagem.png`).
- **Viagem pelo painel** (escolher → confirmar): Clareira → Aurora → Clareira. O herói chega a 6–7 m do portal, em
  MOVE_WALKING, sem cair.
- **Salvar/carregar:** F5, apagar a lista, F9 → `aurora` e `velmora_clareira` voltam.
- **Retorno à Aurora:**
  - da Clareira: chegou na praça, energia 100 → 75,8 (25 + regeneração), recarga 89,7 s;
  - na Aurora: "Você já está no Refúgio da Aurora";
  - em recarga: "Retorno à Aurora em recarga · 69 s";
  - andar 2 m durante a canalização: interrompe, energia continua 100, sem recarga;
  - inimigo a 10 m: "Não dá para se concentrar com inimigos por perto".
- **Fotos:**
  - na demo: `portal_demo_*_v3*.png`;
  - no mundo, de dia: `portal_<zona>_mundo.png` (Aurora, Clareira, Pedramusgo, Moinho, Metrópole).

## 7. Problemas encontrados
- Superfície aditiva sobre céu claro ficava leitosa → translúcida com fundo azul profundo.
- O ruído em ângulo (atan2) deixava uma emenda e uma "estrela" no centro → ruído em coordenadas cartesianas giradas.
- Runas em blocos pareciam código QR → glifos de traços finos.
- `FString::ToUpper` não converte acentos ("REFúGIO", "NíVEL") em TODOS os botões do jogo → `FText::ToUpper` em
  `EZPayloadButton` e no HUD. **Escrito, falta compilar.**
- `unreal.SubsystemBlueprintLibrary` não existe no Python da 5.8: achar o subsistema com
  `unreal.ObjectIterator(unreal.EZTravelSubsystem)`.
- Teste perto de lobos com o herói parado no ar: ele morreu, e o retorno respondeu "Agora não." (esperado para herói
  morto).

## 8. Próximas tarefas
- Compilar (maiúsculas acentuadas).
- Ícone do Retorno com recarga no HUD, junto com os poderes.
- Sons de portal (`specialCharge`/`memory` do original).
- Reaplicar `colocar_portais.py mundo` (região da Aurora = "Nexus").
- Poderes do Kael (documento próprio).
