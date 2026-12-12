# Checklist detalhado — todos os prompts

Cada detalhe de cada prompt, com estado real e evidência. Gerado por `Tools/Tarefas/gerar_checklist.py`
(edite lá e rode de novo). Só vira **CONCLUÍDA E VALIDADA** com teste no editor/jogo e evidência.
Painel das tarefas: `TAREFAS_MESTRE.md`. Origem dos pedidos: `PROMPTS_SESSAO.md`.

## Resumo

| Bloco | Prompt | Tarefa | Itens | Validados | Em andamento | Aguardando/recurso | Não iniciados |
|---|---|---|---|---|---|---|---|
| Central de tarefas e organização | P-32 | T-010 | 10 | 6 | 2 | 2 | 0 |
| Árvores realistas (trocar as de polígono) | P-24, P-25, P-26 | T-051 | 9 | 9 | 0 | 0 | 0 |
| Nanite Foliage + Dynamic Wind | P-35 | T-058 | 17 | 10 | 1 | 1 | 5 |
| Sistema avançado de árvores / árvores com Nanite | P-26 (dois prompts) | T-053, T-060 | 20 | 0 | 7 | 1 | 12 |
| Clima dinâmico | P-23 | T-070 | 21 | 8 | 12 | 1 | 0 |
| Áudio completo | P-22 | T-090 | 24 | 0 | 0 | 1 | 23 |
| Auditoria do elenco e das classes | P-30, P-31 | T-030 | 7 | 0 | 0 | 0 | 7 |
| Elenco jogável com MetaHuman (Drako, Lyra, Orion, Sera) | P-31, P-37, P-38 | T-031, T-038 | 16 | 2 | 0 | 6 | 8 |
| Espada do Kael: Azure Nightblade + partículas azuis | P-33 | T-023, T-024 | 9 | 8 | 1 | 0 | 0 |
| Não cair do mapa | P-40 | T-062 | 8 | 5 | 2 | 0 | 1 |
| Idles e guardar a arma (todos os jogáveis) | P-29, P-39 | T-040, T-041 | 14 | 0 | 3 | 0 | 11 |
| NPCs com MetaHuman | P-36 | T-037, T-033 | 22 | 1 | 4 | 0 | 17 |
| **Total** | | | **177** | **49** | **32** | **12** | **84** |

## 1. Central de tarefas e organização — P-32 (T-010)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D01.01 | Levantar todos os pedidos da conversa e registrar em `PROMPTS_SESSAO.md` | **CONCLUÍDA E VALIDADA** | P-01…P-38 registrados |
| D01.02 | Ler integralmente os PDFs (Doc 01 e Doc 02) e ligar requisitos às tarefas | **CONCLUÍDA E VALIDADA** | `Docs/sistemas/COMPARACAO_DOCUMENTACAO_PC.md` |
| D01.03 | Criar TAREFAS_MESTRE, BACKLOG_COMPLETO, MAPA_DE_DEPENDENCIAS, REGISTRO_DE_IMPLEMENTACAO, RELATORIO_DE_TESTES | **CONCLUÍDA E VALIDADA** | `Docs/Tarefas/` |
| D01.04 | Matriz de rastreabilidade requisito → tarefa | **CONCLUÍDA E VALIDADA** | `BACKLOG_COMPLETO.md` + este checklist |
| D01.05 | Registrar conflitos entre instruções | **CONCLUÍDA E VALIDADA** | `PROMPTS_SESSAO.md` § Conflitos |
| D01.06 | Backup antes das mudanças | **CONCLUÍDA E VALIDADA** | `Backups/2026-11-23_baseline_8k`, `Saved/*.bak_*` |
| D01.07 | Pacote 03: 18 materiais PBR, mapas separados, PDF com fichas, ZIP | PENDENTE DE RECURSO | pacote/documento não encontrado no projeto nem na área de trabalho |
| D01.08 | Armadura de referência (só a armadura) para o Meshy | PENDENTE DE RECURSO | falta a imagem/vídeo da armadura de referência |
| D01.09 | Executar as tarefas uma por vez, com teste e registro | EM IMPLEMENTAÇÃO | em curso: T-051/T-058 |
| D01.10 | Documentar ao fim de cada sessão (GUIA, ESTADO, BUGS, tarefas) | EM IMPLEMENTAÇÃO | feito a cada etapa; revisão final ao encerrar |

