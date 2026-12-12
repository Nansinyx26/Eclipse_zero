# Física das roupas (Chaos Cloth) — Eclipse Zero

Prompt: [Docs/prompts/FISICA_ROUPAS_CHAOS_CLOTH.md](../prompts/FISICA_ROUPAS_CHAOS_CLOTH.md) (2026-12-05).
Ordem pedida: auditoria → protótipo na capa do Kael validado em todas as situações → depois os outros personagens.
**Estado (2026-12-05): manto do Kael v2 validado em movimento (estúdio) e no herói jogável (Kael v2 no `L_Eclipse_Mundo`),
com vento ligado ao clima. Faltam: LOD/desempenho e os outros heróis.**

## 1. Auditoria (feita só para o Kael v2 até agora)
| Peça (Kael v2, `Characters/Heroes/Kael/Armaduras/`) | Tipo | Simulação |
|---|---|---|
| Fantasy Armor (peitoral, ombreiras, tassetes) | armadura rígida | **não** (pesos do corpo; tassetes podem ganhar ossos/animação secundária depois) |
| fantasy_pants | calça de couro com placas | não (segue as pernas) |
| Botas Alta-Fenda (par) | rígida | não |
| Armored Gauntlet (par) | rígida | não |
| **Manto do Abismo Rachado** | manto de tecido pesado | **sim — Chaos Cloth (protótipo)** |
- Esqueleto: `metahuman_base_skel` (corpo MetaHuman do Kael v2). Colisão: `PHYS_MHC_Kael_Veyron_Corpo` (PhysicsAsset gerado
  pela montagem do MetaHuman; o tecido usa só esferas e cápsulas dele).
- Animações usadas no teste: `Characters/MetaHumans/Animation/` (`MM_Idle_MH`, `MF_Unarmed_Walk/Jog_*_MH`, `MM_Attack_01_MH`...).
  O corpo do MetaHuman não tem Animation Blueprint próprio no jogo (o herói usa Single Node).
- **Ainda não auditados:** Drako, Lyra, Orion e Sera (heróis com o corpo original + cabeça MetaHuman; roupas = malhas da ficha).

## 2. Como foi feito (protótipo)
Caminho: tecido da própria malha com esqueleto (ferramenta "Clothing" da Skeletal Mesh), simulado pelo **Chaos Cloth**.
Escolhido porque as peças de armadura já são malhas com esqueleto que seguem o corpo por leader pose; o Dataflow Cloth
(ChaosClothAsset + ChaosClothComponent) é um componente separado — **avaliar depois** se compensa migrar.
- C++ (editor): `Source/EclipseZero/Armor/EZClothLibrary.h/.cpp`
  - `CreateClothFromSection(Malha, LOD, Seção, PhysicsAsset, PresoAcimaZ, SoltoAbaixoZ, MaxDistanciaCm)`: cria o tecido a partir
    da seção (fábrica do `ClothingSystemEditorInterface`), pinta a **distância máxima** pela altura (0 acima dos ombros =
    preso no skinning; smoothstep até o máximo na barra) e liga com `FSkeletalMeshClothingSystemUtilities::AssignClothingToSection`.
  - `ApplyClothPreset(Malha, FEZClothPreset)`: massa, rigidez, amortecimento, colisão, CCD, inércia, arrasto/sustentação, iterações
    (o Python não enxerga as propriedades do `UChaosClothConfig`).
  - `IsSectionUsingCloth`.
- Python: `Tools/ArmorPipeline/ue_tecido_manto.py <slug> <preso> <solto> <max> <preset.json>` (desliga o Nanite da peça: tecido +
  Nanite de malha com esqueleto não é garantido; o manto tem 31 mil triângulos originais).
- Preset `Tools/ArmorPipeline/tecido/manto_pesado.json` (**v2**): densidade 0,9 kg/m², rigidez 1,0/dobra 0,8, amortecimento
  0,08/local 0,12, colisão 1,5 cm, atrito 0,6, **CCD ligado**, inércia 0,65 (linear)/0,6 (angular), arrasto 0,06, sustentação 0,03,
  2 iterações. (v1 com densidade 0,6 e inércia 0,75 abria como asa na corrida e no giro.)
- Manto: distância máxima 0 acima de 145 cm, até **50 cm** abaixo de 75 cm; 15.865 vértices simulados, 2.254 presos.

