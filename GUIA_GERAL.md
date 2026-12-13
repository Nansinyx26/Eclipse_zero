# Eclipse Zero · Guia Geral

RPG de ação dark futurista (ano 2189, a IA NEXUS, o protagonista Kael Veyron) que está sendo migrado de um jogo web
(HTML5/JavaScript/WebGL próprio) para **Unreal Engine 5.8.4**, nativo para **Windows PC** e **Android**.

## Onde está cada coisa
| O quê | Caminho |
|---|---|
| Projeto Unreal | `C:\EclipseZero\EclipseZero_Unreal\EclipseZero\EclipseZero.uproject` |
| Projeto web original (referência, só leitura) | `C:\EclipseZero\EclipseZero_Original\game_ruinas_de_carmesin` · [GitHub](https://github.com/Nansinyx26/game_ruinas_de_carmesin) |
| Conteúdo do jogo | `Content/EclipseZero/` |
| Código C++ | `Source/EclipseZero/` |
| Ferramentas (inventário, importação, execução remota) | `Tools/` |
| Documentos por sistema | `Docs/` e `Docs/sistemas/` |

## Documentos
**Sempre:**
- [CLAUDE.md](CLAUDE.md): as três regras permanentes.
- [ESTADO_ATUAL.md](ESTADO_ATUAL.md): onde paramos e o próximo passo.
- [BUGS_E_SOLUCOES.md](BUGS_E_SOLUCOES.md): problemas encontrados e soluções.
- [BUILD_REPORT.md](BUILD_REPORT.md): compilações e testes.
- [Docs/REGRAS_TECNICAS.md](Docs/REGRAS_TECNICAS.md): ferramentas, comandos, escala, convenções e segurança.

**Pedidos e expansão do mundo (2026-12-11):**
- `pedidos/`: um arquivo por pedido + [pedidos/STATUS.md](pedidos/STATUS.md); regras em [pedidos/REGRAS_PEDIDOS.md](pedidos/REGRAS_PEDIDOS.md).
- **Git (desde 2026-12-12):**
  - repositório local com LFS; remoto `origin` = `github.com/Nansinyx26/Eclipse_zero` (**público**);
  - fica fora (`.gitignore`): `Content/`, o plugin VolumetricSuperStorm, `Data/`, `SourceArt/` e os gerados da Unreal;
  - binários pelo LFS (`.gitattributes`);
  - nada de conteúdo do Fab no repositório público (a licença proíbe redistribuir).
- [Docs/prompts/PROMPT_MESTRE_ECLIPSE_ZERO_v2.5.md](Docs/prompts/PROMPT_MESTRE_ECLIPSE_ZERO_v2.5.md): expansão do mundo (Castelo Real, Ilhas Celestes, 15 cidades), por fases com aprovação.
- [docs/eclipse-zero/FASE_0_RELATORIO.md](docs/eclipse-zero/FASE_0_RELATORIO.md): auditoria da Fase 0 (aguarda `APROVADO: FASE 1`). Referências visuais em `Reference/`.
- [docs/eclipse-zero/FASE_1_RELATORIO.md](docs/eclipse-zero/FASE_1_RELATORIO.md): Fase 1, mundo expandido de 30 km (`L_Eclipse_Mundo_30k`, chave `bEnableWorldExpansion`); roteiro `Tools/Mundo/fase1_mundo.sh`.

**Migração:**
- [Docs/PARIDADE.md](Docs/PARIDADE.md): tabela de paridade (funcionalidade, comportamento original, implementação, recursos, situação, teste) e os 18 testes do adendo.
- [Docs/MIGRACAO_SISTEMAS.md](Docs/MIGRACAO_SISTEMAS.md): cada funcionalidade do original (como funciona, onde, dados, reconstrução, recursos, teste) e a situação.
- [Docs/AUDITORIA_WEB.md](Docs/AUDITORIA_WEB.md): resumo do jogo original (história, heróis, sistemas).
- [ASSET_MANIFEST.csv](ASSET_MANIFEST.csv): os 3.273 recursos com a situação (importado, pendente, problema). Resumo em [Docs/INVENTARIO_ASSETS.md](Docs/INVENTARIO_ASSETS.md).
- [Docs/PLANO_MIGRACAO.md](Docs/PLANO_MIGRACAO.md): as 17 fases e a situação de cada uma.
- `Data/WebExport/`: tabelas do original extraídas em JSON (`Tools/Extracao/extrair_dados_web.mjs`).

**Sistemas implementados:**
- [Docs/sistemas/HEROI_CAMERA_MOVIMENTO.md](Docs/sistemas/HEROI_CAMERA_MOVIMENTO.md): herói jogável, câmeras isométrica e 3ª pessoa, Enhanced Input, esquiva e dash.
- [Docs/sistemas/COMBATE_INIMIGOS_PROGRESSAO.md](Docs/sistemas/COMBATE_INIMIGOS_PROGRESSAO.md): golpes e combos do original, lobos com IA, XP/nível, HUD e salvamento.
- [Docs/sistemas/RIGGING_ANIMACAO.md](Docs/sistemas/RIGGING_ANIMACAO.md): esqueleto dos heróis (Blender), IK Retargeter e animação no jogo.
- [Docs/sistemas/MENU_INVENTARIO.md](Docs/sistemas/MENU_INVENTARIO.md): menu principal, seleção de herói, mochila, armas e Continuar.
- [Docs/sistemas/LOJA_RELIQUIAS.md](Docs/sistemas/LOJA_RELIQUIAS.md): loja do mercador, relíquias, cápsulas e células (moeda única).
- [Docs/sistemas/CIDADE_AURORA.md](Docs/sistemas/CIDADE_AURORA.md): Refúgio da Aurora (praça, bairro, interiores), portas, relógio do mundo e rotina dos moradores.
- [Docs/sistemas/METAHUMAN_SISTEMA.md](Docs/sistemas/METAHUMAN_SISTEMA.md): integração com o MetaHuman Creator (verificação, o que falta, testes).
- [Docs/sistemas/DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md](Docs/sistemas/DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md): NPCs MetaHuman: auditoria (104 do original × 86 atores na Unreal), diagnóstico, arquitetura, LODs e plano por etapas.
- [Docs/sistemas/METROPOLE_SUBTERRANEA.md](Docs/sistemas/METROPOLE_SUBTERRANEA.md): Metrópole Tecnológica subterrânea (caverna, 9 zonas, torres e coluna do original, luz, portas).
- [Docs/sistemas/DOC_CLIMA_DINAMICO.md](Docs/sistemas/DOC_CLIMA_DINAMICO.md): clima dinâmico (14 estados, regiões por bioma, terreno molhado/poças/neve, qualidade, comandos `weather.*`).
- [Docs/sistemas/DOCUMENTACAO_SISTEMA_CLIMATICO_E_CEU.md](Docs/sistemas/DOCUMENTACAO_SISTEMA_CLIMATICO_E_CEU.md): clima mudando o mundo (cidade molhando/secando, raio e trovão, bandeiras com vento): auditoria, plano e testes.
- [Docs/sistemas/PAVIMENTACAO_CIDADES.md](Docs/sistemas/PAVIMENTACAO_CIDADES.md): pisos das cidades (texturas de geometria real no Blender, M_EZ_Piso com Nanite Tessellation e clima, nível L_Demo_Pisos) e peças modulares (meio-fio, canaleta, tampas, degraus; `AEZPieceInstancer`, aplicadas na Metrópole).
- [Docs/sistemas/DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md](Docs/sistemas/DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md): refinamento AAA (prompt `Docs/prompts/REFINAMENTO_VISUAL_AAA.md`): auditoria de poderes, muralhas, cyberpunk e cidade abandonada; poderes em 4 fases azuis (P1 feito); kit de muralha aplicado em Aurora (P2, §4; `Tools/Muralhas/aplicar_muralhas_aurora.py`); prédios HD da fonte inteira com Nanite (P3/P4, §5, protótipos na área de comparação; `Tools/Predios/`, `Tools/Blender/estruturas_hd.py`); próximas prioridades.
- [Docs/sistemas/DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md](Docs/sistemas/DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md) e [DOCUMENTACAO_PODERES_MAGICOS_KAEL.md](Docs/sistemas/DOCUMENTACAO_PODERES_MAGICOS_KAEL.md): portais, Retorno à Aurora e os 4 poderes do Kael (feitos e testados; barra com ícones; teste `Tools/Testes/teste_poderes.py`, fotos `foto_poder.sh`, custo `custo_poderes.sh`).
- [Docs/prompts/](Docs/prompts/): prompts longos do usuário guardados (pavimentação 01–04; portais + poderes do Kael — PRÓXIMO; muralhas e portões — depois da pavimentação).
- [Docs/sistemas/KAEL_METAHUMAN.md](Docs/sistemas/KAEL_METAHUMAN.md): Kael Veyron como MetaHuman (só rosto/cabelo no corpo original; rosto pela imagem de referência `Docs/Referencias/Kael/`, estúdio `L_Estudio_Retrato`, expressões, testes, backups).
- Kael v2 (corpo inteiro MetaHuman + armaduras Meshy 1,5 M tri): seção "Kael v2" do KAEL_METAHUMAN.md, Fase 0 em `Saved/ArmorPipeline/00_discovery.md`, prompts `Docs/prompts/KAEL_*.md`, ferramentas `Tools/ArmorPipeline/`.
- [Docs/sistemas/DOCUMENTACAO_RIG_ARMADURA_E_ESPADA_KAEL.md](Docs/sistemas/DOCUMENTACAO_RIG_ARMADURA_E_ESPADA_KAEL.md): rig, pesos rígidos da armadura, elmo, mãos, espada nas costas, sacar/guardar e coldre do Kael v2 (auditoria e plano).
- [Docs/sistemas/DOCUMENTACAO_FISICA_DAS_ROUPAS_CHAOS_CLOTH.md](Docs/sistemas/DOCUMENTACAO_FISICA_DAS_ROUPAS_CHAOS_CLOTH.md): física das roupas (Chaos Cloth) — protótipo no manto do Kael v2; prompt em `Docs/prompts/FISICA_ROUPAS_CHAOS_CLOTH.md`.
- [Docs/sistemas/DOCUMENTACAO_SISTEMA_ORBITAL.md](Docs/sistemas/DOCUMENTACAO_SISTEMA_ORBITAL.md): sistema celeste (6 astros, órbitas, visual de dia/noite, receita de teste).
- [Docs/sistemas/MUNDO_8K.md](Docs/sistemas/MUNDO_8K.md): mundo expandido ×4 (8,1 km) pelo mapa artístico: medidas, paisagem por C++, material com parallax, água, rede de caminhos, flora, fauna, ferramentas e o que falta.
- [Docs/sistemas/SISTEMA_COMBATE.md](Docs/sistemas/SISTEMA_COMBATE.md): combate portado (DT_Attacks/DT_Combos), golpe → animação, acerto pela lâmina e tempo alinhado, o que falta.
- [Docs/sistemas/SISTEMA_ANIMACOES.md](Docs/sistemas/SISTEMA_ANIMACOES.md): auditoria de animações e os golpes de espada do Kael criados no projeto (IK, ferramentas, testes).
- [Docs/sistemas/ANIMATION_IMPORT_REPORT.md](Docs/sistemas/ANIMATION_IMPORT_REPORT.md): pacotes de animação (Paragon importado; 573 ausente) e manifesto `ANIMATION_MANIFEST.csv`.
- [Docs/sistemas/TESTES_COMBATE.md](Docs/sistemas/TESTES_COMBATE.md): ferramentas e resultados dos testes de combate e animação no jogo.
- [Docs/sistemas/SISTEMA_HUD.md](Docs/sistemas/SISTEMA_HUD.md): HUD portada do original (vitais, radar, combo) e como fotografar a HUD.
- **Central de tarefas:** [Docs/Tarefas/TAREFAS_MESTRE.md](Docs/Tarefas/TAREFAS_MESTRE.md) (painel), `CHECKLIST_DETALHADO.md` (cada detalhe de cada prompt), `PROMPTS_SESSAO.md` (origem dos pedidos), `BACKLOG_COMPLETO.md` (requisitos), `MAPA_DE_DEPENDENCIAS.md`, `REGISTRO_DE_IMPLEMENTACAO.md`, `RELATORIO_DE_TESTES.md`.
- **Referências permanentes:** `Documentacao/` (2 PDFs: direção visual PC e pipeline Blender + Unreal); comparação em [Docs/sistemas/COMPARACAO_DOCUMENTACAO_PC.md](Docs/sistemas/COMPARACAO_DOCUMENTACAO_PC.md).
- [Docs/sistemas/PACOTES_FAB.md](Docs/sistemas/PACOTES_FAB.md): pacotes do Fab no projeto e o uso previsto de cada um.
- [Docs/sistemas/NPCS_FEMININOS.md](Docs/sistemas/NPCS_FEMININOS.md): auditoria da população das cidades seguras e plano do pedido de cidades/cyberpunk/vegetação.
- [Docs/sistemas/GRAFICOS_UNREAL.md](Docs/sistemas/GRAFICOS_UNREAL.md): perfis Low…Ultra e Android, pós-processo, rastros (3 fps fora de foco), câmeras.

**Planejados (dados auditados):**
- [Docs/sistemas/MUNDO_REGIOES.md](Docs/sistemas/MUNDO_REGIOES.md): 11 regiões, 141 zonas, cidades, masmorras e como o mundo contínuo será montado.
- [Docs/sistemas/MAPAS_E_REGIOES.md](Docs/sistemas/MAPAS_E_REGIOES.md): auditoria do original (11 regiões, 141 zonas, masmorras, portais), gerada por `Tools/Mundo/auditar_mapas.py`.
- [Docs/sistemas/CIDADES_SEGURAS.md](Docs/sistemas/CIDADES_SEGURAS.md) e [Docs/sistemas/CIDADES_PERIGOSAS.md](Docs/sistemas/CIDADES_PERIGOSAS.md): assentamentos seguros (29 zonas) e hostis (37), com a situação na Unreal.
- [Docs/sistemas/CRIADOR_PERSONAGEM.md](Docs/sistemas/CRIADOR_PERSONAGEM.md): 5 classes, 33 campos de aparência, peças GLB e encaixe.

## Ambiente
- UE 5.8.4 (CL 58902052) em `C:\Program Files\Epic Games\UE_5.8`.
- Visual Studio 2026 Community, MSVC 14.52. Python 3.14. Blender 5.2 e 4.5.
- Ryzen 7 5700X · RTX 5070 12 GB · 32 GB RAM.
- Unreal MCP nativo (plugin ModelContextProtocol) com EditorToolset: atores, cena, Blueprints, assets e materiais.
- **Vegetação e vento:** [Docs/sistemas/DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md](Docs/sistemas/DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md) (Nanite Foliage, Dynamic Wind, `ez.Vento`, desempenho).
