# Backlog completo — matriz de rastreabilidade

Cada requisito dos prompts (`PROMPTS_SESSAO.md`) ligado a uma tarefa. Requisitos dos prompts longos agrupados por
tema; nenhum foi descartado (o texto integral está no histórico da conversa).

| ID | Prompt | Requisito | Tarefa | Arquivo/sistema | Estado |
|---|---|---|---|---|---|
| R-001 | P-27 | Folhas finas individuais, estreitas, pontiagudas, curvas, 3D (não cartões largos) | T-052 | malha de grama nova (Blender) | NÃO INICIADA |
| R-002 | P-27 | Densidade muito alta, primeiro plano preenchido, sem chão aparecendo | T-052 | `LGT_Campo`, `grama_terreno.py` | EM ANÁLISE |
| R-003 | P-27 | Material Two Sided Foliage, verde vivo com variação, base escura, pontas iluminadas | T-052 | material de grama novo | NÃO INICIADA |
| R-004 | P-27 | Vento não sincronizado, rajadas | T-052, T-070 | WPO no material | NÃO INICIADA |
| R-005 | P-27/P-26 | Níveis Baixo/Médio/Alto/Ultra reais | T-060 | `DefaultScalability.ini` (grass.DensityScale etc.) | NÃO INICIADA |
| R-006 | P-25 | Tirar árvores de polígono do mundo e pôr realistas | T-051 | `povoar_flora8k.py`, `AEZVegetationScatter` | EM IMPLEMENTAÇÃO |
| R-007 | P-26 | Espécies variadas (folhosas, coníferas, monumentais, arbustos), troncos/galhos detalhados | T-053 | Megaplants, Mobile44, Overgrown, GV | NÃO INICIADA |
| R-008 | P-26 | Nanite Foliage avaliado por malha; LOD/HLOD; vento por tamanho | T-053 | — | NÃO INICIADA |
| R-009 | P-26 | Área de demonstração (carvalho gigante, floresta densa, pinheiro, mágica, cyberpunk) dia/noite | T-053 | — | NÃO INICIADA |
| R-010 | P-33 | Espada Azure Nightblade no Kael (mão e costas) | T-023 | `DA_Hero_Kael_MH`, `DA_Hero_Kael` | NÃO INICIADA |
| R-011 | P-33 | Partículas azuis em volta da espada, parada e em movimento | T-024 | Niagara (Spline VFX/projeto) | NÃO INICIADA |
| R-012 | P-29 | ≥3 idles com respiração/olhar, idle de exploração e de combate | T-040 | animações Paragon/Free Idle | NÃO INICIADA |
| R-013 | P-29 | Sacar ao 1º ataque; guardar após 5–8 s sem combate e sem inimigos perto; interromper ao atacar | T-041 | `AEZHeroCharacter::UpdateWeapon`, montagens | NÃO INICIADA |
| R-014 | P-28/P-34 | Armadura em partes, alta densidade, bevels, placas com espessura, pesos, LODs, PBR com desgaste | T-021 | `Data/Kael/Armadura_Partes` | NÃO INICIADA |
| R-015 | P-23 | WeatherManager, 14 estados, transições, perfis por região | T-070 | — | NÃO INICIADA |
| R-016 | P-23 | Chuva/neve Niagara seguindo o jogador, sem atravessar telhados (volumes de abrigo) | T-070 | — | NÃO INICIADA |
| R-017 | P-23 | Raios/trovões, vento, neblina (height/volumetric/local fog) | T-070 | — | NÃO INICIADA |
| R-018 | P-23 | `MPC_Weather` (molhado, poças, neve) nos materiais | T-070, T-057 | — | NÃO INICIADA |
| R-019 | P-23 | Comandos `weather.*` só em desenvolvimento; `DOC_CLIMA_DINAMICO.md` | T-070 | — | NÃO INICIADA |
| R-020 | P-22 | Inventário dos áudios do web (`INVENTARIO_AUDIO_JOGO_WEB.md`) e migração para `Content/Audio/Legacy_Web` | T-090 | — | NÃO INICIADA |
| R-021 | P-22 | AudioManager, Sound Classes/Submixes, passos por superfície, armas, poderes por classe | T-090 | — | NÃO INICIADA |
| R-022 | P-22 | Fab só grátis com licença conferida; ElevenLabs sem comprar créditos, chave só no ambiente | T-090 | — | NÃO INICIADA |
| R-023 | P-30/P-31 | Auditoria de todos os personagens e classes do web, com caminhos | T-030 | `DOCUMENTACAO_ELENCO_E_CLASSES.md` | NÃO INICIADA |
| R-024 | P-31 | Sera Maga Sacerdote (cabelo branco, olhos azuis, headset, armadura preta/branca/prata com azul) | T-031 | — | PENDENTE DE RECURSO (imagens) |
| R-025 | P-16/P-20 | HUD Premium: bússola, coordenadas, minimapa, atalhos, missões, chat, barra de habilidades, consumíveis | T-080 | `UEZHUDWidget` | EM ANÁLISE |
| R-026 | P-20 | Menu com Créditos; Continuar só com save | T-081 | `L_MenuPrincipal` | NÃO INICIADA |
| R-027 | P-20 | Rastro Niagara curvo e translúcido, faíscas no impacto | T-004, T-044 | — | EM ANÁLISE |
| R-028 | P-21 | Castelo modular explorável (Blender), torre no horizonte, planeta/luas | T-050, T-059 | — | NÃO INICIADA |
| R-029 | P-17 | NPCs femininas em todas as cidades seguras, rotinas | T-033 | `NPCS_FEMININOS.md` | EM ANÁLISE |
| R-030 | P-17 | Cidade cyberpunk subterrânea multinível com interiores | T-055 | — | NÃO INICIADA |
| R-031 | P-32 | Pacote 03: 18 texturas PBR + PDF + ZIP | T-020 | — | PENDENTE DE RECURSO |
| R-032 | P-15 | Dedos no esqueleto do Kael | T-032 | `kael_rig` | NÃO INICIADA |
| R-033 | P-19 | Mapa 20 km com praias | T-054 | `gerar_mundo8k.py` (parametrizável) | AGUARDANDO DEPENDÊNCIA |
| R-034 | P-20 | Baseline e builds PC com métricas | T-011, T-100 | CSV Profiler | EM TESTE |
| R-035 | P-37 | Cada jogável com MetaHuman próprio (não cópia do Kael), armaduras em partes, armas com sockets, sacar/guardar | T-038 | `DA_Hero_*`, `Tools/MetaHuman/*` | AGUARDANDO DEPENDÊNCIA |
| R-036 | P-37 | Seleção de personagem carrega só os recursos do escolhido; integração com save e Character Creator | T-038 | `L_MenuPrincipal`, save | NÃO INICIADA |