## 3. Testes (PIE, estúdio `L_Estudio_Retrato`, ator `Estudio_Avulso`)
Roteiro quadro a quadro: `Tools/ArmorPipeline/teste_movimento_tecido.py <prefixo>` — move e gira o ator **sem
teletransporte** com a animação de cada trecho e fotografa de lado (câmera e luzes acompanham; luzes do estúdio passaram a
**móveis**, antes estacionárias e paradas no PIE). Fotos: `Docs/Evidencias/Kael_Tecido/<prefixo>_NN_<momento>.png`.
Resultado final (preset v2): `Docs/Evidencias/Kael_Tecido/kael_v2_manto_movimento_folha.png`.
| Situação | Resultado (preset v2) |
|---|---|
| Parado (Idle) | pende reto atrás; antes da física ficava rígido e aberto |
| Caminhada 150 cm/s | acompanha os passos, pontas balançando |
| Corrida 350 cm/s | puxado para trás, sem virar "bandeira" |
| Giro de 180° correndo | balança em volta do corpo e acompanha a rotação |
| Parada brusca | passa à frente por inércia (0,2 s), volta (0,7 s), assenta (~1,5 s) |
| Salto 55 cm / aterrissagem | sobe no ar, assenta ao aterrissar |
| Esquiva 700 cm/s | fica para trás e volta |
| Golpe 1 + golpe 2 | acompanha a rotação do tronco |
| Poderes mágicos, combos reais, rolamento | **falta** (herói jogável ainda não é o Kael v2) |
| Vento leve/forte/tempestade | **falta** |
Limitações do teste: com o editor em segundo plano o PIE roda a ~8–23 quadros/s (passo maior na simulação); no SceneCapture os
grooms (cabelo/barba) aparecem atrasados/descolados com o personagem em movimento (o capture usa a posição do quadro anterior
— não é do tecido; conferir no viewport real).

## 4. Vento (feito, 2026-12-05)
Não usa `WindDirectionalSource` (é do SpeedTree). `AEZHeroCharacter::UpdateClothWind` (4×/s, não a cada quadro): para cada
peça com tecido, `UChaosClothingSimulationInteractor` → `GetClothingInteractor(nome do tecido)` → `UChaosClothingInteractor::
SetAerodynamics(arrasto 0,07, sustentação 0,04, velocidade do ar)`. Velocidade = direção × intensidade do `UEZWindSubsystem`
× `ClothWindSpeed` (500 cm/s) × variação lenta. O clima (`EZWeatherSubsystem`) manda intensidade e rajadas pelo
`SetBaseWind`/`SetGusts`; teste: `ez.Vento <intensidade> [velocidade]`.
| Nível | Intensidade | Ar no tecido | Resultado (PIE, `L_Eclipse_Mundo`) |
|---|---|---|---|
| sem vento | 0 | 0 | manto pende reto |
| brisa | ~0,3 | ~1,9 m/s | (previsto) pontas balançam |
| moderado | 1 | 6,3 m/s | manto inclina na direção do vento |
| forte | 2 | ~12 m/s | (previsto) manto empurrado |
| tempestade | 3,5 | 21 m/s | manto jogado com força, rajadas |
Evidência: `Docs/Evidencias/Kael_Tecido/kael_v2_vento_0_1_3.5.png`.

## 5. Problemas e soluções
- Python não cria tecido a partir de seção → função C++ de editor.
- `BindToSkeletalMesh` sozinho + `PostEditChange` perdia a ligação (a reconstrução refaz a seção) → usar
  `FSkeletalMeshClothingSystemUtilities::AssignClothingToSection` (grava também os dados de usuário da seção original).
- `UChaosClothConfig` aparece no Python como `ClothConfigBase` (só `density` acessível) → preset em C++.
- Teste de giro com `set_actor_rotation` (teleport=True) não serve: o Chaos reinicia o tecido. Mover com teleport=False por quadro.
- Luzes estacionárias não se movem no PIE: as do estúdio viraram móveis (só o mapa de teste).
- Preset v1 leve demais (manto abria como asa): v2 mais pesado e amortecido.

## 6. Próximas tarefas
1. (feito) Kael v2 é o herói jogável; falta repetir os testes com controle real + poderes (poderes ainda sem animação no v2).
2. (feito) Vento pelo interactor ligado ao clima. Conferir brisa/forte/rajadas em jogo e ajustar arrasto por tecido.
3. LOD/desempenho (jogador alto; NPCs médio/baixo; suspender fora de vista) e medição de custo.
4. Auditoria e protótipos de Drako, Lyra, Orion e Sera (só peças reais).
5. Avaliar Dataflow Cloth para peças novas.

