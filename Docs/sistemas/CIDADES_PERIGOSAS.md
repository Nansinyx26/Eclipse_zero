# Cidades e assentamentos perigosos

Gerado por `Tools/Mundo/auditar_mapas.py`. Critério (marcas do original): vila com nome e acampamentos de inimigos,
território `forte` com acampamentos, ou zona com acampamentos nas regiões urbanas hostis (temas abandonada, carmim,
nulo, metrópole, torre, laboratório, carmesin). 37 zonas.

Direção visual pedida: arquitetura degradada, ruas perigosas, fortificações, inimigos e chefes, iluminação sombria
sem prejudicar a visibilidade, identidade própria por região (cada uma com paleta e composição diferentes).

| Zona | Nome | Região | Nível | Tema | NPCs | Acamp. | Marcas | Situação na Unreal |
|---|---|---|---|---|---|---|---|---|
| `portoes` | Portões Partidos | Ruínas de Carmesin | 2 | carmesin | 0 | 4 | portal | não construída |
| `avenida` | Avenida dos Ecos | Ruínas de Carmesin | 3 | carmesin | 0 | 5 |  | não construída |
| `vigia` | Torre de Vigia | Ruínas de Carmesin | 5 | carmesin | 0 | 4 |  | não construída |
| `praca` | Praça Carmesim | Ruínas de Carmesin | 4 | carmesin | 2 | 4 | vila: Vila da Praça | não construída |
| `galerias` | Galerias de Serviço | Ruínas de Carmesin | 5 | carmesin | 0 | 4 | portal | não construída |
| `laboratorio` | Laboratório Esquecido | Ruínas de Carmesin | 4 | carmesin | 1 | 4 |  | não construída |
| `fendas` | Fendas Rubras | Ruínas de Carmesin | 6 | carmesin | 0 | 5 |  | não construída |
| `coracao` | Coração Carmesim | Ruínas de Carmesin | 8 | carmesin | 0 | 4 |  | não construída |
| `velmora_lago` | Lago Escuro | Floresta de Velmora | 13 | floresta | 2 | 8 | vila: Vilarejo do Lago Escuro | estruturas e inimigos (Velmora) |
| `velmora_forte` | Forte Abandonado | Floresta de Velmora | 13 | floresta | 0 | 4 | território: forte | estruturas e inimigos (Velmora) |
| `velmora_cacadores` | Acampamento dos Caçadores | Floresta de Velmora | 14 | floresta | 0 | 4 | território: forte | estruturas e inimigos (Velmora) |
| `lagoa_ilha` | Ilha dos Cristais | Lagoa Cristalina | 13 | lagoa | 2 | 8 | vila: Vila dos Pescadores | não construída |
| `nexus_avenida` | Avenida Central | Nexus | 12 | metropole | 1 | 3 |  | não construída |
| `nexus_mercado` | Mercado Vertical | Nexus | 15 | metropole | 3 | 2 | portal, vila: Mercado Vertical | não construída |
| `nexus_laboratorio` | Laboratório Corporativo | Nexus | 17 | lab | 0 | 3 |  | não construída |
| `nexus_cupula` | Cúpula do Arauto | Nexus | 19 | tower | 0 | 3 |  | não construída |
| `asterion_fortaleza` | Fortaleza da Vigília | Montanhas de Asterion | 24 | neve | 2 | 7 | portal, vila: Guarnição da Vigília | não construída |
| `rc_portao` | Portão Partido | Cidade das Ruínas Carmesins | 52 | carmim | 0 | 2 | portal | não construída |
| `rc_mercado` | Mercado das Cinzas | Cidade das Ruínas Carmesins | 57 | carmim | 0 | 2 |  | não construída |
| `rc_quartel` | Quartel da Legião Rubra | Cidade das Ruínas Carmesins | 66 | carmim | 0 | 2 | portal | não construída |
| `rc_jardins` | Jardins de Sangue | Cidade das Ruínas Carmesins | 70 | carmim | 0 | 3 |  | não construída |
| `nz_borda` | Borda do Código | Nexus Zero | 77 | nulo | 0 | 2 | portal | não construída |
| `nz_arquivo` | Arquivo Infinito | Nexus Zero | 80 | nulo | 0 | 3 |  | não construída |
| `nz_espelho` | Cidade-Espelho | Nexus Zero | 84 | metropole | 0 | 2 |  | não construída |
| `nz_servidores` | Salões de Servidores | Nexus Zero | 82 | lab | 0 | 2 |  | não construída |
| `nz_fenda` | Fenda de Dados | Nexus Zero | 88 | nulo | 0 | 2 |  | não construída |
| `nz_torre` | Torre do Arauto Primeiro | Nexus Zero | 92 | tower | 0 | 2 | portal | não construída |
| `nz_vazio` | Mar do Vazio | Nexus Zero | 95 | nulo | 0 | 3 |  | não construída |
| `nz_nucleo` | Núcleo Zero | Nexus Zero | 99 | nulo | 0 | 3 |  | não construída |
| `cm_avenida` | Avenida dos Carros Parados | Cidade Morta | 27 | abandonada | 0 | 5 |  | não construída |
| `cm_bloco17` | Bloco 17 | Cidade Morta | 28 | abandonada | 0 | 6 |  | não construída |
| `cm_mercado` | Mercado Saqueado | Cidade Morta | 30 | abandonada | 0 | 4 |  | não construída |
| `cm_praca` | Praça do Relógio Parado | Cidade Morta | 31 | abandonada | 0 | 5 | portal | não construída |
| `cm_hospital` | Hospital São Lázaro | Cidade Morta | 33 | abandonada | 0 | 6 |  | não construída |
| `cm_galpoes` | Galpões da Estação | Cidade Morta | 34 | abandonada | 0 | 4 |  | não construída |
| `cm_torres` | Torres Tomadas | Cidade Morta | 36 | abandonada | 0 | 5 |  | não construída |
| `cm_marco_zero` | Marco Zero | Cidade Morta | 38 | abandonada | 0 | 7 |  | não construída |

## Situação
- Velmora: Forte Abandonado e Acampamento dos Caçadores têm estruturas e lobos; sem ambientação própria.
- Todas as outras: não construídas.
