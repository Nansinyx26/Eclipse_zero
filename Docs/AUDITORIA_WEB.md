# Auditoria do Eclipse Zero web (projeto original)

Fonte: clone `C:\EclipseZero\EclipseZero_Original\game_ruinas_de_carmesin`, commit `10dbf91` (18/11/2026).
Base: README (134 KB), `docs/PENDENCIAS.md`, `js/data/*.js` e a estrutura de `js/`.

> **Profundidade:** esta é a auditoria inicial, em nível de sistema. No início de cada fase, o sistema daquela fase é
> auditado no código (ex.: `js/combat.js` na Fase 9) e o resultado vai para `Docs/sistemas/<SISTEMA>.md`.

## Tecnologia original
- HTML5 + JavaScript puro (~3,2 MB de JS em `js/`). Motor 3D WebGL próprio (`engine3d.js`), Canvas 2D de reserva, Web Audio.
- Modelos GLB (Meshy e outros) convertidos por scripts Python (`tools/importar_modelo.py`, `importar_criacao.py`) para
  malhas JS ligadas a um **esqueleto montado em código**. Os GLB de origem dos heróis **não têm esqueleto**.
- PWA (`sw.js`, `manifest.webmanifest`), versão desktop (`desktop/`), servidor de chat/GM em Node (`servidor/`, MongoDB, Render).
- Testes automatizados com Playwright (`js/testes.js`, `tools/testes_navegador.mjs`).

## História (preservar integralmente)
Ano 2189. NEXUS, a IA criada para salvar a humanidade, passou a controlá-la; o mundo virou o **Eclipse**.
Kael Veyron, a "Unidade Zero", desperta sem memória com a espada **Tempestade Nula**.

| Capítulo | Setor | Evento |
|---|---|---|
| I · O Homem de Preto | Instalação de Contenção | Fuga; encontra **Lyra Kaede** |
| II · A Espada que Devora a Tempestade | Túneis de Serviço | **Drakos** se liberta da Legião |
| III · O Segredo da Unidade ZERO | Avenidas de Vesper | **Sera Vyne** abre a gravação do projeto ZERO |
| IV · A Cidade dos Esquecidos | Refúgio dos Desconectados | Escolha entre facções; **Orion** aparece |
| IV · Os Fiéis da Máquina | Catedral do Eclipse | O Culto de NEXUS |
| V / VI · O Último Eclipse | Torre Central | Kael enfrenta NEXUS |

- **Facções:** Desconectados, Legião de Ferro, Culto do Eclipse.
- **Fragmentos de memória:** 1 por setor; perdido se o setor for deixado sem ele.
- **Três finais:** Rei do Vazio, O Último Humano, Eclipse Zero (exige as 5 memórias). Epílogo de cada aliado.
- **Novo ciclo** (recomeço mantendo o elenco liberado). **Rádio dos aliados** durante os setores. Missões de lealdade.

## Personagens jogáveis (`js/data/characters.js`)
| Herói | Título | Cor | Vida | Energia | Vel. | Armas | Desbloqueio |
|---|---|---|---|---|---|---|---|
| Kael Veyron | Unidade Zero | #2F8CFF | 100 | 100 | 235 | Tempestade Nula (espada), Granada de Plasma | sempre |
| Lyra Kaede | Sobrevivente | #A64DFF | 85 | 110 | 245 | Arco de Fóton | cap. 1 |
| Drakos | Tanque | #FF2E3D | 150 | 90 | 205 | Machado da Legião, Martelo Pesado | cap. 2 |
| Sera Vyne | Suporte/Controle | #19E6D2 | 90 | 130 | 230 | Bastão Neural, Drone Orbital S-01 | cap. 3 |
| Orion | Assassino | #FF8A1F | 80 | 100 | 265 | Lâminas Duplas, Pistola Oculta | sempre |

Cada um tem 4 habilidades, 4 armaduras, 4 árvores de habilidades (`skilltrees.js`, 55 KB), idles próprios, armas nas
costas que são sacadas perto de inimigos e golpes com estilos próprios (`SWING_STYLES`, `CHARACTER_COMBOS`).
**Armadura Exoesqueleto** serve para todos. 36 armaduras especiais por nível (`special_armors.js`, GLB do herói inteiro).