## 2. Árvores realistas (trocar as de polígono) — P-24, P-25, P-26 (T-051)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D02.01 | Auditar árvores existentes (kit low-poly do web e pacotes do Fab) | **CONCLUÍDA E VALIDADA** | kit em `/Game/EclipseZero/Environments/Nature`; caminhos dos pacotes levantados |
| D02.02 | Espalhador aceitar malhas com esqueleto (`SkinnedMeshes`, `UInstancedSkinnedMeshComponent`) | **CONCLUÍDA E VALIDADA** | compilado; 48.653 instâncias geradas |
| D02.03 | Receitas por bioma com espécies realistas (Megaplants, Mobile44, carvalho, arbustos GV, rochas Quarry) | **CONCLUÍDA E VALIDADA** | `Tools/Mundo/povoar_flora8k.py` |
| D02.04 | Tirar as árvores de polígono do mundo de 8 km (arquivos preservados) | **CONCLUÍDA E VALIDADA** | fotos dos 6 biomas sem nenhuma árvore low-poly: `Docs/Evidencias/Mundo8k/bioma_*.png` |
| D02.05 | Colocar as árvores realistas na floresta | **CONCLUÍDA E VALIDADA** | `Docs/Evidencias/Mundo8k/floresta_realista_3_pie_folhas.png` (PIE) |
| D02.06 | Folhas das Megaplants aparecendo | **CONCLUÍDA E VALIDADA** | antes/depois `megaplant_sem_nanite_foliage.png` → `megaplant_com_nanite_foliage.png`; no jogo: `floresta_realista_3_pie_folhas.png` |
| D02.07 | Vento nas Megaplants (Dynamic Wind) | **CONCLUÍDA E VALIDADA** | calmaria 12 % × brisa 41 % de pixels mudando nas copas; `vento_forte_quadro_a/b.png` |
| D02.08 | Desempenho medido na floresta (FPS, GPU, memória) | **CONCLUÍDA E VALIDADA** | 1440p fora do editor: floresta GPU 9,87 ms, 60 fps estáveis, 6,2 GB (`Profile(20261127_175122).csv`) |
| D02.09 | Fotos por bioma (floresta, campo, neve, sombrio, areia, rocha) | **CONCLUÍDA E VALIDADA** | `Docs/Evidencias/Mundo8k/bioma_*.png` (neve refeita: `bioma_neve_2.png`) |

## 3. Nanite Foliage + Dynamic Wind — P-35 (T-058)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D03.01 | Auditar na 5.8.4: Nanite Assemblies/Foliage/Skinning, PVE, Dynamic Wind, Instanced Skinned Mesh, PCG, WPO, SimpleGrassWind | **CONCLUÍDA E VALIDADA** | código da engine e do plugin conferidos; `DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md` §1 |
| D03.02 | Separar disponível × experimental × de outra versão | **CONCLUÍDA E VALIDADA** | tabela em `Docs/sistemas/DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md` |
| D03.03 | Ligar Dynamic Wind e Procedural Vegetation Editor | **CONCLUÍDA E VALIDADA** | `.uproject` (backup); editor abre e compila |
| D03.04 | Ligar Nanite Foliage no projeto | **CONCLUÍDA E VALIDADA** | `DefaultEngine.ini` `r.Nanite.Foliage=1` (backup); folhas aparecem: `megaplant_com_nanite_foliage.png` |
| D03.05 | Árvores com troncos, galhos e folhas 3D (sem depender de planos transparentes) | **CONCLUÍDA E VALIDADA** | Megaplants com Nanite Foliage no jogo: `floresta_realista_3_pie_folhas.png` |
| D03.06 | Priorizar Nanite Assemblies quando suportado | NÃO INICIADA | — |
| D03.07 | Configurar Dynamic Wind: esqueletos, grupos de ossos, influência | **CONCLUÍDA E VALIDADA** | grupos das Megaplants + `DA_VentoDinamico` (UDynamicWindData) como provedor das instâncias |
| D03.08 | Movimento diferente para folhas, galhos finos e grossos | EM TESTE | feito pelos grupos de simulação do Dynamic Wind; falta avaliação visual de perto por espécie |
| D03.09 | Instanciamento de malhas com esqueleto | **CONCLUÍDA E VALIDADA** | 2.824 componentes, 48.637 instâncias, vento ativo em todos |
| D03.10 | Teste de desempenho na GPU (RTX 5070) | **CONCLUÍDA E VALIDADA** | 1440p: campo 7,25 ms, floresta 9,87 ms de GPU, 60 fps |
| D03.11 | Alternativa WPO/SimpleGrassWind se o Dynamic Wind falhar (documentar diferença) | AGUARDANDO DEPENDÊNCIA | depende do teste do Dynamic Wind |
| D03.12 | Vento ligado ao clima: direção, velocidade, intensidade, rajadas, tempestade, calmaria | **CONCLUÍDA E VALIDADA** | SetWeather chama SetBaseWind/SetGusts (calmaria 0,2 na neblina … 3,5 na nevasca) |
| D03.13 | Desempenho: HLOD, World Partition, Animation Min Screen Size, sem excesso de WPO/sombras | NÃO INICIADA | — |
| D03.14 | Protótipo: carvalho, pinheiro, folha larga, árvore mágica | NÃO INICIADA | — |
| D03.15 | Testes: perto, média, longe; vento fraco, forte, tempestade | NÃO INICIADA | — |
| D03.16 | Critérios: folhas sem sumir, volume à distância, PCG/WP compatíveis, desempenho medido | NÃO INICIADA | — |
| D03.17 | `DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md` | **CONCLUÍDA E VALIDADA** | `Docs/sistemas/DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md` |

