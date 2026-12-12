# Cidades seguras

Gerado por `Tools/Mundo/auditar_mapas.py`. Critério (marcas do original): hub sem acampamentos de inimigos,
zona `seguro`, ou zona `cidade` (Refúgio da Aurora e interiores, Pulso Neon). 29 zonas.

Direção visual pedida: iluminação acolhedora, ruas organizadas, arquitetura preservada, vegetação e decoração,
mercados movimentados, NPCs com rotina, zona de proteção (sem combate hostil).

| Zona | Nome | Região | Nível | Tema | NPCs | Acamp. | Marcas | Situação na Unreal |
|---|---|---|---|---|---|---|---|---|
| `aurora` | Refúgio da Aurora | Ruínas de Carmesin | 1 | aurora | 14 | 0 | cidade, portal | construída (Aurora) |
| `mercado` | Mercado Afundado | Ruínas de Carmesin | 1 | carmesin | 6 | 0 | hub, portal | não construída |
| `velmora_clareira` | Clareira dos Sinais | Floresta de Velmora | 8 | floresta | 3 | 0 | hub, portal | estruturas e inimigos (Velmora) |
| `velmora_pedramusgo` | Vilarejo de Pedramusgo | Floresta de Velmora | 12 | floresta | 3 | 0 | seguro, portal, vila: Vilarejo de Pedramusgo, território: vila | estruturas e inimigos (Velmora) |
| `velmora_moinho` | Vilarejo do Moinho | Floresta de Velmora | 11 | floresta | 3 | 0 | seguro, portal, vila: Vilarejo do Moinho, território: vila | estruturas e inimigos (Velmora) |
| `lagoa_cais` | Cais Luminoso | Lagoa Cristalina | 12 | lagoa | 3 | 0 | hub, portal | não construída |
| `aurora_animais` | Viveiro dos Alves | Nexus | 1 | interior | 2 | 0 | cidade, prédio: casa_a | construída (Aurora) |
| `aurora_quartel` | Quartel da Guarda | Nexus | 1 | interior_pedra | 2 | 0 | cidade, prédio: quartel | construída (Aurora) |
| `aurora_conselho` | Conselho da Aurora | Nexus | 1 | interior_pedra | 2 | 0 | cidade, prédio: conselho | construída (Aurora) |
| `aurora_hospedaria` | Hospedaria da Chama | Nexus | 1 | interior | 2 | 0 | cidade, prédio: hospedaria | construída (Aurora) |
| `aurora_taverna` | Taverna do Javali Dourado | Nexus | 1 | interior | 2 | 0 | cidade, prédio: taverna | construída (Aurora) |
| `aurora_bairro` | Bairro da Muralha | Nexus | 1 | bairro | 6 | 0 | cidade | construída (Aurora) |
| `nexus_portao` | Portão de Nexus | Nexus | 10 | metropole | 3 | 0 | hub, portal | não construída |
| `seraph_oasis` | Oásis de Seraph | Deserto de Seraph | 14 | deserto | 4 | 0 | hub, portal | não construída |
| `asterion_acampamento` | Acampamento da Encosta | Montanhas de Asterion | 18 | neve | 4 | 0 | hub, portal | não construída |
| `obsidiano_posto` | Posto da Borda | Cratera de Obsidiano | 25 | vulcao | 4 | 0 | hub, portal | não construída |
| `metro_pub` | Pulso Neon | Metrópole Tecnológica | 1 | interior_neon | 1 | 0 | cidade | não construída |
| `metro_porto` | Porto Aéreo | Metrópole Tecnológica | 27 | metropole | 0 | 0 | seguro, portal | não construída |
| `metro_torres` | Torres de Vidro | Metrópole Tecnológica | 30 | tower | 0 | 0 | seguro | não construída |
| `metro_trilhos` | Trilhos Suspensos | Metrópole Tecnológica | 33 | metropole | 0 | 0 | seguro | não construída |
| `metro_mercado` | Mercado Neon | Metrópole Tecnológica | 31 | refuge | 2 | 0 | seguro, vila: Mercado Neon | não construída |
| `metro_centro` | Praça Central da Metrópole | Metrópole Tecnológica | 28 | metropole | 8 | 0 | hub, seguro, portal, vila: Praça Central | não construída |
| `metro_industrial` | Distrito Industrial | Metrópole Tecnológica | 36 | tunnel | 0 | 0 | seguro | não construída |
| `metro_subnivel` | Subníveis | Metrópole Tecnológica | 40 | tunnel | 0 | 0 | seguro, portal | não construída |
| `metro_arcologia` | Arcologia Verde | Metrópole Tecnológica | 44 | lab | 0 | 0 | seguro | não construída |
| `metro_nucleo` | Núcleo Ômega | Metrópole Tecnológica | 48 | tower | 0 | 0 | seguro | não construída |
| `rc_cidadela` | Cidadela dos Sobreviventes | Cidade das Ruínas Carmesins | 53 | carmim | 6 | 0 | hub, portal, vila: Cidadela | não construída |
| `nz_santuario` | Santuário da Resistência | Nexus Zero | 78 | nulo | 6 | 0 | hub, portal, vila: Santuário | não construída |
| `cm_barricada` | Barricada da Estrada | Cidade Morta | 26 | abandonada | 4 | 0 | hub, portal | não construída |

## Situação
- Construída: Refúgio da Aurora (praça, Bairro da Muralha, taverna, hospedaria, conselho, quartel, viveiro).
- Todas as outras: não construídas. Ordem e progresso em `ESTADO_ATUAL.md`.
