"""Gera Docs/Tarefas/CHECKLIST_DETALHADO.md: cada detalhe de cada prompt com estado e evidência.
    python -I Tools/Tarefas/gerar_checklist.py
Para atualizar um item, mude o estado/evidência aqui e rode de novo (o resumo é recalculado).
"""
import io
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NI = 'NÃO INICIADA'
EA = 'EM ANÁLISE'
EI = 'EM IMPLEMENTAÇÃO'
ET = 'EM TESTE'
OK = 'CONCLUÍDA E VALIDADA'
AD = 'AGUARDANDO DEPENDÊNCIA'
PR = 'PENDENTE DE RECURSO'

S = [
    ('Central de tarefas e organização', 'P-32', 'T-010', [
        ('Levantar todos os pedidos da conversa e registrar em `PROMPTS_SESSAO.md`', OK, 'P-01…P-38 registrados'),
        ('Ler integralmente os PDFs (Doc 01 e Doc 02) e ligar requisitos às tarefas', OK, '`Docs/sistemas/COMPARACAO_DOCUMENTACAO_PC.md`'),
        ('Criar TAREFAS_MESTRE, BACKLOG_COMPLETO, MAPA_DE_DEPENDENCIAS, REGISTRO_DE_IMPLEMENTACAO, RELATORIO_DE_TESTES', OK, '`Docs/Tarefas/`'),
        ('Matriz de rastreabilidade requisito → tarefa', OK, '`BACKLOG_COMPLETO.md` + este checklist'),
        ('Registrar conflitos entre instruções', OK, '`PROMPTS_SESSAO.md` § Conflitos'),
        ('Backup antes das mudanças', OK, '`Backups/2026-11-23_baseline_8k`, `Saved/*.bak_*`'),
        ('Pacote 03: 18 materiais PBR, mapas separados, PDF com fichas, ZIP', PR, 'pacote/documento não encontrado no projeto nem na área de trabalho'),
        ('Armadura de referência (só a armadura) para o Meshy', PR, 'falta a imagem/vídeo da armadura de referência'),
        ('Executar as tarefas uma por vez, com teste e registro', EI, 'em curso: T-051/T-058'),
        ('Documentar ao fim de cada sessão (GUIA, ESTADO, BUGS, tarefas)', EI, 'feito a cada etapa; revisão final ao encerrar'),
    ]),
    ('Árvores realistas (trocar as de polígono)', 'P-24, P-25, P-26', 'T-051', [
        ('Auditar árvores existentes (kit low-poly do web e pacotes do Fab)', OK, 'kit em `/Game/EclipseZero/Environments/Nature`; caminhos dos pacotes levantados'),
        ('Espalhador aceitar malhas com esqueleto (`SkinnedMeshes`, `UInstancedSkinnedMeshComponent`)', OK, 'compilado; 48.653 instâncias geradas'),
        ('Receitas por bioma com espécies realistas (Megaplants, Mobile44, carvalho, arbustos GV, rochas Quarry)', OK, '`Tools/Mundo/povoar_flora8k.py`'),
        ('Tirar as árvores de polígono do mundo de 8 km (arquivos preservados)', OK, 'fotos dos 6 biomas sem nenhuma árvore low-poly: `Docs/Evidencias/Mundo8k/bioma_*.png`'),
        ('Colocar as árvores realistas na floresta', OK, '`Docs/Evidencias/Mundo8k/floresta_realista_3_pie_folhas.png` (PIE)'),
        ('Folhas das Megaplants aparecendo', OK, 'antes/depois `megaplant_sem_nanite_foliage.png` → `megaplant_com_nanite_foliage.png`; no jogo: `floresta_realista_3_pie_folhas.png`'),
        ('Vento nas Megaplants (Dynamic Wind)', OK, 'calmaria 12 % × brisa 41 % de pixels mudando nas copas; `vento_forte_quadro_a/b.png`'),
        ('Desempenho medido na floresta (FPS, GPU, memória)', OK, '1440p fora do editor: floresta GPU 9,87 ms, 60 fps estáveis, 6,2 GB (`Profile(20261127_175122).csv`)'),
        ('Fotos por bioma (floresta, campo, neve, sombrio, areia, rocha)', OK, '`Docs/Evidencias/Mundo8k/bioma_*.png` (neve refeita: `bioma_neve_2.png`)'),
    ]),
    ('Nanite Foliage + Dynamic Wind', 'P-35', 'T-058', [
        ('Auditar na 5.8.4: Nanite Assemblies/Foliage/Skinning, PVE, Dynamic Wind, Instanced Skinned Mesh, PCG, WPO, SimpleGrassWind', OK, 'código da engine e do plugin conferidos; `DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md` §1'),
        ('Separar disponível × experimental × de outra versão', OK, 'tabela em `Docs/sistemas/DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md`'),
        ('Ligar Dynamic Wind e Procedural Vegetation Editor', OK, '`.uproject` (backup); editor abre e compila'),
        ('Ligar Nanite Foliage no projeto', OK, '`DefaultEngine.ini` `r.Nanite.Foliage=1` (backup); folhas aparecem: `megaplant_com_nanite_foliage.png`'),
        ('Árvores com troncos, galhos e folhas 3D (sem depender de planos transparentes)', OK, 'Megaplants com Nanite Foliage no jogo: `floresta_realista_3_pie_folhas.png`'),
        ('Priorizar Nanite Assemblies quando suportado', NI, '—'),
        ('Configurar Dynamic Wind: esqueletos, grupos de ossos, influência', OK, 'grupos das Megaplants + `DA_VentoDinamico` (UDynamicWindData) como provedor das instâncias'),
        ('Movimento diferente para folhas, galhos finos e grossos', ET, 'feito pelos grupos de simulação do Dynamic Wind; falta avaliação visual de perto por espécie'),
        ('Instanciamento de malhas com esqueleto', OK, '2.824 componentes, 48.637 instâncias, vento ativo em todos'),
        ('Teste de desempenho na GPU (RTX 5070)', OK, '1440p: campo 7,25 ms, floresta 9,87 ms de GPU, 60 fps'),
        ('Alternativa WPO/SimpleGrassWind se o Dynamic Wind falhar (documentar diferença)', AD, 'depende do teste do Dynamic Wind'),
        ('Vento ligado ao clima: direção, velocidade, intensidade, rajadas, tempestade, calmaria', OK, 'SetWeather chama SetBaseWind/SetGusts (calmaria 0,2 na neblina … 3,5 na nevasca)'),
        ('Desempenho: HLOD, World Partition, Animation Min Screen Size, sem excesso de WPO/sombras', NI, '—'),
        ('Protótipo: carvalho, pinheiro, folha larga, árvore mágica', NI, '—'),
        ('Testes: perto, média, longe; vento fraco, forte, tempestade', NI, '—'),
        ('Critérios: folhas sem sumir, volume à distância, PCG/WP compatíveis, desempenho medido', NI, '—'),
        ('`DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md`', OK, '`Docs/sistemas/DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md`'),
    ]),
    ('Sistema avançado de árvores / árvores com Nanite', 'P-26 (dois prompts)', 'T-053, T-060', [
        ('Auditoria: malhas, materiais, Foliage Types, ISM/HISM, PCG, vento, LOD/HLOD, Nanite, colisões, WP', EA, 'parcial: espalhador HISM próprio, sem Foliage Types/PCG'),
        ('Biblioteca de espécies: folhas largas, coníferas, monumentais, arbustos', EI, 'Megaplants + Mobile44 + carvalho + GV'),
        ('Medievais: carvalho gigante/antigo, pinheiro, abeto, bétula, salgueiro, copa larga, seca, musgo, milenar', NI, 'faltam várias espécies'),
        ('Fantasia: monumentais, raízes expostas, cristais, mágicas, folhas azuladas, flores, troncos ocos', NI, '—'),
        ('Regiões frias: pinheiros nevados, abetos, congeladas, sem folhas', EA, 'cipreste e amieiro nu na neve'),
        ('Cyberpunk: urbanas, cultivadas, iluminadas, jardins suspensos, bioluminescentes', AD, 'T-055'),
        ('Troncos, raízes e galhos detalhados; raízes no chão', ET, 'Megaplants'),
        ('Materiais PBR de folhas (Two Sided Foliage, subsurface, variação de verde, sem plástico)', NI, '—'),
        ('Variação natural (altura, largura, inclinação, copa, tonalidade) sem duplicar modelos', EI, 'escala/rotação/variantes A–G no espalhador'),
        ('Vento natural, não sincronizado, por tamanho, rajadas, tempestade', EI, 'Megaplants com Dynamic Wind e rajadas; falta grama/arbustos seguirem o vento do jogo'),
        ('Distribuição por bioma/relevo/água/estradas/construções; nada flutuando ou atravessando', ET, 'inclinação ≤ 32°, fora da água, folga de caminhos e estruturas'),
        ('Qualidade por distância (perto, média, longe, HLOD, sem sumir)', NI, '—'),
        ('Iluminação: Lumen, VSM, dia/amanhecer/noite', NI, '—'),
        ('Clima: chuva (úmido), tempestade, neve nas copas', NI, 'materiais da vegetação ainda não leem a MPC_Weather'),
        ('Estações (primavera, verão, outono, inverno) preparadas nos materiais', NI, '—'),
        ('Níveis Baixo/Médio/Alto/Ultra que controlam recursos de verdade', NI, 'T-060'),
        ('Câmera 3ª pessoa e isométrica; transparência perto da câmera', NI, '—'),
        ('Área de demonstração: carvalho gigante, floresta densa, pinheiro, mágica, cyberpunk (dia e noite)', NI, '—'),
        ('Os 20 testes do prompt (copas, troncos, relevo, sombras, LOD, culling, colisão, desempenho…)', NI, '—'),
        ('`DOC_SISTEMA_DE_ARVORES.md`, `INVENTARIO_ARVORES.md`, `RELATORIO_TESTES_VEGETACAO.md`, `DOCUMENTACAO_VEGETACAO_NANITE.md`', NI, '—'),
    ]),
    ('Clima dinâmico', 'P-23', 'T-070', [
        ('Auditoria: mapas, sol/lua, Sky Atmosphere, Sky Light, nuvens, neblina, dia/noite, Niagara, áudio', OK, 'feita antes do código: relógio do mundo, sol, Sky Light, nuvem volumétrica, neblina; não havia clima'),
        ('WeatherManager (consultar, definir, alternar, duração, transição, regiões, persistência)', EI, '`UEZWeatherSubsystem` (consultar, definir, transição, regiões) testado; falta persistir no save'),
        ('Configuração editável (Data Assets/Tables) por estado', EI, 'presets em C++ ajustáveis por GetPreset/SetPreset; falta Data Asset'),
        ('14 estados (céu limpo … tempestade de poeira)', OK, 'fotos clima2_*/clima3_* em Docs/Evidencias/Clima'),
        ('Céu e nuvens volumétricas que mudam de verdade, sem salto', OK, 'MID nas nuvens + neblina acinzentando; clima2_Clear/Cloudy/Overcast'),
        ('Chuva Niagara em 3 intensidades, seguindo o jogador, inclinada pelo vento, respingos, poças', ET, 'Cascade P_RainStorm (Soul: City), 1–4 emissores, vento, respingos, poças no terreno; não é Niagara'),
        ('Tempestade e relâmpagos (intervalo aleatório, clarão, trovão com atraso)', EI, 'clarão e intervalo aleatório testados (2 relâmpagos em 20 s); falta som do trovão (T-090)'),
        ('Neve e nevasca com acúmulo gradual', OK, 'neve_chao 0→1 em ~90 s; terreno_neve.png, clima3_LightSnow.png'),
        ('Controlador de vento (árvores, grama, arbustos, partículas)', EI, 'árvores Megaplants sim; grama e arbustos com material próprio, sem ligação'),
        ('Neblina: amanhecer, floresta, vales, lagos, volumétrica, Local Fog Volumes', EI, 'neblina global por estado (leve/densa/volumétrica); faltam variações locais'),
        ('`MPC_Weather` e materiais molhados/poças/neve com transição suave', EI, 'terreno M_Terreno_8k: molhado, poças e neve (fotos); falta vegetação e construções'),
        ('Áudio de clima (vento, chuva, telhado, trovões, nevasca)', AD, 'T-090'),
        ('Perfis por região/bioma (climas permitidos, probabilidades, durações)', ET, '12 AEZWeatherRegion (7 perfis) + clima típico ao entrar; sem pesos de probabilidade'),
        ('Transições naturais por interpolação', OK, 'smoothstep 25–45 s; grafo de transições naturais'),
        ('Integração com o dia/noite existente (sem segundo ciclo)', OK, 'só multiplica a luz; o sol segue o UEZWorldClockSubsystem'),
        ('Interiores sem chuva/neve (volumes de abrigo, exposição parcial)', ET, 'AEZAmbientZone abriga (Metrópole); sem exposição parcial'),
        ('Comandos de teste `weather.*` só em desenvolvimento', OK, 'weather.<estado>, set, auto, quality; fora do Shipping'),
        ('Desempenho e níveis Baixo/Médio/Alto/Ultra', EI, 'níveis 0–3 testados (1 vs 4 emissores, volumétrica só ≥ Alto); falta benchmark fora do editor'),
        ('Transição entre regiões (World Partition)', OK, 'Asterion → neve; Seraph: Overcast → Clear em 40 s (log)'),
        ('As 13 validações do prompt', EI, 'ver DOC_CLIMA_DINAMICO.md §4'),
        ('`DOC_CLIMA_DINAMICO.md` e relatório final', ET, 'Docs/sistemas/DOC_CLIMA_DINAMICO.md'),
    ]),
    ('Áudio completo', 'P-22', 'T-090', [
        ('Auditoria do áudio do web (assets/music, sfx, gerados, dublagem, audio.js, voz.js, gerar_sfx.py)', NI, '—'),
        ('`INVENTARIO_AUDIO_JOGO_WEB.md` (nome, caminho, formato, duração, taxa, canais, uso, estado)', NI, '—'),
        ('Migrar originais para `Content/Audio/Legacy_Web` (sem duplicar, originais preservados)', NI, '—'),
        ('Recriar efeitos sintetizados do audio.js com MetaSounds', NI, '—'),
        ('Fab: só pacotes grátis, licença conferida, `INVENTARIO_FAB_AUDIO_GRATUITO.md`', NI, '—'),
        ('ElevenLabs: `.env.example`, `.gitignore`, chave só no ambiente, sem gastar créditos', NI, '—'),
        ('Fila de geração com cache e `REGISTRO_GERACAO_ELEVENLABS.md`', NI, '—'),
        ('`EclipseZeroAudioManager`, pastas, Sound Classes e Submixes', NI, '—'),
        ('Passos por superfície (Physical Materials), corpo, armaduras leve/média/pesada', NI, '—'),
        ('Armas com identidade (espada, adagas, machado, martelo, arco, armas de fogo)', NI, '—'),
        ('Poderes por classe (preparação → dissipação)', NI, '—'),
        ('Combate e impactos (leve ≠ pesado, variações)', NI, '—'),
        ('Vozes e dublagem preservadas; perfil de voz por NPC (`NPC_AudioProfile`)', NI, '—'),
        ('Criaturas e chefes', NI, '—'),
        ('Ambientes medievais (floresta, vila, castelo, taverna, bardo)', NI, '—'),
        ('Ambientes cyberpunk e pub com DJ', AD, 'T-055'),
        ('Clima, água, fogo, interações', NI, '—'),
        ('Interface, menu e música adaptativa', NI, '—'),
        ('Áudio espacial, oclusão, reverb, Audio Volumes', NI, '—'),
        ('Variações e sincronia por Anim Notify', NI, 'T-044'),
        ('Volumes no menu (por categoria, salvar, restaurar)', NI, '—'),
        ('Concorrência, culling, compressão, níveis de qualidade', NI, '—'),
        ('Os 24 testes do prompt', NI, '—'),
        ('Documentos: inventários, relatório de migração, `DOC_SISTEMA_DE_AUDIO.md`', NI, '—'),
    ]),
    ('Auditoria do elenco e das classes', 'P-30, P-31', 'T-030', [
        ('Analisar o web (código, GLB, armas, armaduras, habilidades, seleção, atributos)', NI, '—'),
        ('Listar todos os personagens (funcional × protótipo × só citado)', NI, '—'),
        ('Listar todas as classes e comparar com as 5 planejadas', NI, '—'),
        ('Tabela Web × Unreal (personagens, classes, modelos, armas, armaduras, animações, habilidades, combate)', NI, '—'),
        ('Resolver conflitos: Drako × Drakos; Guardião Arcano; martelo+machado × dois martelos', NI, 'registrados em `PROMPTS_SESSAO.md`'),
        ('Relatório com caminhos reais antes de implementar', NI, '—'),
        ('`DOCUMENTACAO_ELENCO_E_CLASSES.md`', NI, '—'),
    ]),
    ('Elenco jogável com MetaHuman (Drako, Lyra, Orion, Sera)', 'P-31, P-37, P-38', 'T-031, T-038', [
        ('Referência visual dos quatro recebida e descrita', OK, '`Docs/sistemas/REFERENCIA_VISUAL_ELENCO.md`'),
        ('Kael preservado como padrão de qualidade', OK, 'T-001'),
        ('Drako: MetaHuman próprio, armadura pesada, armas, impactos no solo', AD, 'T-030'),
        ('Lyra: MetaHuman própria, arco, mira, flechas roxas, armadura leve', AD, 'T-030'),
        ('Orion: MetaHuman próprio, adagas duplas, capuz, púrpura, teleporte', AD, 'T-030'),
        ('Sera: cabelo branco, olhos azuis, headset, armadura branca/prata/azul, cajado, cura/escudo', AD, 'T-030'),
        ('Outros jogáveis encontrados na auditoria', AD, 'T-030'),
        ('Armaduras em partes compatíveis com o corpo MetaHuman (sem atravessar/flutuar)', NI, '—'),
        ('Armas com sockets, sacar/guardar, trocar', NI, '—'),
        ('Animações e combate próprios por classe', NI, '—'),
        ('Habilidades e VFX com as cores das classes', NI, '—'),
        ('Seleção de personagem, troca sem misturar recursos, save', NI, '—'),
        ('Character Creator (depois do elenco)', AD, 'P-31 pede para não começar ainda'),
        ('LODs e custo de Groom', NI, '—'),
        ('Os 14 testes por personagem', NI, '—'),
        ('`DOCUMENTACAO_PERSONAGENS_JOGAVEIS_METAHUMAN.md`', NI, '—'),
    ]),
    ('Espada do Kael: Azure Nightblade + partículas azuis', 'P-33', 'T-023, T-024', [
        ('Importar o GLB do Meshy sem tocar no original (cópia em `Data/Kael/Espada/`)', OK, '`/Game/EclipseZero/Weapons/Kael/azure_nightblade` (3.284 triângulos); espada antiga preservada'),
        ('Trocar no Kael (`DA_Hero_Kael_MH`) com backup', OK, 'backup `Saved/Backups_DA/DA_Hero_Kael_MH.uasset.bak_antes_nightblade`; `Tools/Import/ligar_azure_nightblade.py [voltar]`'),
        ('Encaixe na mão e nas costas (guarda alinhada à da espada antiga: giro 180° + 19,4 cm)', OK, '`Docs/Evidencias/Espada/nightblade_mao_golpe.png`, `nightblade_costas.png`, `nightblade_golpe_pesado.png`'),
        ('Base da lâmina do acerto pela empunhadura real (cabo longo de 70 cm)', OK, '`AEZHeroCharacter::AttachWeapon`'),
        ('Janela do corte remedida (ponta em +Z) e gravada', OK, '12 golpes; uppercut 0,171–0,309, spin 0,373–0,509; `Tools/Animacao/janela_corte.py`'),
        ('Bateria de acerto pela lâmina (frente, costas, lado, longe, fora, spin, uppercut)', OK, 'acerta frente/lado/2,6 m; erra costas e 4 m (`L_Eclipse_Mundo`, Lobo Raiz)'),
        ('Partículas azuis em volta da espada, parada (costas) e em movimento (golpes)', OK, 'Spline VFX Magic ao longo da lâmina, `_ColorHue=0.42`; `aura_azul_costas_parado.png`, `aura_azul_golpe.png`'),
        ('Aura mais forte com a arma na mão (combate)', OK, '`WeaponAuraCombatBoost` 1,8 × `_Brightness`'),
        ('Ajuste fino da luz da aura (tinge um pouco o rosto/pescoço) e esfera de partículas como na imagem de referência', ET, 'hoje: brilho na lâmina + faíscas; a esfera densa pede um Niagara próprio (editar Niagara não é possível pelo Python)'),
    ]),
    ('Não cair do mapa', 'P-40', 'T-062', [
        ('Diagnóstico: herói nasce/teleporta antes da célula do chão carregar; Kill Z −10 km (cai para sempre)', OK, 'testes no PIE (herói no oceano a −29 m e a −464 m)'),
        ('Segurar ao nascer até o chão carregar e pousar no piso', OK, 'PIE: "pousou no chão (27080, -46920, 6174)"'),
        ('Segurar depois de teleporte (save, porta, renascer: salto > 20 m num quadro)', OK, 'PIE: teleporte para a floresta a z=0 → pousou a 87,9 m (antes caía no oceano)'),
        ('Caindo sem chão porque a área não carregou: esperar no ar', ET, 'mesma rotina do teleporte (validada nos 6 biomas); caso de queda livre ainda sem teste isolado'),
        ('Resgate ao atravessar o chão / nada embaixo / queda > 8 s / afundar > 25 m na água', ET, 'PIE: "atravessou o chão" e "sem chão depois de carregar" (oceano) validados; queda longa e afundar ainda sem teste'),
        ('Último ponto seguro gravado andando no chão (a cada 0,5 s)', OK, 'resgates voltaram ao último ponto seguro'),
        ('Teste no PIE: nascer, teleporte longe, sob o chão, oceano', OK, '`Tools/Testes/teste_queda.py`; log `Proteção de queda`'),
        ('Proteção também para NPCs/fauna, se precisarem', NI, '—'),
    ]),
    ('Idles e guardar a arma (todos os jogáveis)', 'P-29, P-39', 'T-040, T-041', [
        ('Auditoria: malhas, idles existentes, ABP/state machines, aditivas, rosto, sockets, transições', NI, '—'),
        ('Idle de exploração natural (respiração, cabeça, olhos, piscar, peso, mãos, cabelo/roupa)', NI, '—'),
        ('Variações de idle por temporizador (sem lógica aleatória a cada quadro), transições suaves', ET, 'Looter/Guard alternando sem repetir no PIE; transição sem crossfade (modo Single Node)'),
        ('Idle com personalidade: Kael, Drako, Lyra, Orion, Sera', NI, 'Drako/Lyra/Orion/Sera dependem de T-038'),
        ('Idle de combate por classe/arma, transição suave exploração ↔ combate', ET, 'Kael: Idle_Kael + Sword/Combat idle'),
        ('Sacar ao atacar; guardar depois da inatividade; não guardar no meio de combo/esquiva/habilidade', ET, 'combo de 3 → combate → guardou aos 6 s (PIE)'),
        ('Cancelar o guardar se atacar de novo; sem arma duplicada/sumida; sockets reais', NI, '—'),
        ('Saque/guarda por arma (espada nas costas, martelo/machado, arco+aljava, adagas, cajado)', NI, '—'),
        ('Rosto MetaHuman: piscar, olhar, expressão relaxada × concentrada', NI, '—'),
        ('Cabelo, capas, tecidos, armaduras sem atravessar', NI, '—'),
        ('Estados: Idle_Exploration, Idle_Combat, Idle_Variation, Weapon_Draw/Sheathe, Return_To_Exploration', NI, '—'),
        ('Transições sem pé deslizando, sem congelar depois do ataque, sem combo interrompido', NI, '—'),
        ('Os 14 testes por personagem', NI, '—'),
        ('`DOCUMENTACAO_IDLE_E_ANIMACOES_PERSONAGENS.md`', NI, '—'),
    ]),
    ('NPCs com MetaHuman', 'P-36', 'T-037, T-033', [
        ('Auditoria dos NPCs na Unreal (mapas, corpos, duplicados)', EA, '`Data/Mundo/auditoria_npcs.json`, `Docs/sistemas/NPCS_FEMININOS.md`'),
        ('Auditoria dos NPCs do jogo web', NI, '—'),
        ('Separar NPCs existentes × novos', NI, '—'),
        ('Quais já usam MetaHuman (hoje só o Kael)', EA, '—'),
        ('Inventário de malhas, roupas, cabelos e animações reaproveitáveis', NI, '—'),
        ('Inventário de diálogo, IA e interação existentes', NI, '—'),
        ('Relatório de diagnóstico e plano antes de mudar a estrutura', NI, '—'),
        ('Padrão MetaHuman (rosto, olhos, cabelo, pele, expressões, rigs, lip sync)', NI, '—'),
        ('Criaturas e animais continuam fora do MetaHuman', OK, 'regra registrada'),
        ('Variações físicas e de roupa controladas; identidade por região', NI, '—'),
        ('Medievais (16 papéis), cyberpunk (12), hostis (8)', NI, '—'),
        ('Animações: idles, respiração, piscar, olhar, andar/correr, gestos, emoções', EA, 'moradores andam/correm com as pernas (corrigido antes)'),
        ('Sentar/levantar, bancadas, vender, ferramentas', EA, 'há NPCs sentados (`Saved/sentados.py`)'),
        ('ABP e state machines reutilizáveis', NI, '—'),
        ('Rosto em diálogo e lip sync (verificar o que a 5.8.4 oferece)', NI, '—'),
        ('IA: moradores, comerciantes, guardas, NPCs de missão (AIController, BT, Nav, EQS)', NI, '—'),
        ('LOD alto/médio/baixo/fora de interesse; Groom LOD; Animation Budget; Significance; Mass só se preciso', NI, '—'),
        ('Arquitetura `Characters/NPCs/*`, BP base, DT de perfis, DA de aparência, diálogo', NI, '—'),
        ('Dados por NPC (id, nome, região, facção, profissão, voz, rotina…)', NI, '—'),
        ('Integração ao mundo (posição, navegação, colisão, portas, horário, persistência)', NI, '—'),
        ('Área de testes (8 casos) e testes (aparência, LOD, memória, FPS, grupo)', NI, '—'),
        ('`DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md`', NI, '—'),
    ]),
]