## 4. Sistema avançado de árvores / árvores com Nanite — P-26 (dois prompts) (T-053, T-060)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D04.01 | Auditoria: malhas, materiais, Foliage Types, ISM/HISM, PCG, vento, LOD/HLOD, Nanite, colisões, WP | EM ANÁLISE | parcial: espalhador HISM próprio, sem Foliage Types/PCG |
| D04.02 | Biblioteca de espécies: folhas largas, coníferas, monumentais, arbustos | EM IMPLEMENTAÇÃO | Megaplants + Mobile44 + carvalho + GV |
| D04.03 | Medievais: carvalho gigante/antigo, pinheiro, abeto, bétula, salgueiro, copa larga, seca, musgo, milenar | NÃO INICIADA | faltam várias espécies |
| D04.04 | Fantasia: monumentais, raízes expostas, cristais, mágicas, folhas azuladas, flores, troncos ocos | NÃO INICIADA | — |
| D04.05 | Regiões frias: pinheiros nevados, abetos, congeladas, sem folhas | EM ANÁLISE | cipreste e amieiro nu na neve |
| D04.06 | Cyberpunk: urbanas, cultivadas, iluminadas, jardins suspensos, bioluminescentes | AGUARDANDO DEPENDÊNCIA | T-055 |
| D04.07 | Troncos, raízes e galhos detalhados; raízes no chão | EM TESTE | Megaplants |
| D04.08 | Materiais PBR de folhas (Two Sided Foliage, subsurface, variação de verde, sem plástico) | NÃO INICIADA | — |
| D04.09 | Variação natural (altura, largura, inclinação, copa, tonalidade) sem duplicar modelos | EM IMPLEMENTAÇÃO | escala/rotação/variantes A–G no espalhador |
| D04.10 | Vento natural, não sincronizado, por tamanho, rajadas, tempestade | EM IMPLEMENTAÇÃO | Megaplants com Dynamic Wind e rajadas; falta grama/arbustos seguirem o vento do jogo |
| D04.11 | Distribuição por bioma/relevo/água/estradas/construções; nada flutuando ou atravessando | EM TESTE | inclinação ≤ 32°, fora da água, folga de caminhos e estruturas |
| D04.12 | Qualidade por distância (perto, média, longe, HLOD, sem sumir) | NÃO INICIADA | — |
| D04.13 | Iluminação: Lumen, VSM, dia/amanhecer/noite | NÃO INICIADA | — |
| D04.14 | Clima: chuva (úmido), tempestade, neve nas copas | NÃO INICIADA | materiais da vegetação ainda não leem a MPC_Weather |
| D04.15 | Estações (primavera, verão, outono, inverno) preparadas nos materiais | NÃO INICIADA | — |
| D04.16 | Níveis Baixo/Médio/Alto/Ultra que controlam recursos de verdade | NÃO INICIADA | T-060 |
| D04.17 | Câmera 3ª pessoa e isométrica; transparência perto da câmera | NÃO INICIADA | — |
| D04.18 | Área de demonstração: carvalho gigante, floresta densa, pinheiro, mágica, cyberpunk (dia e noite) | NÃO INICIADA | — |
| D04.19 | Os 20 testes do prompt (copas, troncos, relevo, sombras, LOD, culling, colisão, desempenho…) | NÃO INICIADA | — |
| D04.20 | `DOC_SISTEMA_DE_ARVORES.md`, `INVENTARIO_ARVORES.md`, `RELATORIO_TESTES_VEGETACAO.md`, `DOCUMENTACAO_VEGETACAO_NANITE.md` | NÃO INICIADA | — |

