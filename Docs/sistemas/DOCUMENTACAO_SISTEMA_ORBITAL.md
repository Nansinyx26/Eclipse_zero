# Sistema orbital dinâmico (planetas, luas e luz celeste)

Pedido: prompt "SISTEMA ORBITAL DINÂMICO DO ECLIPSE ZERO" (2026-12-05). Referência: Doc 02 §5–6 ("planeta + luas",
`BP_EZ_CelestialSystem/Body/OrbitController`) e [COMPARACAO_DOCUMENTACAO_PC.md](COMPARACAO_DOCUMENTACAO_PC.md) §3.
UE 5.8.4 (sem migração). Estado: **protótipo (1 planeta + 1 lua) em construção** — ver "Estado e testes" no fim.

## 1. Auditoria (antes de mexer)
| O que | Onde | Resultado |
|---|---|---|
| Corpos celestes no jogo web | `game_ruinas_de_carmesin` | nenhum planeta, lua ou lore celeste |
| Corpos celestes na Unreal | `L_Eclipse_Mundo` (`Tools/Celeste/auditar_ceu.py`) | **nenhum**; GoodSkyV3 está no projeto mas **não** está no mapa |
| Sol | 1 `DirectionalLight` móvel, 2,7 lx, `AtmosphereSunLight` índice 0, sombra ligada | girado pelo `UEZWorldClockSubsystem` (0–24 h, dia = 600 s) |
| Céu | `SkyAtmosphere` (raio 6360 km, 60 km de altura), `SkyLight` com captura em tempo real | |
| Neblina | `ExponentialHeightFog` densidade 0,157, queda 0,2, volumétrica ligada, sem corte | o clima multiplica a densidade |
| Nuvens | `VolumetricCloud` 5–15 km de altitude, traçado até 50 km | o clima mexe na cobertura (MID) |

Nada foi substituído: o céu atual continua igual; o sistema orbital só acrescenta corpos e uma luz noturna.

## 2. Arquitetura
Um único ator C++ por nível, configurado por um único Data Asset (nada de um sistema por planeta):

| Prompt | Implementação real |
|---|---|
| `BP_EZ_OrbitalSystem` | `AEZCelestialSystem` (`Source/EclipseZero/WorldSystem/EZCelestialSystem.h/.cpp`), `Blueprintable` |
| `BP_EZ_CelestialBody/Planet/Moon` | entradas `FEZCelestialBodyDef` (tipo `EEZCelestialKind`: Rochoso, Oceânico, Gasoso, Luminoso, Lua) |
| `BP_EZ_Star` | o sol que já existe (luz direcional do relógio do mundo); não há segunda estrela |
| `DA_EZ_OrbitalConfiguration` | `UEZOrbitalConfig` (`EZOrbitalConfig.h`), asset em `/Game/EclipseZero/Celeste/` |

**Espaço celeste local.** Os corpos são componentes filhos de `SkyRoot`, que acompanha a câmera (grupo de tick
PostUpdateWork; no editor, a câmera do viewport). Ficam a 60–300 km em escala artística, sem paralaxe ao andar e sem
coordenadas enormes no mundo de gameplay. O centro orbital é um ponto do céu (azimute, elevação e distância no DA).

**Órbitas de Kepler.** M = 2π·t/período + anomalia inicial → equação de Kepler por Newton → anomalia verdadeira →
r = a(1 − e·cos E); plano orbital = Rz(nó)·Rx(inclinação)·Rz(periastro). Planetas: semieixo em km em volta do centro
orbital. Luas: semieixo em **raios do pai**, no plano do equador do pai (cada lua tem inclinação, nó e período próprios).
Rotação própria em volta do eixo inclinado (`AxialTiltDeg`); anéis no equador. O tempo do céu anda com o relógio do
mundo (delta da hora, com a volta do dia) vezes `TimeScale`; `OrbitUpdateHz` (30) limita o recálculo.

