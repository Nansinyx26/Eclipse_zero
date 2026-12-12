# Comparação: Documentação PC (Doc 01 + Doc 02) × estado atual do projeto (2026-11-23)

Referências permanentes: `Documentacao/EclipseZero_Documentacao_Visual_PC.pdf` (Doc 01, 17 p.) e
`Documentacao/EclipseZero_Documentacao_Complementar_02_Blender_Unreal_PC.pdf` (Doc 02, 21 p.). Fase atual: **somente
Windows PC** (Android adiado: os perfis Android que já existem em `Config/DefaultDeviceProfiles.ini` ficam parados,
sem trabalho novo). Legenda: ✅ existe e foi testado · 🟡 parcial · ❌ não existe.

## 0. Infraestrutura e baseline
| Requisito | Estado atual | |
|---|---|---|
| UE 5.8.4, DX12 / SM6 | `DefaultEngine.ini`: DX12, `PCD3D_SM6` | ✅ |
| Lumen, Virtual Shadow Maps | `r.DynamicGlobalIlluminationMethod=1`, `r.Shadow.Virtual.Enable=1` | ✅ (custo não medido) |
| TSR / motion blur comparados | TSR em uso; motion blur 4; o borrão do Kael (Doc 01 §2.2) não foi investigado | ❌ |
| Escalabilidade Low → Ultra própria | `DefaultScalability.ini` sem perfis revisados para PC | ❌ |
| Unreal MCP | servidor configurado mas **recusando conexão**; o trabalho foi feito por Python remoto do editor | 🟡 |
| Blender | instalado (5.2 e 4.5), usado em modo background para rigs | ✅ (pipeline de castelos ainda não) |
| Baseline (backup, capturas, métricas stat unit/GPU) | backup do mundo 2 km; **sem métricas de desempenho**, sem capturas antes/depois padronizadas | ❌ |
| Build Windows Development / Shipping | `BUILD_REPORT.md` antigo; nenhuma build nova validada | ❌ |

## 1. Terreno, montanhas, materiais (Doc 01 §4.1, Doc 02 §7)
| Requisito | Estado atual | |
|---|---|---|
| Mundo pela arte, World Partition | `L_Eclipse_Mundo_8k` (8.128 m, 256 proxies, WP), medidas validadas (`MUNDO_8K.md`: tam = lados lineares) | ✅ |
| Camadas grama/terra/rocha/areia/neve/solo úmido | 6 camadas (Grama, Floresta, Areia, Neve, Rocha, Sombrio); **sem terra/solo úmido/cascalho** | 🟡 |
| Materiais PBR sem repetição | `M_Terreno_8k` com POM e texturas **geradas por script** (não escaneadas); o vídeo mostra areia extensa e repetitiva | 🟡 |
| Rochas, cascalho, raízes, trilhas, elementos de escala | estradas A* no relevo; **sem rochas/detritos espalhados** | ❌ |
| Montanhas com silhueta e neve em altitude | relevo procedural; o vídeo mostra silhuetas arredondadas | 🟡 |

## 2. Vegetação (Doc 01 §4.2, Doc 02 §7.2/§8)
| Requisito | Estado atual | |
|---|---|---|
| Árvores por bioma | `povoar_flora8k.py` (instâncias por célula, inclui amieiros do City Sample) | 🟡 |
| Grama curta/alta, flores, arbustos, samambaias, musgo, raízes | quase nada; Overgrown Factory traz 8 folhagens; Fab: City Sample | ❌ |
| PCG por bioma/altitude/inclinação/água com exclusões | **não usa PCG**; scripts Python com máscaras | ❌ |
| Vento | não configurado | ❌ |

## 3. Água, céu, atmosfera, sistema celeste (Doc 01 §4.3, Doc 02 §5–6)
| Requisito | Estado atual | |
|---|---|---|
| Rios e lagos (Water) | `agua_mundo8k.py` | 🟡 (sem espuma/margens trabalhadas) |
| Cachoeiras com volume, espuma e som | não existem (o relevo tem o penhasco das cachoeiras) | ❌ |
| Sky Atmosphere, Directional, Sky Light, ciclo dia/noite | sim; relógio `EZWorldClockSubsystem` (dia de 10 min) | ✅ |
| Nuvens volumétricas, fog, pós-processo por região | Good SKY no projeto, não aplicado por região | 🟡 |
| **Planeta + luas (BP_EZ_CelestialSystem/Body/OrbitController)** | **não existe** | ❌ |

