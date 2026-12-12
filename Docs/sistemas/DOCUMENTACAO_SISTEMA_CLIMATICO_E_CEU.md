# Sistema climático e céu dinâmico — auditoria, diagnóstico e plano (prompt-mestre, 2026-11-28)

Pedido central do usuário: "uma tempestade deve escurecer a cidade, molhar as ruas, movimentar árvores e bandeiras,
produzir relâmpagos e depois deixar o ambiente secar gradualmente". Base técnica já existente:
[DOC_CLIMA_DINAMICO.md](DOC_CLIMA_DINAMICO.md) (T-070). Este documento NÃO duplica o sistema: estende o
`UEZWeatherSubsystem`.

## 1. Auditoria (o que existe hoje, medido no projeto)
| Item | Estado | Onde |
|---|---|---|
| 14 estados, transição suave, ciclo automático, regiões por bioma, qualidade 0–3 | funciona, testado | `EZWeatherSubsystem`, `EZWeatherRegion` |
| Céu/luz escurecendo (nuvens, sol ×0,42 e céu ×0,9 na tempestade elétrica, neblina chumbo) | funciona | presets em `FillDefaultPresets` (C++) |
| Chuva (Cascade do Soul: City, até 4 emissores na câmera), respingos, som de chuva | funciona | `UpdatePrecipitation` |
| Umidade sobe (~40 s) e seca (~2 min); neve acumula/derrete; tudo na `MPC_Weather` | funciona | `Wetness`, `SnowCover` |
| Terreno molhado/poças/neve | só no `M_Terreno_8k` (mapa de 8 km) | `Tools/Clima/clima_terreno.py` |
| Vegetação molhada/neve | 10 mestres + cópia do mestre das Megaplants | `Tools/Clima/clima_vegetacao.py` |
| Vento nas árvores (Megaplants, Dynamic Wind) e no cabelo do Kael | funciona (intensidade 0,6 no limpo, 5,0 na tempestade) | `EZWindSubsystem`, `UpdateHairWind` |
| Relâmpago | só clarão (céu ×4, sol +60 % por 0,25 s); **nenhum raio visível** | `UpdateLightning` |
| Trovão | **não existe** (nenhum som de trovão no projeto) | — |
| Abrigo (sem chuva dentro) | só por `AEZAmbientZone` (1 por mapa: Metrópole) | `IsPlayerSheltered` |

**Mapas** (fato que muda o plano):
- O jogo (menu → jogar) abre **`L_Eclipse_Mundo` (2 km)**: é lá que estão as cidades de superfície (Refúgio da
  Aurora, Velmora, ruínas). 1.207 atores: 587 malhas, 60 blocos de cidade (`EZCityBlock`), 22 portas, 6 estandartes.
- O **`L_Eclipse_Mundo_8k`** (mundo futuro) só tem a Metrópole, que é **subterrânea** (caverna, sem chuva por
  design do original). As cidades ainda não foram reconstruídas nele.
- Logo, "molhar as ruas da cidade" = Aurora/Velmora no mapa de 2 km (e, no 8 km, quando as cidades existirem).

**Materiais das superfícies da cidade** (Asset Registry dos atores do mapa de 2 km, por material-mestre):
| Mestre | Usos | Situação |
|---|---|---|
| `/InterchangeAssets/gltf/Substrate/M_GLTF` (plugin Interchange) | 897 | todos os GLB do original (prédios do kit, bancas, estações, móveis, estandartes). Conteúdo de plugin: **não editar** |
| `/Game/EclipseZero/Materials/M_EZCor` | 60 | caixas dos distritos (paredes, telhados, ruas, anéis da praça, bandeiras em caixa) e salas dos interiores |
| `/Game/EclipseZero/Materials/M_Terreno_Floresta` | 65 | chão do mapa de 2 km — sem clima |
| `M_ProcGrid` (modelo do engine), `WorldGridMaterial`, `DefaultMaterial` | 185 | paisagem/placeholders do mapa antigo |
O projeto usa **Substrate** (`r.Substrate=True`, GBuffer misturável). O `M_GLTF` termina na função
`MF_GLTFPBR` com entradas nomeadas (`base_color`, `roughness`, `normal`…) — dá para interceptar numa cópia.