**Componentes por corpo** (transitórios, recriados ao montar): superfície (opaca, iluminada pelo sol real),
casca da atmosfera (translúcida aditiva), anel (translúcido). Todos sem sombra, sem colisão, sem GI dinâmica, sem
campo de distância, fora do ray tracing, sem oclusão e sem corte por distância.

## 3. Luz
- **Dia:** o sol real ilumina os corpos (Default Lit): terminador verdadeiro e a atmosfera do mundo por cima (o planeta
  fica mais pálido de dia, como a Lua). Sem point light por planeta.
- **Noite:** `Noite` = 1 − smoothstep(−6°, 4°, elevação do sol). O material acende de leve o lado virado para o sol
  (emissivo = cor × N·S × Noite × BrilhoNoturno × IntensidadeNoite × Visibilidade): fases corretas, sem virar lâmpada.
- **Luz noturna:** uma única luz direcional do ator, vinda do corpo marcado `bLightsTheNight`
  (intensidade = NightLightIntensity × Noite × Visibilidade × elevação × (0,35 + 0,65 × fração iluminada)); apagada
  quando ≈ 0. Por padrão não espalha na atmosfera (`bNightLightInAtmosphere`), para o céu noturno não clarear.

## 4. Clima
Visibilidade = 1 → `MinVisibility` conforme a cobertura de nuvens (máx. de `CloudCoverage` e `StormClouds`) entre
`WeatherHideStart` (0,55) e `WeatherHideFull` (0,95), suavizada em `VisibilityBlendSeconds` (8 s). A superfície some por
pontilhado (Masked + DitherTemporalAA), o halo e a luz noturna também. As nuvens volumétricas do mundo (5–15 km) cobrem
os corpos antes disso, e as cascas translúcidas usam "Apply Cloud Fogging".

## 5. Assets
| Asset | Origem |
|---|---|
| `Texturas/T_EZ_Planeta01_Albedo` (A = oceano), `_Normal`, `_Nuvens`; `T_EZ_Lua01_Albedo`, `_Normal` | `Tools/Celeste/gerar_texturas.py` → `SourceArt/Celeste/*.png` (2048×1024, ruído 3D na esfera, sem costura); no jogo máx. 1024 (decisão: cenário 1024) |
| `Malhas/SM_EZ_Celeste_Esfera` (128×64, 16 k tri), `SM_EZ_Celeste_EsferaAlta` (256×128, 65 k tri), `SM_EZ_Celeste_Anel` | `Tools/Celeste/gerar_malhas_blender.py` (Blender 5.2) → `SourceArt/Celeste/*.fbx`; raio 100 cm, polos no Z, UV equirretangular |
| `Materiais/M_EZ_Celeste_Superficie`, `M_EZ_Celeste_Atmosfera`, `M_EZ_Celeste_Anel` + MIs | `Tools/Celeste/criar_assets.py base` |
| `DA_EZ_OrbitalConfiguration` | `Tools/Celeste/criar_assets.py da` (depois de compilar) |

Parâmetros escritos pelo C++ nos materiais: `Noite`, `Visibilidade`, `BrilhoNoturno`, `DirecaoSol`, `RaioInterno`.
Prévia para aprovação: `SourceArt/Celeste/Previa_Planeta01_Lua01.png`. **Paleta e nomes são provisórios** (o universo
não tem planetas oficiais); nada de lore inventada.

## 6. Protótipo (DA)
| Corpo | Tipo | Órbita | Tamanho | Eixo / rotação | Extras |
|---|---|---|---|---|---|
| Planeta01 | Oceânico | a = 10 km em volta do centro (az 140°, el 30°, 160 km), e 0,05, i 8°, 480 h | raio 18 km (~12,8° no céu) | 23° / 30 h | atmosfera, nuvens, ilumina a noite, malha alta |
| Lua01 | Lua | 3 raios do pai, e 0,04, i 12°, nó 40°, 36 h, início 120° | raio 3,5 km | 5° / 36 h | crateras, mares escuros |