## 5. Clima dinâmico — P-23 (T-070)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D05.01 | Auditoria: mapas, sol/lua, Sky Atmosphere, Sky Light, nuvens, neblina, dia/noite, Niagara, áudio | **CONCLUÍDA E VALIDADA** | feita antes do código: relógio do mundo, sol, Sky Light, nuvem volumétrica, neblina; não havia clima |
| D05.02 | WeatherManager (consultar, definir, alternar, duração, transição, regiões, persistência) | EM IMPLEMENTAÇÃO | `UEZWeatherSubsystem` (consultar, definir, transição, regiões) testado; falta persistir no save |
| D05.03 | Configuração editável (Data Assets/Tables) por estado | EM IMPLEMENTAÇÃO | presets em C++ ajustáveis por GetPreset/SetPreset; falta Data Asset |
| D05.04 | 14 estados (céu limpo … tempestade de poeira) | **CONCLUÍDA E VALIDADA** | fotos clima2_*/clima3_* em Docs/Evidencias/Clima |
| D05.05 | Céu e nuvens volumétricas que mudam de verdade, sem salto | **CONCLUÍDA E VALIDADA** | MID nas nuvens + neblina acinzentando; clima2_Clear/Cloudy/Overcast |
| D05.06 | Chuva Niagara em 3 intensidades, seguindo o jogador, inclinada pelo vento, respingos, poças | EM TESTE | Cascade P_RainStorm (Soul: City), 1–4 emissores, vento, respingos, poças no terreno; não é Niagara |
| D05.07 | Tempestade e relâmpagos (intervalo aleatório, clarão, trovão com atraso) | EM IMPLEMENTAÇÃO | clarão e intervalo aleatório testados (2 relâmpagos em 20 s); falta som do trovão (T-090) |
| D05.08 | Neve e nevasca com acúmulo gradual | **CONCLUÍDA E VALIDADA** | neve_chao 0→1 em ~90 s; terreno_neve.png, clima3_LightSnow.png |
| D05.09 | Controlador de vento (árvores, grama, arbustos, partículas) | EM IMPLEMENTAÇÃO | árvores Megaplants sim; grama e arbustos com material próprio, sem ligação |
| D05.10 | Neblina: amanhecer, floresta, vales, lagos, volumétrica, Local Fog Volumes | EM IMPLEMENTAÇÃO | neblina global por estado (leve/densa/volumétrica); faltam variações locais |
| D05.11 | `MPC_Weather` e materiais molhados/poças/neve com transição suave | EM IMPLEMENTAÇÃO | terreno M_Terreno_8k: molhado, poças e neve (fotos); falta vegetação e construções |
| D05.12 | Áudio de clima (vento, chuva, telhado, trovões, nevasca) | AGUARDANDO DEPENDÊNCIA | T-090 |
| D05.13 | Perfis por região/bioma (climas permitidos, probabilidades, durações) | EM TESTE | 12 AEZWeatherRegion (7 perfis) + clima típico ao entrar; sem pesos de probabilidade |
| D05.14 | Transições naturais por interpolação | **CONCLUÍDA E VALIDADA** | smoothstep 25–45 s; grafo de transições naturais |
| D05.15 | Integração com o dia/noite existente (sem segundo ciclo) | **CONCLUÍDA E VALIDADA** | só multiplica a luz; o sol segue o UEZWorldClockSubsystem |
| D05.16 | Interiores sem chuva/neve (volumes de abrigo, exposição parcial) | EM TESTE | AEZAmbientZone abriga (Metrópole); sem exposição parcial |
| D05.17 | Comandos de teste `weather.*` só em desenvolvimento | **CONCLUÍDA E VALIDADA** | weather.<estado>, set, auto, quality; fora do Shipping |
| D05.18 | Desempenho e níveis Baixo/Médio/Alto/Ultra | EM IMPLEMENTAÇÃO | níveis 0–3 testados (1 vs 4 emissores, volumétrica só ≥ Alto); falta benchmark fora do editor |
| D05.19 | Transição entre regiões (World Partition) | **CONCLUÍDA E VALIDADA** | Asterion → neve; Seraph: Overcast → Clear em 40 s (log) |
| D05.20 | As 13 validações do prompt | EM IMPLEMENTAÇÃO | ver DOC_CLIMA_DINAMICO.md §4 |
| D05.21 | `DOC_CLIMA_DINAMICO.md` e relatório final | EM TESTE | Docs/sistemas/DOC_CLIMA_DINAMICO.md |

