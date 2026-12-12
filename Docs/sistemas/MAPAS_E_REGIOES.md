# Mapas e regiões do Eclipse Zero (auditoria do original)

Gerado por `Tools/Mundo/auditar_mapas.py` a partir de `Data/WebExport/runtime/` (dados lidos do jogo web rodando).
Nomes, níveis, temas e ligações são os do original; nada aqui é inventado. Escala: `TILE` = 56 unidades = 1,65 m;
34 unidades = 1 m. O plano de construção está em `MUNDO_REGIOES.md`; cidades em `CIDADES_SEGURAS.md` e
`CIDADES_PERIGOSAS.md`.

## Resumo

| Item | Quantidade |
|---|---|
| Regiões | 11 |
| Zonas (inclui interiores e andares de masmorra) | 141 |
| Zonas de superfície | 108 |
| Andares de masmorra (instâncias) | 33 |
| Masmorras | 11 |
| Zonas com portal de viagem | 29 |
| Zonas com segredo | 27 |
| Terminais com falas | 20 |
| Assentamentos seguros | 29 |
| Assentamentos/zonas urbanas hostis | 37 |
| Início do jogo | `mercado` |

## Regiões (mapa-múndi do original)

| Ordem | Região | Bioma | Níveis | Posição no mapa (at, r) | Hub | Chefe | Aberta | Zonas | Situação na Unreal |
|---|---|---|---|---|---|---|---|---|---|
| 0 | Ruínas de Carmesin (`carmesin`) | Zona de Corrupção | 1–10 | [0.5, 0.45], 0.15 | `mercado` | GUARDIÃO CARMESIM | sim | 10 | Aurora: praça, Bairro da Muralha, 5 interiores, moradores com rotina, loja (lugar provisório); demais zonas não construídas |
| 1 | Floresta de Velmora (`velmora`) | Floresta | 8–16 | [0.2, 0.28], 0.13 | `velmora_clareira` | GUARDIÃ DAS RAÍZES | não | 25 | Velmora: zonas originais com estruturas, lobos, baús, moradores e loja (sem relevo/água/mata) |
| 2 | Lagoa Cristalina (`lagoa`) | Água / Lago | 12–22 | [0.78, 0.55], 0.12 | `lagoa_cais` | SENTINELA DO ABISMO | não | 6 | não construída |
| 3 | Nexus (`nexus`) | Área Urbana | 10–20 | [0.74, 0.2], 0.12 | `nexus_portao` | ARAUTO DE NEXUS | não | 12 | não construída |
| 4 | Deserto de Seraph (`seraph`) | Deserto | 14–24 | [0.2, 0.7], 0.14 | `seraph_oasis` | FARAÓ DE SUCATA | não | 6 | não construída |
| 5 | Montanhas de Asterion (`asterion`) | Montanha | 18–28 | [0.45, 0.1], 0.12 | `asterion_acampamento` | TITÃ DO PICO | não | 6 | não construída |
| 6 | Cratera de Obsidiano (`obsidiano`) | Vulcânico | 25–40 | [0.52, 0.8], 0.13 | `obsidiano_posto` | NÚCLEO DE OBSIDIANA | não | 6 | não construída |
| 7 | Metrópole Tecnológica (`metropole`) | Megacidade subterrânea | 25–50 | [0.92, 0.37], 0.085 | `metro_centro` | SUPERVISOR ÔMEGA | não | 10 | não construída |
| 8 | Cidade das Ruínas Carmesins (`ruinas`) | Cidade em ruínas | 50–75 | [0.07, 0.45], 0.08 | `rc_cidadela` | REI CARMESIM | não | 9 | não construída |
| 9 | Nexus Zero (`nexuszero`) | Núcleo digital | 75–100 | [0.92, 0.1], 0.075 | `nz_santuario` | NEXUS ZERO | não | 9 | não construída |
| 10 | Cidade Morta (`cidademorta`) | Cidade abandonada | 26–40 | [0.8, 0.86], 0.085 | `cm_barricada` | PACIENTE ZERO | não | 9 | não construída |