## 4. Cidades, castelos, megastruturas (Doc 01 §4.4, Doc 02 §4, §8)
| Requisito | Estado atual | |
|---|---|---|
| Cidades seguras com ruas, interiores, NPCs F/M | Aurora + vilas de Velmora só no mapa antigo (2 km); **o 8 km não tem cidades**; 64 NPCs com 6 corpos genéricos, gênero trocado e duplicados (`NPCS_FEMININOS.md`) | 🟡 |
| Cidades perigosas com identidade | não construídas | ❌ |
| **Castelo modular explorável (kit Blender)** | não existe | ❌ |
| Torre/monumento visível no horizonte | não existe | ❌ |
| Cidade cyberpunk subterrânea multinível | não existe (encaixe: Subníveis da Metrópole Tecnológica) | ❌ |
| Cidade abandonada | Overgrown Factory no projeto, não montado | ❌ |
| Pastas `World/…`, `Blender_Work/`, `ASSET_MANIFEST.csv` | manifesto antigo de inventário; sem `Blender_Work/` | 🟡 |

## 5. Kael Veyron (Doc 01 §3.2, §5.6)
| Requisito | Estado atual | |
|---|---|---|
| Pele clara, olhos azuis, cachos pretos com degradê, barba curta | MetaHuman definitivo (Broccoli Fade 2) | ✅ |
| Armadura preta/prateada original, espada original azul | GLB original + espada oficial | ✅ (materiais PBR da armadura não refinados) |
| Mãos e dedos | `kael_rig` só tem `hand_r`, sem dedos: a mão não fecha no cabo | ❌ |
| Validado em close, perfil, gameplay | fotos de estúdio e no jogo | 🟡 (sem vídeo de gameplay) |

## 6. Combate e VFX (Doc 01 §2.2, §5.7)
| Requisito | Estado atual | |
|---|---|---|
| Golpes com animação, combos, esquiva | Paragon (Kwang/Greystone) + criadas; combos testados | ✅ |
| Acerto pela lâmina, tempo alinhado | amostrador da animação a 120 Hz | ✅ |
| **Rastro curvo e translúcido em Niagara** | rastro em **malha procedural** (a "faixa branca" do vídeo era a 1ª versão aditiva; hoje translúcido, mas ainda é malha) | 🟡 |
| Faíscas/partículas no impacto | arco elétrico do Spline VFX no acerto (fraco de dia) | 🟡 |
| Niagara/áudio por Animation Notify | não | ❌ |
| Identidade por classe | só Kael | ❌ |

## 7. HUD e menu (Doc 01 §3.1, §4.5, §5.8)
| Requisito | Estado atual | |
|---|---|---|
| Retrato/nome/nível/vida/energia | ✅ (HUD portada do original) | ✅ |
| Bússola no alto, coordenadas, minimapa circular com horário | radar com N/L/S/O e hora; **sem bússola, sem coordenadas, sem terreno no minimapa** | 🟡 |
| Atalhos laterais (inventário, personagem, habilidades, missões, mapa, configurações) | widgets de inventário/loja/diálogo existem; sem barra lateral | ❌ |
| Rastreador de missões, chat/notificações | mensagens temporárias; sem rastreador/chat | ❌ |
| Barra de habilidades com recarga, XP embaixo, consumíveis | **sistema de poderes não portado**; XP no alto | ❌ |
| Layout por câmera (terceira pessoa / isométrica) | não | ❌ |
| Menu: Novo Jogo, Continuar (só com save), Personagens, Configurações, Créditos, Sair | `L_MenuPrincipal`: Novo Jogo, Continuar, Personagem MetaHuman, Gráficos, Sair; **faltam Créditos** e conferir "Continuar só com save" | 🟡 |
| Validação 1080p/1440p/4K | não | ❌ |

## Ordem proposta (Doc 01 §6 e Doc 02 §11)
1. **Fase 0:** backup, capturas e métricas (stat unit/GPU) do estado atual em 1440p e 1080p; investigar o borrão do
   Kael e a escalabilidade.
2. **Vertical slice:** proposta, o **planalto do norte** do mundo 8 km: Floresta de Velmora + penhasco das cachoeiras +
   Cidade da Aurora. Tem floresta, água e lugar para cachoeira, e a cidade segura já construída. Entram:
   - castelo modular explorável (kit no Blender) e torre no horizonte;
   - planeta e luas;
   - vegetação por PCG;
   - rastro Niagara;
   - Kael.
3. **Validação** antes/depois e métricas; só então **expansão** (cidades, cyberpunk, biomas, NPCs, e o mundo maior).
4. HUD Premium e menu completos; build Windows Development → Shipping.

**Decisão pendente com o usuário:** o pedido de ampliar o mapa para 20 km (com praias nas bordas) conflita com o Doc 02
§9.2 ("não expandir antes de aprovar a primeira região"). O gerador está pronto para isso (`gerar_mundo8k.py`
parametrizável: 63 componentes × 127 quads × 2,5 m = 20.003 m, 8.002² amostras).