## 6. Áudio completo — P-22 (T-090)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D06.01 | Auditoria do áudio do web (assets/music, sfx, gerados, dublagem, audio.js, voz.js, gerar_sfx.py) | NÃO INICIADA | — |
| D06.02 | `INVENTARIO_AUDIO_JOGO_WEB.md` (nome, caminho, formato, duração, taxa, canais, uso, estado) | NÃO INICIADA | — |
| D06.03 | Migrar originais para `Content/Audio/Legacy_Web` (sem duplicar, originais preservados) | NÃO INICIADA | — |
| D06.04 | Recriar efeitos sintetizados do audio.js com MetaSounds | NÃO INICIADA | — |
| D06.05 | Fab: só pacotes grátis, licença conferida, `INVENTARIO_FAB_AUDIO_GRATUITO.md` | NÃO INICIADA | — |
| D06.06 | ElevenLabs: `.env.example`, `.gitignore`, chave só no ambiente, sem gastar créditos | NÃO INICIADA | — |
| D06.07 | Fila de geração com cache e `REGISTRO_GERACAO_ELEVENLABS.md` | NÃO INICIADA | — |
| D06.08 | `EclipseZeroAudioManager`, pastas, Sound Classes e Submixes | NÃO INICIADA | — |
| D06.09 | Passos por superfície (Physical Materials), corpo, armaduras leve/média/pesada | NÃO INICIADA | — |
| D06.10 | Armas com identidade (espada, adagas, machado, martelo, arco, armas de fogo) | NÃO INICIADA | — |
| D06.11 | Poderes por classe (preparação → dissipação) | NÃO INICIADA | — |
| D06.12 | Combate e impactos (leve ≠ pesado, variações) | NÃO INICIADA | — |
| D06.13 | Vozes e dublagem preservadas; perfil de voz por NPC (`NPC_AudioProfile`) | NÃO INICIADA | — |
| D06.14 | Criaturas e chefes | NÃO INICIADA | — |
| D06.15 | Ambientes medievais (floresta, vila, castelo, taverna, bardo) | NÃO INICIADA | — |
| D06.16 | Ambientes cyberpunk e pub com DJ | AGUARDANDO DEPENDÊNCIA | T-055 |
| D06.17 | Clima, água, fogo, interações | NÃO INICIADA | — |
| D06.18 | Interface, menu e música adaptativa | NÃO INICIADA | — |
| D06.19 | Áudio espacial, oclusão, reverb, Audio Volumes | NÃO INICIADA | — |
| D06.20 | Variações e sincronia por Anim Notify | NÃO INICIADA | T-044 |
| D06.21 | Volumes no menu (por categoria, salvar, restaurar) | NÃO INICIADA | — |
| D06.22 | Concorrência, culling, compressão, níveis de qualidade | NÃO INICIADA | — |
| D06.23 | Os 24 testes do prompt | NÃO INICIADA | — |
| D06.24 | Documentos: inventários, relatório de migração, `DOC_SISTEMA_DE_AUDIO.md` | NÃO INICIADA | — |