## Faixas de progressão

- {"id": "inicial", "nome": "Cidade inicial · Refúgio da Aurora", "lv": [1, 25], "cidade": "aurora", "regioes": ["carmesin", "velmora", "nexus", "lagoa", "seraph", "asterion"]}
- {"id": "metropole", "nome": "Metrópole Tecnológica", "lv": [25, 50], "cidade": "metro_centro", "regioes": ["obsidiano", "metropole", "cidademorta"]}
- {"id": "ruinas", "nome": "Cidade das Ruínas Carmesins", "lv": [50, 75], "cidade": "rc_cidadela", "regioes": ["ruinas"]}
- {"id": "nexuszero", "nome": "Nexus Zero", "lv": [75, 100], "cidade": "nz_santuario", "regioes": ["nexuszero"]}

## Zonas por região

Colunas: grade (r, c) dentro da região · nível · tema · lado em tiles · acampamentos de inimigos · NPCs · marcas.

### Ruínas de Carmesin (`carmesin`)

| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |
|---|---|---|---|---|---|---|---|---|---|
| `aurora` | Refúgio da Aurora | -1, 0 | 1 | aurora | 30 | 0 | 14 | cidade, portal, aberto | construída (Aurora) |
| `portoes` | Portões Partidos | 0, 0 | 2 | carmesin | 44 | 4 | 0 | portal, aberto, terminal | não construída |
| `avenida` | Avenida dos Ecos | 0, 1 | 3 | carmesin | 48 | 5 | 0 | aberto | não construída |
| `vigia` | Torre de Vigia | 0, 2 | 5 | carmesin | 44 | 4 | 0 | aberto, terminal | não construída |
| `mercado` | Mercado Afundado | 1, 0 | 1 | carmesin | 48 | 0 | 6 | hub, portal, aberto | não construída |
| `praca` | Praça Carmesim | 1, 1 | 4 | carmesin | 44 | 4 | 2 | aberto, vila: Vila da Praça, segredo, terminal | não construída |
| `galerias` | Galerias de Serviço | 1, 2 | 5 | carmesin | 48 | 4 | 0 | portal, aberto | não construída |
| `laboratorio` | Laboratório Esquecido | 2, 0 | 4 | carmesin | 44 | 4 | 1 | aberto, terminal | não construída |
| `fendas` | Fendas Rubras | 2, 1 | 6 | carmesin | 48 | 5 | 0 | aberto | não construída |
| `coracao` | Coração Carmesim | 2, 2 | 8 | carmesin | 44 | 4 | 0 | aberto | não construída |

### Floresta de Velmora (`velmora`)

| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |
|---|---|---|---|---|---|---|---|---|---|
| `velmora_clareira` | Clareira dos Sinais | 0, 0 | 8 | floresta | 46 | 0 | 3 | hub, portal, aberto | estruturas e inimigos (Velmora) |
| `velmora_trilha` | Trilha dos Galhos Mortos | 0, 1 | 9 | floresta | 50 | 8 | 0 | aberto | estruturas e inimigos (Velmora) |
| `velmora_ruinas` | Ruínas Engolidas | 0, 2 | 11 | floresta | 46 | 7 | 0 | aberto, terminal | estruturas e inimigos (Velmora) |
| `velmora_campos_vento` | Campos do Vento | 0, 3 | 11 | floresta | 60 | 4 | 0 | aberto, território: campo | estruturas e inimigos (Velmora) |
| `velmora_pedramusgo` | Vilarejo de Pedramusgo | 0, 4 | 12 | floresta | 62 | 0 | 3 | seguro, portal, aberto, vila: Vilarejo de Pedramusgo, território: vila | estruturas e inimigos (Velmora) |
| `velmora_raizes` | Túnel das Raízes | 1, 0 | 12 | floresta | 50 | 7 | 0 | portal, aberto | estruturas e inimigos (Velmora) |
| `velmora_lago` | Lago Escuro | 1, 1 | 13 | floresta | 46 | 8 | 2 | aberto, vila: Vilarejo do Lago Escuro, segredo | estruturas e inimigos (Velmora) |
| `velmora_coracao` | Coração de Velmora | 1, 2 | 15 | floresta | 50 | 8 | 0 | aberto | estruturas e inimigos (Velmora) |
| `velmora_corujas` | Bosque das Corujas | 1, 3 | 12 | floresta | 64 | 4 | 0 | aberto, território: bosque | estruturas e inimigos (Velmora) |
| `velmora_forte` | Forte Abandonado | 1, 4 | 13 | floresta | 60 | 4 | 0 | aberto, território: forte | estruturas e inimigos (Velmora) |
| `velmora_prado` | Prado das Flores | 2, 0 | 10 | floresta | 62 | 4 | 0 | aberto, território: campo | estruturas e inimigos (Velmora) |
| `velmora_vau` | Vau do Rio Escuro | 2, 1 | 11 | floresta | 64 | 5 | 0 | aberto, território: rio | estruturas e inimigos (Velmora) |
| `velmora_aqueduto` | Ruínas do Aqueduto | 2, 2 | 12 | floresta | 60 | 4 | 0 | aberto, território: ruina, terminal | estruturas e inimigos (Velmora) |
| `velmora_feno` | Campos de Feno | 2, 3 | 13 | floresta | 62 | 4 | 0 | aberto, território: campo | estruturas e inimigos (Velmora) |
| `velmora_mata_fechada` | Mata Fechada | 2, 4 | 14 | floresta | 64 | 2 | 0 | aberto, território: bosque, segredo | estruturas e inimigos (Velmora) |
| `velmora_moinho` | Vilarejo do Moinho | 3, 0 | 11 | floresta | 60 | 0 | 3 | seguro, portal, aberto, vila: Vilarejo do Moinho, território: vila | estruturas e inimigos (Velmora) |
| `velmora_ponte_velha` | Ponte Velha | 3, 1 | 12 | floresta | 62 | 4 | 0 | aberto, território: rio | estruturas e inimigos (Velmora) |
| `velmora_pedras` | Planície das Pedras | 3, 2 | 13 | floresta | 64 | 2 | 0 | aberto, território: campo | estruturas e inimigos (Velmora) |
| `velmora_cacadores` | Acampamento dos Caçadores | 3, 3 | 14 | floresta | 60 | 4 | 0 | aberto, território: forte | estruturas e inimigos (Velmora) |
| `velmora_colinas` | Colinas Verdes | 3, 4 | 15 | floresta | 62 | 3 | 0 | aberto, território: campo | estruturas e inimigos (Velmora) |
| `velmora_sombrio` | Bosque Sombrio | 4, 0 | 12 | floresta | 64 | 3 | 0 | aberto, território: bosque, segredo | estruturas e inimigos (Velmora) |
| `velmora_curva` | Curva do Rio | 4, 1 | 13 | floresta | 60 | 4 | 0 | aberto, território: rio | estruturas e inimigos (Velmora) |
| `velmora_garcas` | Lago das Garças | 4, 2 | 14 | floresta | 62 | 2 | 0 | aberto, território: lago | estruturas e inimigos (Velmora) |
| `velmora_torre_caida` | Torre de Vigia Caída | 4, 3 | 15 | floresta | 64 | 4 | 0 | aberto, território: ruina, terminal | estruturas e inimigos (Velmora) |
| `velmora_fim_mata` | Fim da Mata | 4, 4 | 16 | floresta | 60 | 3 | 0 | aberto, território: bosque | estruturas e inimigos (Velmora) |

### Lagoa Cristalina (`lagoa`)

| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |
|---|---|---|---|---|---|---|---|---|---|
| `lagoa_cais` | Cais Luminoso | 0, 0 | 12 | lagoa | 46 | 0 | 3 | hub, portal, aberto | não construída |
| `lagoa_ilha` | Ilha dos Cristais | 0, 1 | 13 | lagoa | 50 | 8 | 2 | aberto, vila: Vila dos Pescadores | não construída |
| `lagoa_farol` | Farol Apagado | 0, 2 | 15 | lagoa | 46 | 7 | 0 | aberto, terminal | não construída |
| `lagoa_recife` | Recife de Vidro | 1, 0 | 16 | lagoa | 50 | 7 | 0 | portal, aberto | não construída |
| `lagoa_submersa` | Ruínas Submersas | 1, 1 | 18 | lagoa | 46 | 8 | 0 | aberto, segredo | não construída |
| `lagoa_abismo` | Borda do Abismo | 1, 2 | 20 | lagoa | 50 | 8 | 0 | aberto | não construída |

### Nexus (`nexus`)

| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |
|---|---|---|---|---|---|---|---|---|---|
| `aurora_animais` | Viveiro dos Alves | -70, -60 | 1 | interior | 10 | 0 | 2 | cidade, distrito: interior | construída (Aurora) |
| `aurora_quartel` | Quartel da Guarda | -68, -60 | 1 | interior_pedra | 11 | 0 | 2 | cidade, distrito: interior | construída (Aurora) |
| `aurora_conselho` | Conselho da Aurora | -66, -60 | 1 | interior_pedra | 11 | 0 | 2 | cidade, distrito: interior | construída (Aurora) |
| `aurora_hospedaria` | Hospedaria da Chama | -64, -60 | 1 | interior | 10 | 0 | 2 | cidade, distrito: interior | construída (Aurora) |
| `aurora_taverna` | Taverna do Javali Dourado | -62, -60 | 1 | interior | 11 | 0 | 2 | cidade, distrito: interior | construída (Aurora) |
| `aurora_bairro` | Bairro da Muralha | -60, -60 | 1 | bairro | 28 | 0 | 6 | cidade, distrito: bairro | construída (Aurora) |
| `nexus_portao` | Portão de Nexus | 0, 0 | 10 | metropole | 15 | 0 | 3 | hub, portal | não construída |
| `nexus_avenida` | Avenida Central | 0, 1 | 12 | metropole | 16 | 3 | 1 |  | não construída |
| `nexus_metro` | Metrô Abandonado | 0, 2 | 14 | tunnel | 17 | 2 | 1 | terminal | não construída |
| `nexus_mercado` | Mercado Vertical | 1, 0 | 15 | metropole | 15 | 2 | 3 | portal, vila: Mercado Vertical | não construída |
| `nexus_laboratorio` | Laboratório Corporativo | 1, 1 | 17 | lab | 16 | 3 | 0 | segredo | não construída |
| `nexus_cupula` | Cúpula do Arauto | 1, 2 | 19 | tower | 17 | 3 | 0 |  | não construída |

### Deserto de Seraph (`seraph`)

| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |
|---|---|---|---|---|---|---|---|---|---|
| `seraph_oasis` | Oásis de Seraph | 0, 0 | 14 | deserto | 46 | 0 | 4 | hub, portal, aberto | não construída |
| `seraph_dunas` | Mar de Dunas | 0, 1 | 15 | deserto | 50 | 8 | 0 | aberto | não construída |
| `seraph_canion` | Cânion Rubro | 0, 2 | 17 | deserto | 46 | 7 | 0 | aberto | não construída |
| `seraph_templo` | Templo Soterrado | 1, 0 | 19 | cathedral | 15 | 2 | 0 | portal, terminal | não construída |
| `seraph_ruinas` | Cidade Engolida | 1, 1 | 21 | deserto | 46 | 8 | 0 | aberto, segredo | não construída |
| `seraph_tumba` | Tumba do Faraó de Sucata | 1, 2 | 23 | deserto | 50 | 8 | 0 | aberto | não construída |

### Montanhas de Asterion (`asterion`)

| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |
|---|---|---|---|---|---|---|---|---|---|
| `asterion_acampamento` | Acampamento da Encosta | 0, 0 | 18 | neve | 46 | 0 | 4 | hub, portal, aberto | não construída |
| `asterion_passo` | Passo Gelado | 0, 1 | 20 | neve | 50 | 8 | 0 | aberto | não construída |
| `asterion_caverna` | Cavernas de Gelo | 0, 2 | 22 | tunnel | 17 | 2 | 0 | terminal | não construída |
| `asterion_fortaleza` | Fortaleza da Vigília | 1, 0 | 24 | neve | 50 | 7 | 2 | portal, aberto, vila: Guarnição da Vigília | não construída |
| `asterion_geleira` | Geleira Partida | 1, 1 | 25 | neve | 46 | 8 | 0 | aberto, segredo | não construída |
| `asterion_pico` | Pico de Asterion | 1, 2 | 27 | neve | 50 | 8 | 0 | aberto | não construída |

### Cratera de Obsidiano (`obsidiano`)

| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |
|---|---|---|---|---|---|---|---|---|---|
| `obsidiano_posto` | Posto da Borda | 0, 0 | 25 | vulcao | 46 | 0 | 4 | hub, portal, aberto | não construída |
| `obsidiano_rios` | Rios de Lava | 0, 1 | 28 | vulcao | 50 | 8 | 0 | aberto | não construída |
| `obsidiano_forja` | Forja Antiga | 0, 2 | 31 | vulcao | 46 | 7 | 0 | aberto, terminal | não construída |
| `obsidiano_fendas` | Fendas Ardentes | 1, 0 | 33 | vulcao | 50 | 7 | 0 | portal, aberto | não construída |
| `obsidiano_cratera` | Cratera Viva | 1, 1 | 36 | vulcao | 46 | 8 | 0 | aberto, segredo | não construída |
| `obsidiano_nucleo` | Núcleo de Obsidiana | 1, 2 | 39 | vulcao | 50 | 8 | 0 | aberto | não construída |

### Metrópole Tecnológica (`metropole`)

| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |
|---|---|---|---|---|---|---|---|---|---|
| `metro_pub` | Pulso Neon | -90, -90 | 1 | interior_neon | 13 | 0 | 1 | cidade, distrito: interior | não construída |
| `metro_porto` | Porto Aéreo | 0, 0 | 27 | metropole | 15 | 0 | 0 | seguro, portal | não construída |
| `metro_torres` | Torres de Vidro | 0, 1 | 30 | tower | 16 | 0 | 0 | seguro, terminal | não construída |
| `metro_trilhos` | Trilhos Suspensos | 0, 2 | 33 | metropole | 17 | 0 | 0 | seguro | não construída |
| `metro_mercado` | Mercado Neon | 1, 0 | 31 | refuge | 15 | 0 | 2 | seguro, vila: Mercado Neon, segredo | não construída |
| `metro_centro` | Praça Central da Metrópole | 1, 1 | 28 | metropole | 24 | 0 | 8 | hub, seguro, portal, vila: Praça Central | não construída |
| `metro_industrial` | Distrito Industrial | 1, 2 | 36 | tunnel | 17 | 0 | 0 | seguro, terminal | não construída |
| `metro_subnivel` | Subníveis | 2, 0 | 40 | tunnel | 15 | 0 | 0 | seguro, portal | não construída |
| `metro_arcologia` | Arcologia Verde | 2, 1 | 44 | lab | 16 | 0 | 0 | seguro, segredo | não construída |
| `metro_nucleo` | Núcleo Ômega | 2, 2 | 48 | tower | 17 | 0 | 0 | seguro | não construída |

### Cidade das Ruínas Carmesins (`ruinas`)

| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |
|---|---|---|---|---|---|---|---|---|---|
| `rc_portao` | Portão Partido | 0, 0 | 52 | carmim | 15 | 2 | 0 | portal | não construída |
| `rc_catedral` | Catedral Rachada | 0, 1 | 55 | cathedral | 16 | 3 | 0 | terminal | não construída |
| `rc_mercado` | Mercado das Cinzas | 0, 2 | 57 | carmim | 17 | 2 | 0 |  | não construída |
| `rc_aqueduto` | Aqueduto Vermelho | 1, 0 | 58 | tunnel | 15 | 2 | 0 | segredo | não construída |
| `rc_cidadela` | Cidadela dos Sobreviventes | 1, 1 | 53 | carmim | 24 | 0 | 6 | hub, portal, vila: Cidadela | não construída |
| `rc_biblioteca` | Biblioteca Afundada | 1, 2 | 62 | cathedral | 17 | 2 | 0 | terminal | não construída |
| `rc_quartel` | Quartel da Legião Rubra | 2, 0 | 66 | carmim | 15 | 2 | 0 | portal | não construída |
| `rc_jardins` | Jardins de Sangue | 2, 1 | 70 | carmim | 16 | 3 | 0 | segredo | não construída |
| `rc_trono` | Salão do Trono Carmesim | 2, 2 | 74 | cathedral | 17 | 3 | 0 |  | não construída |

### Nexus Zero (`nexuszero`)

| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |
|---|---|---|---|---|---|---|---|---|---|
| `nz_borda` | Borda do Código | 0, 0 | 77 | nulo | 15 | 2 | 0 | portal | não construída |
| `nz_arquivo` | Arquivo Infinito | 0, 1 | 80 | nulo | 16 | 3 | 0 | terminal | não construída |
| `nz_espelho` | Cidade-Espelho | 0, 2 | 84 | metropole | 17 | 2 | 0 |  | não construída |
| `nz_servidores` | Salões de Servidores | 1, 0 | 82 | lab | 15 | 2 | 0 | segredo | não construída |
| `nz_santuario` | Santuário da Resistência | 1, 1 | 78 | nulo | 24 | 0 | 6 | hub, portal, vila: Santuário | não construída |
| `nz_fenda` | Fenda de Dados | 1, 2 | 88 | nulo | 17 | 2 | 0 | terminal | não construída |
| `nz_torre` | Torre do Arauto Primeiro | 2, 0 | 92 | tower | 15 | 2 | 0 | portal | não construída |
| `nz_vazio` | Mar do Vazio | 2, 1 | 95 | nulo | 16 | 3 | 0 | segredo | não construída |
| `nz_nucleo` | Núcleo Zero | 2, 2 | 99 | nulo | 17 | 3 | 0 |  | não construída |

### Cidade Morta (`cidademorta`)

| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |
|---|---|---|---|---|---|---|---|---|---|
| `cm_barricada` | Barricada da Estrada | 0, 0 | 26 | abandonada | 46 | 0 | 4 | hub, portal, aberto | não construída |
| `cm_avenida` | Avenida dos Carros Parados | 0, 1 | 27 | abandonada | 50 | 5 | 0 | aberto | não construída |
| `cm_bloco17` | Bloco 17 | 0, 2 | 28 | abandonada | 46 | 6 | 0 | aberto, terminal | não construída |
| `cm_mercado` | Mercado Saqueado | 1, 0 | 30 | abandonada | 50 | 4 | 0 | aberto | não construída |
| `cm_praca` | Praça do Relógio Parado | 1, 1 | 31 | abandonada | 46 | 5 | 0 | portal, aberto | não construída |
| `cm_hospital` | Hospital São Lázaro | 1, 2 | 33 | abandonada | 50 | 6 | 0 | aberto, terminal | não construída |
| `cm_galpoes` | Galpões da Estação | 2, 0 | 34 | abandonada | 46 | 4 | 0 | aberto, segredo | não construída |
| `cm_torres` | Torres Tomadas | 2, 1 | 36 | abandonada | 50 | 5 | 0 | aberto | não construída |
| `cm_marco_zero` | Marco Zero | 2, 2 | 38 | abandonada | 46 | 7 | 0 | aberto | não construída |