cont = {k: 0 for k in (OK, ET, EI, EA, AD, PR, NI)}
resumo = ['## Resumo', '',
          '| Bloco | Prompt | Tarefa | Itens | Validados | Em andamento | Aguardando/recurso | Não iniciados |',
          '|---|---|---|---|---|---|---|---|']
corpo = []
for n, (tit, pr, tf, itens) in enumerate(S, 1):
    c = {k: 0 for k in cont}
    corpo += ['## %d. %s — %s (%s)' % (n, tit, pr, tf), '', '| ID | Detalhe | Estado | Evidência |', '|---|---|---|---|']
    for i, (d, e, ev) in enumerate(itens, 1):
        c[e] += 1
        corpo.append('| D%02d.%02d | %s | %s | %s |' % (n, i, d, '**%s**' % e if e == OK else e, ev))
    corpo.append('')
    resumo.append('| %s | %s | %s | %d | %d | %d | %d | %d |' % (
        tit, pr, tf, len(itens), c[OK], c[ET] + c[EI] + c[EA], c[AD] + c[PR], c[NI]))
    for k in c:
        cont[k] += c[k]
resumo.append('| **Total** | | | **%d** | **%d** | **%d** | **%d** | **%d** |' % (
    sum(cont.values()), cont[OK], cont[ET] + cont[EI] + cont[EA], cont[AD] + cont[PR], cont[NI]))
cab = ['# Checklist detalhado — todos os prompts', '',
       'Cada detalhe de cada prompt, com estado real e evidência. Gerado por `Tools/Tarefas/gerar_checklist.py`',
       '(edite lá e rode de novo). Só vira **%s** com teste no editor/jogo e evidência.' % OK,
       'Painel das tarefas: `TAREFAS_MESTRE.md`. Origem dos pedidos: `PROMPTS_SESSAO.md`.', '']
io.open(os.path.join(RAIZ, 'Docs', 'Tarefas', 'CHECKLIST_DETALHADO.md'), 'w', encoding='utf-8').write(
    '\n'.join(cab + resumo + [''] + corpo))
print('\n'.join(resumo))