## 7. Auditoria do elenco e das classes — P-30, P-31 (T-030)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D07.01 | Analisar o web (código, GLB, armas, armaduras, habilidades, seleção, atributos) | NÃO INICIADA | — |
| D07.02 | Listar todos os personagens (funcional × protótipo × só citado) | NÃO INICIADA | — |
| D07.03 | Listar todas as classes e comparar com as 5 planejadas | NÃO INICIADA | — |
| D07.04 | Tabela Web × Unreal (personagens, classes, modelos, armas, armaduras, animações, habilidades, combate) | NÃO INICIADA | — |
| D07.05 | Resolver conflitos: Drako × Drakos; Guardião Arcano; martelo+machado × dois martelos | NÃO INICIADA | registrados em `PROMPTS_SESSAO.md` |
| D07.06 | Relatório com caminhos reais antes de implementar | NÃO INICIADA | — |
| D07.07 | `DOCUMENTACAO_ELENCO_E_CLASSES.md` | NÃO INICIADA | — |

## 8. Elenco jogável com MetaHuman (Drako, Lyra, Orion, Sera) — P-31, P-37, P-38 (T-031, T-038)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D08.01 | Referência visual dos quatro recebida e descrita | **CONCLUÍDA E VALIDADA** | `Docs/sistemas/REFERENCIA_VISUAL_ELENCO.md` |
| D08.02 | Kael preservado como padrão de qualidade | **CONCLUÍDA E VALIDADA** | T-001 |
| D08.03 | Drako: MetaHuman próprio, armadura pesada, armas, impactos no solo | AGUARDANDO DEPENDÊNCIA | T-030 |
| D08.04 | Lyra: MetaHuman própria, arco, mira, flechas roxas, armadura leve | AGUARDANDO DEPENDÊNCIA | T-030 |
| D08.05 | Orion: MetaHuman próprio, adagas duplas, capuz, púrpura, teleporte | AGUARDANDO DEPENDÊNCIA | T-030 |
| D08.06 | Sera: cabelo branco, olhos azuis, headset, armadura branca/prata/azul, cajado, cura/escudo | AGUARDANDO DEPENDÊNCIA | T-030 |
| D08.07 | Outros jogáveis encontrados na auditoria | AGUARDANDO DEPENDÊNCIA | T-030 |
| D08.08 | Armaduras em partes compatíveis com o corpo MetaHuman (sem atravessar/flutuar) | NÃO INICIADA | — |
| D08.09 | Armas com sockets, sacar/guardar, trocar | NÃO INICIADA | — |
| D08.10 | Animações e combate próprios por classe | NÃO INICIADA | — |
| D08.11 | Habilidades e VFX com as cores das classes | NÃO INICIADA | — |
| D08.12 | Seleção de personagem, troca sem misturar recursos, save | NÃO INICIADA | — |
| D08.13 | Character Creator (depois do elenco) | AGUARDANDO DEPENDÊNCIA | P-31 pede para não começar ainda |
| D08.14 | LODs e custo de Groom | NÃO INICIADA | — |
| D08.15 | Os 14 testes por personagem | NÃO INICIADA | — |
| D08.16 | `DOCUMENTACAO_PERSONAGENS_JOGAVEIS_METAHUMAN.md` | NÃO INICIADA | — |

