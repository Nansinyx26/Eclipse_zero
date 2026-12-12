# Registro de implementação

Formato: data · tarefa · o que foi feito · arquivos · teste · resultado · pendências.

- **2026-11-22 · T-001** Kael MetaHuman definitivo. `Tools/MetaHuman/*`, `DA_Hero_Kael_MH`. Fotos no jogo. Aprovado.
- **2026-11-22 · T-002** Paragon Kwang/Greystone (67 anims) redirecionadas e ligadas aos golpes; blend space corrigido.
  `Tools/Animacao/importar_paragon.py`, `ligar_paragon_kael.py`. Combos testados no mundo 8 km. Aprovado.
- **2026-11-22 · T-003** Acerto pela lâmina (amostrador da animação a 120 Hz), janela do corte alinhada à fase ativa.
  `EZCombatComponent`, `EZHeroCharacter`, `Tools/Animacao/janela_corte.py`. Bateria contra lobo. Aprovado.
- **2026-11-22 · T-004 (parcial)** Rastro e anel de área em malha procedural; raio Spline VFX na lâmina.
  Pendente: Niagara curvo (Doc 01 §2.2 mostra a 1ª versão como "faixa branca").
- **2026-11-23 · T-005** HUD portada do original. `UI/EZHUDWidget.*`. Fotos (normal, vida baixa, combo). Aprovado.
  Bug que causou: crash por `Add(P[0])`, corrigido.
- **2026-11-23 · T-011 (parcial)** Backup `Backups/2026-11-23_baseline_8k`; CSV 1440p (GPU 5,7 ms, 60 fps travado).
  1080p inválida (dois jogos abertos).
- **2026-11-23 · T-006** Grama da paisagem: `LGT_Campo`/`LGT_Floresta`, saída de grama no `M_Terreno_8k`,
  `grass.GrassMap.UseRuntimeGeneration=1`, `NamedGrassTypes` atualizado e salvo em 257 pedaços
  (`Tools/Mundo/grama_terreno.py`, `atualizar_grama_paisagem.py`, `Tools/Testes/grama_aqui.py`,
  `UEZWorldLibrary::RegenerateGrassAt`). Grama e flores visíveis no jogo. Falta o visual da referência (T-052).
- **2026-11-27 · T-051 (em teste)** `AEZVegetationScatter` aceita malhas com esqueleto (`SkinnedMeshes`,
  `UInstancedSkinnedMeshComponent`; compilado). Plugins DynamicWind e ProceduralVegetationEditor ligados no
  `.uproject` (backup). Receitas do `Tools/Mundo/povoar_flora8k.py` trocadas pelos pacotes realistas (prefixo `SK:` =
  Megaplant com esqueleto); kit low-poly do web fora do mapa (arquivos preservados). Resultado: 339 blocos,
  **48.653 instâncias**. Foto no jogo: `Docs/Evidencias/Mundo8k/floresta_realista_1.png` (árvores e arbustos
  realistas; Megaplants sem folhas). Pendente: folhas (T-058), vento, FPS.
- **2026-11-27 · T-058 (em implementação)** Causa das Megaplants sem folhas: Nanite Foliage desligado
  (`r.Nanite.Foliage`). Ligado no `DefaultEngine.ini`; editor reiniciado. Pendente: foto com folhas.
- **2026-11-27 · T-010** Central de tarefas criada (`Docs/Tarefas/`).
- **2026-11-27 · T-058** Nanite Foliage ligado (`r.Nanite.Foliage=1`); Megaplants com copa cheia no editor e no jogo
  (`megaplant_sem_nanite_foliage.png` → `megaplant_com_nanite_foliage.png`, `floresta_realista_3_pie_folhas.png`).
- **2026-11-27 · T-051 (em teste)** Floresta realista no jogo validada visualmente. Prévia de desempenho no PIE do editor
  (~3792×2200): GPU 26,9 ms, quadro 33,3 ms, GT 21 ms, 12 GB de RAM. Falta medição 1440p fora do editor e vento.
- **2026-11-27 · T-062** Proteção contra cair do mapa (`UEZFallGuardComponent`), compilada e testada no PIE (5 casos).
- **2026-11-27 · T-010** `CHECKLIST_DETALHADO.md` (168 itens de todos os prompts; gerado por
  `Tools/Tarefas/gerar_checklist.py`).
- **2026-11-27 · T-051 CONCLUÍDA E VALIDADA** Floresta realista nos 6 biomas sem low-poly (`bioma_*.png`), ciprestes
  secos só como acento na neve, 48.637 instâncias. 1440p fora do editor: campo GPU 7,25 ms, floresta 9,87 ms, 60 fps.