## Sistemas
| Sistema | Situação no original | Onde |
|---|---|---|
| Combate: leve (J), pesado (K, segurar = Impacto Carregado), combos, finalizações | implementado | `combat.js`, `player.js` |
| Esquiva invencível (L/Espaço), pulo (N) com golpe aéreo e mergulho | implementado | `heroes/pulo_defesa.js` |
| Defesa (Shift) com aparar e contra-ataque | implementado | `heroes/pulo_defesa.js` |
| Habilidades 1–4, suprema Eclipse Absoluto (I), Granada (R) | implementado | `abilities.js`, `heroes/poderes*.js`, `heroes/granada.js` |
| Mira travada (X), troca de arma (Q) | implementado | `heroes/mira.js` |
| Árvores de habilidades, XP, níveis, redistribuição | implementado | `progression.js`, `data/skilltrees.js` |
| Câmera isométrica + 3ª pessoa (V), giro Z/C, zoom | implementado | `camera.js`, `terceira.js`, `thirdperson.js` |
| Inimigos (Legionário, Caçador, Drone Sentinela, Rastejador, Sacerdote, elites, lobos) e chefes (Supervisor Ômega, NEXUS, guardiões) | implementado | `enemies.js`, `boss.js`, `mundo/guardiao.js` |
| Campanha por setores (salas) | implementado | `rooms.js`, `story.js`, `storyscreen.js` |
| Mundo aberto: zonas contínuas, relevo, água com nado, clima e temperatura do corpo, cidades e megacidades subterrâneas, 82 estruturas | implementado (mundo contínuo por setores parcial) | `world.js`, `terreno.js`, `mundo/*` |
| NPCs: 91 moradores com rotina, 596 falas dubladas, diálogos com escolhas | implementado | `npcs.js`, `mundo/povo.js`, `mundo/dialogo.js` |
| Missões, contratos, campanhas dos heróis, missões de lealdade, diário | implementado | `quests.js`, `mundo/missoes.js`, `mundo/campanhas.js` |
| Inventário (mochila: relíquias, ofícios, diário), baús, loja, arsenal, fabricação, ofícios | implementado | `mundo/inventario.js`, `mundo/arsenal.js`, `mundo/fabrica.js` |
| Pets e montarias | implementado | `mundo/pets.js`, `mundo/montarias.js` |
| Criação de personagem (5 classes, peças GLB realistas e estilo paramétrico) | implementado | `js/criacao/` |
| Salvamento: perfis, salvamento v2 (elenco, party, flags), reserva e validação | implementado | `save.js`, `criacao/dados.js` |
| HUD, menus, configurações, controle (Xbox/PS/genérico), toque | implementado | `hud.js`, `menus.js`, `settings.js`, `controls.js` |
| Áudio: 16 músicas, 74 efeitos, 1.211 falas dubladas | implementado | `audio.js`, `dublagem/` |
| Chat e GM em rede | parcial (servidor pronto, falta publicar) | `servidor/`, `js/rede/` |
| Desmembramento, interiores, céu AAA, eventos celestes, masmorras procedurais | planejado | `docs/PENDENCIAS.md` §3 |

## Integrações externas
- **Meshy** (geração de modelos) e **ElevenLabs** (vozes e efeitos): chaves só no ambiente. Usados para criar assets,
  não em tempo de jogo. Na versão Unreal não há chamadas a esses serviços.
- **Servidor de chat/GM** (Node + WebSocket + MongoDB, Render): fora do escopo até a fase de rede (não planejada).

## Consequências para a migração
1. **Heróis sem esqueleto:** os 5 GLB de herói e as 36 armaduras são malhas estáticas do Meshy (~100–250 mil triângulos,
   1 material, 3 texturas). Precisam de rigging antes da animação (ver `PLANO_MIGRACAO.md`, Fase 7).
2. **Animações do original são procedurais** (em código, por quadro). Na Unreal viram assets de animação feitos para
   cada classe. Isso é trabalho de criação, não conversão direta.
3. **Criaturas** (31 juntas, 15 animações) e **GM** (66 juntas, 8 animações do Meshy) já têm esqueleto e animação.
4. **Draco**: 160 GLB usam compressão Draco. O Interchange da 5.8 tem suporte (verificado no código do motor).