**Recursos disponíveis (grátis, já no projeto ou no original)**:
- Raio: `/Game/_SplineVFX/NS/NS_Spline_ElectricLightning` (Niagara por spline; o herói já usa SplineVFX).
- Trovão: `assets/sfx/gerados/thunder.mp3` do original (1,2 s). ffmpeg já instalado (converte para WAV fora do Content).
- Vento forte: `/Game/SoulCity/Sound/Wav/AmbientLooping/WindExterior01/02`.
- Bandeiras: `SM_estandarte_rubro` (kit do original, 282 vértices, 3,3 m, 6 no mapa de 2 km) e as bandeiras em caixa
  dos distritos da Aurora (`construir_cidade.py`, cor #7a2a2a).

## 2. Diagnóstico (por que a tempestade ainda não "muda o mundo")
1. A cidade jogável não molha: `M_EZCor` e `M_GLTF` não leem a `MPC_Weather`; o chão do mapa de 2 km também não.
2. O relâmpago é só luz: falta o raio visível e o trovão (som com atraso pela distância).
3. Bandeiras são rígidas (caixas e malha sem vento).
4. Secagem é uma só curva: poças somem junto com a umidade (o real: superfícies secam antes, poças depois).
5. Interiores da Aurora não têm `AEZAmbientZone`: precisa conferir se a chuva aparece dentro (a câmera leva os
   emissores) e evitar que o chão dos interiores (mesmos materiais) fique molhado.

## 3. Plano (aditivo, reversível, sem plugin pago, sem mudar a versão da UE)
| Fase | O que | Como | Reverter |
|---|---|---|---|
| F1 | Cidade molhada e secando | nós Custom do clima no `M_EZCor`; cópia `M_GLTF_EZ` (projeto) com os mesmos nós e as MIs das malhas **colocadas nos mapas** reparentadas para ela (personagens ficam no original); `M_Terreno_Floresta` com o mesmo tratamento do terreno. Paredes: escurecem e escorrem; chão/telhados: brilho, poças nas partes planas; neve só em faces para cima | `desfazer` de cada script; lista das MIs e pais originais em `Saved/bak_clima/` |
| F1b | Secagem gradual | `PuddleAmount` vira acumulador próprio (enche devagar, seca ~2× mais devagar que a umidade); MPC zera umidade/poças/neve quando o jogador está abrigado (interiores e caverna não veem o lado de fora) | C++ com backup |
| F2 | Raio e trovão | raio Niagara (spline em zigue-zague de ~1,5 km até o chão, 0,4–3 km do jogador) junto do clarão; trovão com atraso = distância ÷ 343 m/s, volume e tom pela distância, ribombo em 2–3 camadas | C++ com backup |
| F3 | Vento em bandeiras | `M_GLTF_EZ` com chave estática "Tecido" (WPO de tremular pelo `WindIntensity` da MPC, preso no mastro); MI própria do estandarte; som de vento forte em loop pela intensidade | chave desligada = igual ao original |
| F4 | Teste da tempestade completa | Aurora no mapa de 2 km: limpo → tempestade elétrica → limpo, mesma câmera, série de fotos (seco, molhando, encharcado com raio, secando, seco) + registro de raios/trovões e tempos | — |
| Depois | Data Asset dos presets, clima no save, benchmark dos 4 climas | — | — |

Riscos e cuidados: o `M_GLTF` original e os materiais do plugin ficam intactos; nada é apagado; a 1ª rodada
depois de mudar materiais compila shaders (descartar medições dessa rodada); não declarar pronto sem foto no jogo.

## 4. Progresso (2026-11-28)
### F1 — cidade molhada e secando: FEITO, testado no PIE (mercado da Aurora, mapa de 2 km)
- `Tools/Clima/clima_cidade.py <ezcor|floresta|gltf|reparentar|tudo> [desfazer]`: nós Custom `EZ_Clima_Cor/_Asp/_Nor`
  no `M_EZCor` (248 instr.), no `M_Terreno_Floresta` e na cópia `/Game/EclipseZero/Clima/M_GLTF_EZ` (775 instr.; o
  `M_GLTF` do plugin ficou intacto, 722). 141 MIs das malhas colocadas nos dois mapas reparentadas para a cópia
  (124 prédios/props do kit, 17 de ambientes); pais originais em `Saved/bak_clima/reparentar_gltf.json`.
- Abrigo: `Tools/Clima/abrigo_interiores.py` criou `aurora_interiores_abrigo` (AEZAmbientZone sobre as 5 salas, a
  neblina continua igual); o mesmo código foi para `construir_cidade.py`. Abrigado ⇒ MPC manda umidade/poças/neve 0.
- Poças com acumulador próprio (C++): enchem em ~1 min de chuva moderada+ com o chão encharcado; sem chuva secam em
  ~5 min, DEPOIS da umidade (~2 min).
- Medido: tempestade elétrica, 75 s → umidade 1,0, poças 0,72; fotos da mesma câmera em
  `Docs/Evidencias/Clima_Mundo/folha_cidade_tempestade.png` (seca → molhando → poças refletindo as luzes).
- Bug achado e corrigido: o ruído da neve (`(H − 0,5)`) criava manchas brancas com neve 0 — no terreno
  (`clima_terreno.py`, desde a T-070) e na cidade. Agora × `saturate(Snow × 4)`.

### F2 — raio e trovão: FEITO (C++), testado no PIE
- `AEZLightningBolt` (novo, `Source/EclipseZero/WorldSystem/EZLightningBolt.*`): canal em zigue-zague de 26 cilindros
  + 2–4 galhos, material `M_EZ_Raio` (unlit, brilho 300 × pulso), 2–3 pulsos e some em ~0,5 s; luz pontual curta no
  impacto se < 1,2 km. O Niagara `NS_Spline_ElectricLightning` foi testado e descartado para o céu (faíscas laterais
  viram riscos gigantes; `raio_proto_*.png`).
- `UEZWeatherSubsystem::TriggerLightning`: 70 % com raio, 30 % só clarão nas nuvens; 0,5–3,5 km (mais longe que
  perto), 65 % na frente da câmera; o céu pisca junto com os pulsos (força pela distância).
- Trovão: `SW_Trovao_Perto` (< 1,2 km, 3,9 s com eco) / `SW_Trovao_Distante` (ribombo grave de 6 s), derivados por
  ffmpeg do `thunder.mp3` do original (`Data/Audio/Clima/`, `Tools/Clima/criar_recursos_raio.py`); atraso =
  distância ÷ 343 m/s; volume cai com a distância; abafado abrigado. Medido: 10 trovões, 1,9 km → 5,5 s.
- Vento forte: `WindExterior01` (Soul: City) em loop, volume pela intensidade (0 na brisa, 0,7 na tempestade).
- Teste: `weather.lightning [m] [0]` (console) e `Tools/Testes/foto_clima_cidade.py raio <m> <png> [yaw]`.

### F4 — teste da tempestade completa (mesma câmera no mercado da Aurora)
| Momento | Medido | Foto |
|---|---|---|
| Limpo | umidade 0, poças 0, céu azul | `cidade_0_seca.png` |
| Tempestade elétrica +30 s | umidade 0,52, céu cinza, cidade escurece | `cidade_1_molhando.png` |
| +75 s | umidade 1,0, poças 0,72, chão espelhando as luzes | `cidade_2_encharcada.png` |
| Raio na frente a 0,7 / 1,5 / 3 km | 0,7 km: clarão ilumina o mercado todo; 1,5 e 3 km: raio branco em zigue-zague com galhos acima dos telhados | `raio_frente_*.png` |
| Limpo +1 min | umidade 0,64, poças 0,74 (céu azul, poças ainda refletem) | `cidade_4_secando_1min.png` |
| Limpo +2,5 min | umidade 0, poças 0,44 (rua seca, restos de poça) | `cidade_5_secando_2min30.png` |
| Limpo +5,5 min | tudo seco | `cidade_6_seca_5min30.png` |
Folhas: `folha_cidade_tempestade.png`, `folha_raio_secagem.png`. Relâmpagos 9, raios visíveis 7, trovões 9.

### F3 — bandeiras: FEITO e testado no PIE
- Aplicado no mapa de 2 km: 2 caixas-bandeira do distrito (Guilda/Distrito dos Ferreiros) e os 2 estandartes de rua do
  Bairro da Muralha; os 4 estandartes dos interiores continuam parados.
- Bandeira de parede: balança AO LONGO da parede (a 1ª versão balançava para fora do plano e entrava até ~38 cm na
  parede). Estandarte solto: para fora do plano, empurrado pelo vento, mastro parado.
- Medido (mesma câmera, 3 fotos seguidas): limpo 0,1–0,3 % dos pixels mudam; tempestade 0,5–1,4 % na caixa e o
  estandarte troca de forma a cada foto (diagonal → curvo → vertical). Fotos: `folha_bandeiras2.png`,
  `folha_estandarte45.png`. Teste: `Tools/Testes/foto_bandeira.py <caixa|estandarte> <png> [dist] [45]`.
- Cuidado achado: `StaticMeshComponent.set_material` pelo Python NÃO marca o ator do World Partition como modificado
  (o save pulava e o PIE carregava o antigo); usar `actor.modify()` + `set_editor_property('override_materials', …)`.

### Pendências desta área
- Presets em Data Asset, clima no save, pesos por região; benchmark dos 4 climas que faltam (agora com raio, poças e
  bandeiras) — a medir; bandeiras e chão molhado no mapa de 8 km quando as cidades existirem nele.
- Velmora/ruínas usam os mesmos mestres (M_GLTF_EZ/M_EZCor) e já molham; não fotografados.

### Materiais com a chave Tecido (referência)
- `Tools/Clima/clima_bandeiras.py materiais|aplicar|desfazer`: chave estática `Tecido` (desligada = sem WPO, o vértice
  continua 148 instr.) no `M_EZCor` e no `M_GLTF_EZ`; `MI_EZCor_Tecido` (caixas-bandeira, 208 instr. de vértice) e
  `MI_estandarte_rubro_vento` (tecido 1,33–3,05 m, mastro parado). C++: `FEZCityBox::bCloth` + `AEZCityBlock::ClothMaterial`.