- **2026-11-27 · T-058** Dynamic Wind ligado às instâncias (`DA_VentoDinamico`, `AEZVegetationScatter::WindProvider`);
  `UEZWindSubsystem` (vento base, rajadas, `ez.Vento`); `ez.IrPara` para testes/benchmarks;
  `DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md`.
- **2026-11-27 · T-023 CONCLUÍDA E VALIDADA** Azure Nightblade no Kael: GLB copiado para `Data/Kael/Espada/`, importado em
  `/Game/EclipseZero/Weapons/Kael/azure_nightblade`, guarda alinhada à da espada antiga (perfil de largura medido:
  giro 180° + 19,4 cm), base da lâmina pela empunhadura real, janela do corte remedida e gravada, bateria de acerto ok.
  `Tools/Import/importar_azure_nightblade.py`, `ligar_azure_nightblade.py [voltar]`.
- **2026-11-27 · T-024 CONCLUÍDA E VALIDADA** Aura azul: `WeaponAuraFx`/`WeaponAuraParams`/`WeaponAuraCombatBoost` na
  ficha, `AEZHeroCharacter::UpdateWeaponAura` (spline da empunhadura à ponta, mão e costas). Efeito Spline VFX Magic,
  `_ColorHue=0.42`, `_Brightness=0.8`, faíscas e luz. `Tools/VFX/ligar_aura_espada.py`, `Tools/Testes/aura_param.py`.
- **2026-11-27 · T-040/T-041 (EM TESTE)** 11 idles do Free Idle Animation Pack redirecionados para o Kael
  (`Tools/Animacao/retarget_idles.py` → `/Game/EclipseZero/Animations/Idles/Kael`). Ficha: `IdleVariations` (Looter,
  Guard), `CombatIdleVariations` (Sword, Combat), `IdleVariationInterval` 7–14 s, `SheatheAnim`, `SheatheAttachTime`,
  `WeaponKeepDrawnEnemyRadius` 15 m. Herói: variações por temporizador (sem repetir, cortadas por qualquer movimento),
  arma fica na mão com golpe/carga/esquiva/inimigo perto/6 s após combate, guardar com animação cancelável.
  Animação de guardar GERADA na Unreal com IK de dois ossos (`Tools/Animacao/gerar_guardar_espada.py`,
  `A_Kael_guardar_espada`, mão a 0,0 cm do cabo em 0,6–0,7 s). Testes: variações em exploração ok; combo → combate →
  guardou aos 6 s ok. **ATENÇÃO:** o corte da variação de combate ao guardar foi aplicado por Live Coding; fazer a
  compilação completa antes de reabrir o editor. Falta: foto clara do gesto de guardar (contraluz), teste com inimigo
  perto, cancelar guardando, documento `DOCUMENTACAO_IDLE_E_ANIMACOES_PERSONAGENS.md`.

### 2026-11-27 · T-070 clima dinâmico (2ª parte)
- `AEZWeatherRegion` (novo): raio, perfil (campo, floresta, neve, deserto, costa, sombrio, devastado), climas
  permitidos, clima típico; sempre carregado. `Tools/Clima/regioes_clima.py [mundo=20k]` coloca um por região do layout.
- `UEZWeatherSubsystem`: região mais próxima a cada 2 s (`GetCurrentRegionName`); ao entrar, se o clima não é
  permitido (ou 60 % de chance), vai ao típico em 40 s. Qualidade `SetQualityLevel`/`weather.quality` (Baixo 1
  emissor, Médio 2 + respingos, Alto 3 + volumétrica, Ultra 4; −1 segue o Scalability). Cor da neblina por clima.
  Chuva forte/tempestades mais claras (sol 0,42–0,5, céu 0,9–1,0, densidade de nuvem 0,8–0,85). Grafo: poeira a
  partir de limpo/parcial.
- `Tools/Clima/clima_terreno.py [desfazer]`: 3 nós Custom no M_Terreno_8k (cor, aspereza, normal) lendo Wetness,
  PuddleAmount e SnowAmount da MPC_Weather; poças nas partes baixas e planas, neve nas faces para cima. Idempotente.

### 2026-11-27 · T-055 Metrópole v3 ("Ajustar Metrópole")
- `construir_metropole.py`: luzes em candelas reais (teto 3.000, postes 400–500 em grade nas ruas e nas zonas),
  PostProcessVolume na caverna, piso de asfalto por tema com juntas de 10 m e meio-fio, prédios do original ×1,5,
  68 torres do original nas bordas das zonas (23–33 m, ruas no meio dos lados, 60 % com neon vertical), coluna holo
  de 14 m com anel de luz no centro da Praça. Vapor com extinção 0,02 aplicado na reconstrução.