## 7. Comandos (fora do Shipping)
`ez.celeste.velocidade <x>` · `ez.celeste.horas <h>` · `ez.celeste.info` · `ez.celeste.teste [horas=240] [passo=0.05]`
(elevação mínima vs `MinElevationDeg`, maior salto por passo, encontros entre corpos, NaN). Clima: `weather.storm`,
`weather.clear` etc. No editor: `EditorSkyHours`, `EditorHoursPerSecond` e o botão **Rebuild**.

## 8. Estado e testes (prompt §13)
| # | Teste | Estado |
|---|---|---|
| 1 | Todos os planetas aparecem | **OK (2026-12-06)**: 6 astros de dia e de noite no `L_Eclipse_Mundo` (foto `Saved/Screenshots/Celeste/ceu_6_astros_dia_noite_2026-12-06.png`) |
| 2 | Órbitas funcionam | pendente |
| 3 | Velocidades diferentes | pendente |
| 4 | Luas acompanham os planetas | pendente |
| 5 | Rotação própria | pendente |
| 6 | Sistema estável | **OK**: 1000 h simuladas no jogo, elevação mínima 13,8°, sem encontros nem NaN |
| 7 | Dia e noite | pendente |
| 8 | Brilho à noite | pendente |
| 9 | Qualidade das atmosferas | pendente |
| 10 | Sem saltos de posição | pendente (`ez.celeste.teste`) |
| 11 | Sem atravessar o terreno | pendente (`ez.celeste.teste`: elevação mínima) |
| 12 | Sem queda de desempenho | pendente (stat unit / `Tools/Testes/perfil_quadro.py`) |

## 9. Problemas e soluções
- O `-P` do Blender não gerou nada: o caminho `Blender 4.5` desta máquina não tem executável; usar `Blender 5.2`.
- `numpy` está no site-packages do usuário: rodar `gerar_texturas.py` com `python` (sem `-I`).
- Classe nova não entra por Live Coding: compilar com o editor fechado (o UHT já validou os cabeçalhos).

## 10. Seis astros e visual (2026-12-06)
- `Tools/Celeste/criar_assets.py astros`: texturas `SourceArt/Celeste/T_EZ_Planeta02..04_*`, `T_EZ_Lua02_*` (gerador
  `gerar_texturas_astros.py`), MIs Planeta02 (gelo), Planeta03 (lava, parâmetro `Emissivo`), Planeta04 (gigante gasoso,
  nuvens), Lua02 (lua do Planeta04) e atmosferas; a DA ganhou os 4 corpos (backup antes). Visual = imagem de referência
  do usuário; **sem nomes nem história** (não são oficiais).
- `criar_assets.py sol`: o DirectionalLight do sol ganhou `ForwardShadingPriority 1` (aviso de duas luzes direcionais).
- Material de superfície: `BrilhoDia`, `Emissivo`/`CorEmissiva`/`BrilhoEmissivo`, `LuzAmbiente` (AO = 0 tira a luz de
  céu indireta). Halo: `IntensidadeDia` 0,15 e `IntensidadeNoite` 0,5, só do lado iluminado.
- Achados: o que "lava" os astros de dia é a **perspectiva aérea do SkyAtmosphere** (com escala 0 ficam vivos);
  `bIsSky` não serve (exige Unlit e, com qualquer material Is Sky na cena, o SkyAtmosphere deixa de desenhar o céu).
  Depois de recompilar material, reiniciar o PIE (o PIE aberto logo em seguida usa shaders velhos).
- Receita de teste: `weather.clear`, `ez.IrPara 12889 -19420 160` (campo aberto), `Tools/Celeste/testar_celeste.py
  horas 0` (posição de projeto) logo antes da foto, `HighResShot 1` (só o viewport do jogo).
- **Pendentes:** brilho das rachaduras da lava não aparece (provável textura emissiva sRGB; testar `srgb False`);
  decisão de arte do usuário sobre o dia pálido (manter realista ou reduzir a perspectiva aérea do mundo, que também
  tira a névoa de distância); céu noturno sem estrelas.