## 7. Manto _fix (2026-12-06, pedido do usuário: capa ia para a frente, abria como asa, "caixa" na nuca, colada no corpo)
Diagnóstico (Blender, `drapear_manto.py previa`; foto `Docs/Evidencias/Kael_Tecido/manto_fix_antes.png`): o manto Meshy é
um **sino de 1,3 m** de largura cujas pontas dão a volta até 33 cm à frente do corpo; 72 % dos vértices seguiam a
**pelve**; a gola subia em arco atrás da cabeça (a "caixa"). O Chaos prende o tecido em volta da pose ANIMADA (distância
máxima), então preset nenhum corrige uma forma de repouso errada. Fotos do jogo antes: `jogo_antes_{frente,dir,tras}.png`.
Correção (cópia `Manto_do_Abismo_Rachado_fix`; original intacto):
- `Tools/ArmorPipeline/drapear_manto.py forma` (Blender, ~5 s): laterais até no máx. 86° do eixo das costas; barra =
  envelope do corpo (o mais saliente ACIMA de cada ponto: costas/glúteos) + **6 cm de folga** + 50 % da abertura original;
  13 dobras verticais (4,5 cm) para não esmagar a textura; gola encostada pelo raio (injetivo) — presa só na nuca;
  vértices dentro do corpo saem pelo raio; triângulos quase colineares corrigidos (0 restantes); normais orientadas;
  pesos só `neck_01`/`spine_05`/clavículas (nada de pelve/pernas/braços). Mesmo número de triângulos (30.963).
  Saída `Data/ArmorPipeline/Kael/Manto_do_Abismo_Rachado_fix/` + foto `manto_fix_depois.png`.
- Simulação de pano do Blender **não serve** aqui: não estreita um sino e, com o corpo como colisor, explodia.
- Unreal: `ue_importar_peca.py Manto_do_Abismo_Rachado_fix` → `ue_tecido_manto.py Manto_do_Abismo_Rachado_fix 145 75 30
  Tools/ArmorPipeline/tecido/manto_fix.json` (nuca presa até 12 cm, livre a partir de 45 cm, máx. 30 cm, Backstop raio 50 /
  dist. 3, amortecimento 0,3, gravidade 0,6, 2 iterações, colisão 4 cm) → `ue_trocar_manto_fix.py usar|voltar`
  (backup da DA em `Saved/Backups/manto_fix_2026-12-06/`; MI _fix com os parâmetros do original + Two Sided).
- **Máscara (abas ocultas):** 20 % dos vértices (abas que no original atravessavam o corpo pela frente; na forma nova viravam
  faixas achatadas) recebem cor de vértice R=0; `ue_manto_mascara.py usar|voltar` cria `M_EZ_ArmaduraMeshy_MantoMascara`
  (cópia do mestre, Masked + Two Sided, Opacity Mask = VertexColor.R) e põe como pai do MI _fix. Nenhum polígono apagado.
  Ordem na Unreal: importar → tecido → máscara (a importação volta o pai do MI para o mestre).
- **Backstop só nas normais para fora** (C++ `SetMaxDistanceFromBone`, Live Coding 2026-12-06): o manto tem ~1/3 das normais
  para dentro (partes dobradas); nelas o backstop empurraria o tecido contra o corpo.
- **Testado no herói jogável (PIE `L_Eclipse_Mundo`, campo aberto):** parado (frente/lado/costas) e em movimento real
  (`Tools/ArmorPipeline/teste_manto_jogo.py`: corrida 690 cm/s, giro 180°, parada brusca, assentado). Capa solta atrás,
  não vai para a frente das pernas, sem faixas. Fotos: `Docs/Evidencias/Kael_Tecido/jogo_antes_folha.png`,
  `jogo_depois_folha.png`, `manto_fix_jogo_folha.png`. Ressalva: o PIE rodou a ~2 quadros/s (editor em segundo plano e
  outra sessão montando MetaHuman): conferir o balanço jogando com o editor em foco.
- Reverter: `ue_trocar_manto_fix.py voltar` (ficha volta ao manto original; backup da DA em `Saved/Backups/manto_fix_2026-12-06/`).