## 9. Espada do Kael: Azure Nightblade + partículas azuis — P-33 (T-023, T-024)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D09.01 | Importar o GLB do Meshy sem tocar no original (cópia em `Data/Kael/Espada/`) | **CONCLUÍDA E VALIDADA** | `/Game/EclipseZero/Weapons/Kael/azure_nightblade` (3.284 triângulos); espada antiga preservada |
| D09.02 | Trocar no Kael (`DA_Hero_Kael_MH`) com backup | **CONCLUÍDA E VALIDADA** | backup `Saved/Backups_DA/DA_Hero_Kael_MH.uasset.bak_antes_nightblade`; `Tools/Import/ligar_azure_nightblade.py [voltar]` |
| D09.03 | Encaixe na mão e nas costas (guarda alinhada à da espada antiga: giro 180° + 19,4 cm) | **CONCLUÍDA E VALIDADA** | `Docs/Evidencias/Espada/nightblade_mao_golpe.png`, `nightblade_costas.png`, `nightblade_golpe_pesado.png` |
| D09.04 | Base da lâmina do acerto pela empunhadura real (cabo longo de 70 cm) | **CONCLUÍDA E VALIDADA** | `AEZHeroCharacter::AttachWeapon` |
| D09.05 | Janela do corte remedida (ponta em +Z) e gravada | **CONCLUÍDA E VALIDADA** | 12 golpes; uppercut 0,171–0,309, spin 0,373–0,509; `Tools/Animacao/janela_corte.py` |
| D09.06 | Bateria de acerto pela lâmina (frente, costas, lado, longe, fora, spin, uppercut) | **CONCLUÍDA E VALIDADA** | acerta frente/lado/2,6 m; erra costas e 4 m (`L_Eclipse_Mundo`, Lobo Raiz) |
| D09.07 | Partículas azuis em volta da espada, parada (costas) e em movimento (golpes) | **CONCLUÍDA E VALIDADA** | Spline VFX Magic ao longo da lâmina, `_ColorHue=0.42`; `aura_azul_costas_parado.png`, `aura_azul_golpe.png` |
| D09.08 | Aura mais forte com a arma na mão (combate) | **CONCLUÍDA E VALIDADA** | `WeaponAuraCombatBoost` 1,8 × `_Brightness` |
| D09.09 | Ajuste fino da luz da aura (tinge um pouco o rosto/pescoço) e esfera de partículas como na imagem de referência | EM TESTE | hoje: brilho na lâmina + faíscas; a esfera densa pede um Niagara próprio (editar Niagara não é possível pelo Python) |

## 10. Não cair do mapa — P-40 (T-062)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D10.01 | Diagnóstico: herói nasce/teleporta antes da célula do chão carregar; Kill Z −10 km (cai para sempre) | **CONCLUÍDA E VALIDADA** | testes no PIE (herói no oceano a −29 m e a −464 m) |
| D10.02 | Segurar ao nascer até o chão carregar e pousar no piso | **CONCLUÍDA E VALIDADA** | PIE: "pousou no chão (27080, -46920, 6174)" |
| D10.03 | Segurar depois de teleporte (save, porta, renascer: salto > 20 m num quadro) | **CONCLUÍDA E VALIDADA** | PIE: teleporte para a floresta a z=0 → pousou a 87,9 m (antes caía no oceano) |
| D10.04 | Caindo sem chão porque a área não carregou: esperar no ar | EM TESTE | mesma rotina do teleporte (validada nos 6 biomas); caso de queda livre ainda sem teste isolado |
| D10.05 | Resgate ao atravessar o chão / nada embaixo / queda > 8 s / afundar > 25 m na água | EM TESTE | PIE: "atravessou o chão" e "sem chão depois de carregar" (oceano) validados; queda longa e afundar ainda sem teste |
| D10.06 | Último ponto seguro gravado andando no chão (a cada 0,5 s) | **CONCLUÍDA E VALIDADA** | resgates voltaram ao último ponto seguro |
| D10.07 | Teste no PIE: nascer, teleporte longe, sob o chão, oceano | **CONCLUÍDA E VALIDADA** | `Tools/Testes/teste_queda.py`; log `Proteção de queda` |
| D10.08 | Proteção também para NPCs/fauna, se precisarem | NÃO INICIADA | — |

