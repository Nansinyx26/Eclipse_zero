# Clima dinâmico — Eclipse Zero (T-070, pedido P-23)

Estado em 2026-11-27: **funcionando e testado no jogo**: céu, nuvens, luz, neblina, chuva, tempestade com
relâmpagos, neve, poeira, vento, terreno molhado/poças/neve, regiões por bioma, abrigo em interiores, níveis de
qualidade, comandos. Faltam: vegetação e construções lendo a MPC, som do trovão, Data Asset, save (ver §6).

## 1. Arquitetura
- `UEZWeatherSubsystem` (`Source/EclipseZero/WorldSystem/EZWeatherSubsystem.*`), um por mundo de jogo (PIE e jogo).
- 14 estados (`EEZWeather`): Clear, PartlyCloudy, Cloudy, Overcast, LightFog, DenseFog, LightRain, ModerateRain,
  HeavyRain, Storm, Thunderstorm, LightSnow, Blizzard, Duststorm. Cada um é um `FEZWeatherState` (nuvens, luz,
  neblina, chuva, neve, poeira, vento, rajadas, relâmpagos). `GetPreset`/`SetPreset` para ajuste.
- Transição: mistura do estado de partida com o alvo por curva suave (smoothstep); duração por chamada.
- Ciclo automático (padrão ligado): troca a cada 90–240 s por transições naturais (limpo → parcialmente nublado →
  nublado → chuva → tempestade… / neve leve ↔ nevasca / neblina densa → leve → limpo), filtrado por
  `SetAllowedWeathers` (perfil da região).
- **Não cria segundo ciclo de dia/noite**: o sol continua girando pelo `UEZWorldClockSubsystem`; o clima só
  multiplica a intensidade da luz original do mapa.

## 2. O que cada estado muda
| Alvo | Como |
|---|---|
| Nuvens | MID no `VolumetricCloud` do mapa (`m_SimpleVolumetricCloud`): `Cloud_GlobalCoverage` = −0,45…0,35, `Cloud_GlobalDensity` = 0,004…0,03 (padrão do material: −0,2 / 0,008), `StormClouds` |
| Sol / céu | intensidade da luz direcional e do Sky Light (captura em tempo real) × multiplicador do estado |
| Neblina | densidade da Exponential Height Fog × multiplicador; volumétrica (só qualidade Alto/Ultra) em neblina densa, chuva forte, nevasca, poeira; a cor acinzenta com a densidade (cinza-claro na neblina/neve, chumbo na tempestade, amarelo na poeira) e volta à original no tempo limpo |
| Vento | `UEZWindSubsystem::SetBaseWind/SetGusts` (Megaplants com Dynamic Wind) |
| Chuva | `P_RainStorm` (Soul: City, Epic, grátis) em até 4 emissores presos à câmera (fraca 1, moderada 2–3, forte 4), inclinada pelo vento; respingos `P_RainGroundSplash` no chão sob a câmera; som `Rain_Heavy_Ext_Cue` (abafado em interiores) |
| Neve | `P_Snow` (Particles Wind Control System, grátis) preso à câmera |
| Relâmpagos | só em tempestade elétrica: clarão (céu ×4, sol +60 %) de 0,25 s que volta suave, intervalo aleatório 6–18 s |
| Superfícies | `Wetness` sobe com a chuva (~40 s) e seca (~2 min); `SnowCover` acumula (~90 s) e derrete; escritos na `MPC_Weather` |
| Terreno | `M_Terreno_8k` (nós Custom de `Tools/Clima/clima_terreno.py`): molhado escurece a cor e dá brilho (menos nas encostas); poças (PuddleAmount = umidade acima de 0,5) nas partes baixas e planas, quase espelho; neve por cima nas faces para cima, pouca nas encostas, com variação |
| Regiões | `AEZWeatherRegion` (uma por região do layout): vale a mais próxima (distância ÷ raio); só sorteia os climas do perfil; ao entrar, troca em 40 s se o clima atual não existe ali (ou 60 % de chance de ir ao típico) |
| Interiores | `AEZAmbientZone::IsPlayerSheltered`: sem chuva/neve/raio dentro (Metrópole subterrânea já usa) |