## Masmorras (níveis à parte, entrada por portal na zona)

| Masmorra | Nome | Região | Zona de entrada | Oculta | Tema | Nível | Inimigos | Chefe | Andares |
|---|---|---|---|---|---|---|---|---|---|
| `catacumbas` | Catacumbas Carmesins | carmesin | `fendas` | sim | tunnel | 7 | rastejador, enxame, cacador, sacerdote | ARQUIVISTA RUBRO | 3 |
| `raiz_profunda` | Raiz Profunda | velmora | `velmora_raizes` | sim | cathedral | 13 | lobo_raiz, esporo, rastejador | CORAÇÃO DE ESPOROS | 3 |
| `gruta` | Gruta Submersa | lagoa | `lagoa_submersa` | sim | tunnel | 19 | medusa, carangueijo, sacerdote | REI DA MARÉ BAIXA | 3 |
| `cofre` | Cofre Corporativo | nexus | `nexus_laboratorio` | não | lab | 18 | drone, atirador, legionario | GUARDIÃO DO COFRE | 3 |
| `tumba` | Tumba Esquecida | seraph | `seraph_ruinas` | sim | cathedral | 22 | escorpiao, sacerdote, legionario | ESCRIBA SEM ROSTO | 3 |
| `eco` | Caverna do Eco | asterion | `asterion_caverna` | sim | tunnel | 24 | lobo_neve, golem_gelo, drone | ECO DO PICO | 3 |
| `primeiro_fogo` | Câmara do Primeiro Fogo | obsidiano | `obsidiano_forja` | sim | lab | 34 | magma, diabrete, legionario | O PRIMEIRO FORJADOR | 3 |
| `cofre_omega` | Cofre Ômega | metropole | `metro_subnivel` | sim | lab | 42 | sentinela_neon, executor, atirador, lobo_neon | SUPERVISOR ÔMEGA | 3 |
| `cripta_real` | Cripta Real | ruinas | `rc_catedral` | sim | cathedral | 60 | espectro, cavaleiro_rubro, enxame | PRIMEIRO CAVALEIRO | 3 |
| `raiz_codigo` | Raiz do Código | nexuszero | `nz_fenda` | sim | tower | 90 | fragmento, arauto_nulo, golem_dados | O COMPILADOR | 3 |
| `subsolo_lazaro` | Subsolo do São Lázaro | cidademorta | `cm_hospital` | não | lab | 35 | zumbi, zumbi_errante, zumbi_bruto, zumbi_surpresa | O CIRURGIÃO | 3 |

## Conexões

- **Dentro de cada região:** as zonas são vizinhas na grade (r, c) e o jogador passa andando de uma para outra.
- **Portais de viagem** (zonas marcadas `portal`): `portoes`, `mercado`, `galerias`, `velmora_clareira`, `velmora_raizes`, `lagoa_cais`, `lagoa_recife`, `nexus_portao`, `nexus_mercado`, `seraph_oasis`, `seraph_templo`, `asterion_acampamento`, `asterion_fortaleza`, `obsidiano_posto`, `obsidiano_fendas`, `metro_porto`, `metro_centro`, `metro_subnivel`, `rc_portao`, `rc_cidadela`, `rc_quartel`, `nz_borda`, `nz_santuario`, `nz_torre`, `aurora`, `cm_barricada`, `cm_praca`, `velmora_pedramusgo`, `velmora_moinho`.
- **Entre regiões:** pelo mapa-múndi (posição `at` de cada região) e pelos portais dos hubs. No mundo contínuo da
  Unreal as regiões ficam nas posições do mapa-múndi, ligadas por estradas e terreno de transição (conteúdo novo,
  marcado como tal em `MUNDO_REGIOES.md`).
- **Masmorras:** entrada na zona indicada; níveis à parte com carregamento (permitido para áreas especiais).