## 11. Idles e guardar a arma (todos os jogáveis) — P-29, P-39 (T-040, T-041)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D11.01 | Auditoria: malhas, idles existentes, ABP/state machines, aditivas, rosto, sockets, transições | NÃO INICIADA | — |
| D11.02 | Idle de exploração natural (respiração, cabeça, olhos, piscar, peso, mãos, cabelo/roupa) | NÃO INICIADA | — |
| D11.03 | Variações de idle por temporizador (sem lógica aleatória a cada quadro), transições suaves | EM TESTE | Looter/Guard alternando sem repetir no PIE; transição sem crossfade (modo Single Node) |
| D11.04 | Idle com personalidade: Kael, Drako, Lyra, Orion, Sera | NÃO INICIADA | Drako/Lyra/Orion/Sera dependem de T-038 |
| D11.05 | Idle de combate por classe/arma, transição suave exploração ↔ combate | EM TESTE | Kael: Idle_Kael + Sword/Combat idle |
| D11.06 | Sacar ao atacar; guardar depois da inatividade; não guardar no meio de combo/esquiva/habilidade | EM TESTE | combo de 3 → combate → guardou aos 6 s (PIE) |
| D11.07 | Cancelar o guardar se atacar de novo; sem arma duplicada/sumida; sockets reais | NÃO INICIADA | — |
| D11.08 | Saque/guarda por arma (espada nas costas, martelo/machado, arco+aljava, adagas, cajado) | NÃO INICIADA | — |
| D11.09 | Rosto MetaHuman: piscar, olhar, expressão relaxada × concentrada | NÃO INICIADA | — |
| D11.10 | Cabelo, capas, tecidos, armaduras sem atravessar | NÃO INICIADA | — |
| D11.11 | Estados: Idle_Exploration, Idle_Combat, Idle_Variation, Weapon_Draw/Sheathe, Return_To_Exploration | NÃO INICIADA | — |
| D11.12 | Transições sem pé deslizando, sem congelar depois do ataque, sem combo interrompido | NÃO INICIADA | — |
| D11.13 | Os 14 testes por personagem | NÃO INICIADA | — |
| D11.14 | `DOCUMENTACAO_IDLE_E_ANIMACOES_PERSONAGENS.md` | NÃO INICIADA | — |

## 12. NPCs com MetaHuman — P-36 (T-037, T-033)

| ID | Detalhe | Estado | Evidência |
|---|---|---|---|
| D12.01 | Auditoria dos NPCs na Unreal (mapas, corpos, duplicados) | EM ANÁLISE | `Data/Mundo/auditoria_npcs.json`, `Docs/sistemas/NPCS_FEMININOS.md` |
| D12.02 | Auditoria dos NPCs do jogo web | NÃO INICIADA | — |
| D12.03 | Separar NPCs existentes × novos | NÃO INICIADA | — |
| D12.04 | Quais já usam MetaHuman (hoje só o Kael) | EM ANÁLISE | — |
| D12.05 | Inventário de malhas, roupas, cabelos e animações reaproveitáveis | NÃO INICIADA | — |
| D12.06 | Inventário de diálogo, IA e interação existentes | NÃO INICIADA | — |
| D12.07 | Relatório de diagnóstico e plano antes de mudar a estrutura | NÃO INICIADA | — |
| D12.08 | Padrão MetaHuman (rosto, olhos, cabelo, pele, expressões, rigs, lip sync) | NÃO INICIADA | — |
| D12.09 | Criaturas e animais continuam fora do MetaHuman | **CONCLUÍDA E VALIDADA** | regra registrada |
| D12.10 | Variações físicas e de roupa controladas; identidade por região | NÃO INICIADA | — |
| D12.11 | Medievais (16 papéis), cyberpunk (12), hostis (8) | NÃO INICIADA | — |
| D12.12 | Animações: idles, respiração, piscar, olhar, andar/correr, gestos, emoções | EM ANÁLISE | moradores andam/correm com as pernas (corrigido antes) |
| D12.13 | Sentar/levantar, bancadas, vender, ferramentas | EM ANÁLISE | há NPCs sentados (`Saved/sentados.py`) |
| D12.14 | ABP e state machines reutilizáveis | NÃO INICIADA | — |
| D12.15 | Rosto em diálogo e lip sync (verificar o que a 5.8.4 oferece) | NÃO INICIADA | — |
| D12.16 | IA: moradores, comerciantes, guardas, NPCs de missão (AIController, BT, Nav, EQS) | NÃO INICIADA | — |
| D12.17 | LOD alto/médio/baixo/fora de interesse; Groom LOD; Animation Budget; Significance; Mass só se preciso | NÃO INICIADA | — |
| D12.18 | Arquitetura `Characters/NPCs/*`, BP base, DT de perfis, DA de aparência, diálogo | NÃO INICIADA | — |
| D12.19 | Dados por NPC (id, nome, região, facção, profissão, voz, rotina…) | NÃO INICIADA | — |
| D12.20 | Integração ao mundo (posição, navegação, colisão, portas, horário, persistência) | NÃO INICIADA | — |
| D12.21 | Área de testes (8 casos) e testes (aparência, LOD, memória, FPS, grupo) | NÃO INICIADA | — |
| D12.22 | `DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md` | NÃO INICIADA | — |