`/Game/EclipseZero/Clima/MPC_Weather` (`Tools/Clima/criar_mpc_clima.py`): RainIntensity, Wetness, PuddleAmount,
SnowAmount, WindIntensity, DustIntensity, FogIntensity, CloudCoverage.

## 3. Comandos de teste (só fora da versão final, `!UE_BUILD_SHIPPING`)
`weather.clear`, `weather.partly_cloudy`, `weather.cloudy`, `weather.overcast`, `weather.fog`, `weather.dense_fog`,
`weather.light_rain`, `weather.rain`, `weather.heavy_rain`, `weather.storm`, `weather.thunderstorm`,
`weather.snow`, `weather.blizzard`, `weather.duststorm` — todos aceitam `[segundos de transição]` e desligam o
automático. `weather.set <Estado> [s]`, `weather.auto 0|1`, `weather.quality 0..3|-1` (Baixo 1 emissor; Médio 2 +
respingos; Alto 3 + neblina volumétrica; Ultra 4; −1 segue o Scalability de efeitos). Python: `Tools/Testes/clima.py [Estado] [s]`.

## 4. Testes no jogo (mapa de 8 km, 13 h; `Docs/Evidencias/Clima/`)
| Teste | Resultado | Evidência |
|---|---|---|
| Limpo / nublado / encoberto | nuvens aumentam e a luz cai aos poucos | `clima2_Clear/Cloudy/Overcast.png` |
| Chuva forte 50 s | 4 emissores, umidade 1,0, chão escuro e brilhante com poças, céu cinza de dia | `terreno_seco.png` × `clima3_HeavyRain.png` |
| Tempestade elétrica | 2 relâmpagos em 20 s, céu cinza-chumbo (antes azul-noite) | `clima3_Thunderstorm.png` |
| Nevasca 100 s / neve leve | neve no chão 0 → 1, terreno coberto | `terreno_neve.png`, `clima3_LightSnow.png` |
| Poeira / neblina densa | céu amarelado / horizonte some | `clima3_Duststorm.png`, `clima3_DenseFog.png` |
| Regiões | Carmesin = campo; Asterion = neve (7 climas); Seraph = deserto: Overcast → Clear em 40 s | log `Clima: região …` |
| Qualidade | nível 0 = 1 emissor; −1 (Épico) = 4 | `Tools/Testes/clima.py` |
| Transição automática | PartlyCloudy → Cloudy em 34 s sozinho | log |
| Tempo de quadro (PIE) | limpo e tempestade iguais (33,8 ms; editor limitado a ~30 fps) | benchmark real pendente |

Problemas achados e resolvidos: escala das nuvens (densidade 60× acima do padrão); neblina do mapa com cor preta
escurecendo o mau tempo (BUGS_E_SOLUCOES.md); encostas molhadas com brilho de plástico (aspereza 0,42 e menos nas
encostas).

## 5. Como adicionar um clima ou região
- Novo estado: valor no `EEZWeather`, linha em `FillDefaultPresets`, comando em `EZ_CMD_CLIMA`, arestas no grafo de
  `ChooseNextAutomatic`.
- Novo perfil: `AEZWeatherRegion::GetProfile`. Região manual: colocar um `AEZWeatherRegion` (raio, perfil ou lista
  própria de climas). Mapa de 20 km: `python -I Tools/UnrealRemote/ez_remote.py Tools/Clima/regioes_clima.py mundo=20k`.
- Terreno: `Tools/Clima/clima_terreno.py` (idempotente; `desfazer` volta às ligações originais). Se o material for
  refeito por `material_terreno.py`, rodar depois `grama_terreno.py` e `clima_terreno.py`.

## 6. Pendências (não simuladas como prontas)
- Vegetação (Megaplants, grama) e construções lendo a `MPC_Weather` (folhas molhadas, neve nas copas e telhados).
- Som do trovão com atraso e do vento forte/nevasca (falta o áudio, T-090).
- Presets em Data Asset; clima salvo no save; pesos de probabilidade por região.
- Benchmark fora do editor (`-game`, 1440p) em chuva forte e nevasca.
- Regiões no mapa de 20 km (quando o mapa existir).
- Chuva é Cascade (Soul: City), não Niagara; intensidade pelo número de emissores.
