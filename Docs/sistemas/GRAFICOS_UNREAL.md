# Gráficos (Unreal 5.8.4)

## Perfis
| Perfil | Escalabilidade | O que muda (Config/DefaultScalability.ini) |
|---|---|---|
| Low | 0 | Sem Lumen (céu + AO de tela), sombras CSM 1 cascata/1024, sem névoa volumétrica, vegetação 25% |
| Medium | 1 | Sem Lumen, CSM 2 cascatas/2048, sem névoa volumétrica |
| High | 2 | Lumen software, Virtual Shadow Maps (viés 0,5), névoa volumétrica 16 px |
| Epic | 3 | Lumen software, VSM viés −0,5, névoa 8 px — **padrão no Windows (RTX 5070 12 GB, 1440p)** |
| Ultra | 4 | Lumen com ray tracing de hardware, VSM viés −1,5, distância de visão 1,4×, névoa 4 px, grama 125% |
| Mobile Low/Medium/High | Android_Low/Mid/High (Config/DefaultDeviceProfiles.ini) | renderizador mobile, sem Lumen/Nanite, resolução 70/85/100%, cabelo só em cards |

- Menu principal → **GRÁFICOS** alterna os perfis e aplica na hora (UGameUserSettings, salvo).
- Só CVars marcadas como de escalabilidade podem ir no `DefaultScalability.ini`: `r.DynamicGlobalIlluminationMethod` e
  `r.ReflectionMethod` disparavam um *ensure* ao abrir o editor (corrigido).

## Pós-processo do mundo (`Tools/Mundo/pos_processo.py` → `EZ_PosProcesso` em L_Eclipse_Mundo)
- Exposição automática livre com compensação −0,4 (uma faixa fixa EV100 8–13 deixou tudo preto: o sol do template não é físico).
- Motion blur 0,15 / máx. 2% (padrão 0,5 / 5% borrava a espada nos golpes), contraste e saturação 1,05–1,06, vinheta 0,25.

## Rastros e borrões em volta do personagem (gravação do usuário)
- Medido (`Tools/Testes/perfil_quadro.py`, CsvProfile): quadro **333 ms (3 fps)** com game thread 22 ms e GPU 15 ms →
  o jogo dá ~45 fps; os 3 fps vêm do editor fora de foco (janela minimizada/coberta). Com quadros de 333 ms o motion
  blur e o histórico do TSR espalham o personagem e a espada.
- Testes isolados (`Tools/Testes/teste_rastros.py`: TSR+blur, sem blur, TAA, sem temporal) nas capturas do viewport:
  não reproduziram rastro com o herói parado/correndo. Ajuste aplicado: motion blur reduzido (acima). TSR mantido.
- `bThrottleCPUWhenNotForeground=False` em `Saved/Config/WindowsEditor/EditorSettings.ini` (preferência do editor), mas
  o PIE continuou a 3 fps fora de foco: para testar desempenho/rastros, jogar com a janela do editor em foco.

## Pendente
- Materiais de terreno por bioma (hoje um só, rosado/esverdeado), água (plugin Water ainda desligado), Nanite nas
  estruturas, HLOD, medição em build empacotada.
