#!/bin/bash
# Fotos da ÁREA DE COMPARAÇÃO das muralhas (PIE rodando no L_Eclipse_Mundo, área montada por area_comparacao.py):
# perto e longe, de dia, à noite e com chuva, pela SceneCapture 'Teste_Camera' (sem HUD). De manhã o sol bate
# nas faces −Y (norte, a externa da área), à tarde nas +Y (vistas 'interna_*'); ao meio-dia fica quase a pino.
#   bash Tools/Muralhas/fotos_muralha.sh <chao_m> [x_centro_m y_m]
# Saída: Saved/Screenshots/Muralhas/<condicao>_<vista>.png
cd "$(dirname "$0")/../.." || exit 1
export MSYS_NO_PATHCONV=1
R="python -I Tools/UnrealRemote/ez_remote.py"
Z=${1:-3}; X=${2:-200}; Y=${3:--360}
OUT="C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Saved/Screenshots/Muralhas"
mkdir -p "$OUT"
c() { python -c "print(round($1, 2))"; }
# o herói perto da área (o World Partition carrega as células em volta dele)
$R Tools/Testes/ir_para.py $(c "($X - 8) * 100") $(c "($Y - 30) * 100") 90 0 | tail -c 60; sleep 8
$R Tools/Testes/ir_para.py soltar >/dev/null; sleep 4
# vistas: nome  câmera(x y altura)  alvo(x y z_absoluto)  fov
VISTAS="longe:$(c "$X-4"):$(c "$Y-58"):7:$(c "$X-4"):$Y:$(c "$Z+5"):75
atual_perto:$(c "$X-34"):$(c "$Y-9"):1.7:$(c "$X-34"):$Y:$(c "$Z+3"):70
reta_perto:$(c "$X+4"):$(c "$Y-9"):1.7:$(c "$X+4"):$Y:$(c "$Z+3.5"):70
portao_perto:$(c "$X+21.8"):$(c "$Y-12"):1.7:$(c "$X+21.8"):$Y:$(c "$Z+4.5"):70
torre_perto:$(c "$X+13.9"):$(c "$Y-13"):2:$(c "$X+13.9"):$Y:$(c "$Z+7"):70
diagonal:$(c "$X+40"):$(c "$Y-24"):3:$(c "$X+5"):$Y:$(c "$Z+4"):65
interna_longe:$(c "$X-4"):$(c "$Y+58"):7:$(c "$X-4"):$Y:$(c "$Z+5"):75
interna_portao:$(c "$X+21.8"):$(c "$Y+12"):1.7:$(c "$X+21.8"):$Y:$(c "$Z+4.5"):70"
# condição:hora:clima:vistas (o sol bate na face externa de manhã e na interna à tarde; 12 h deixa as duas na sombra)
for COND in "manha:9:Clear:longe atual_perto reta_perto portao_perto torre_perto diagonal"             "tarde:17:Clear:interna_longe interna_portao"             "noite:22:Clear:longe portao_perto reta_perto interna_portao"             "chuva:10:ModerateRain:longe portao_perto reta_perto"; do
  IFS=: read -r NOME HORA CLIMA QUAIS <<< "$COND"
  $R Tools/Testes/hora.py $HORA parar >/dev/null; $R Tools/Testes/clima.py $CLIMA 1 >/dev/null; sleep 5
  while IFS=: read -r V CX CY CH TX TY TZ FOV; do
    case " $QUAIS " in *" $V "*) ;; *) continue;; esac
    $R Tools/Testes/foto_ponto.py mirar $CX $CY $CH $TX $TY $TZ $FOV 1920 1080 >/dev/null; sleep 1.5
    $R Tools/Testes/foto_ponto.py salvar "$OUT/${NOME}_${V}.png" | grep -o '"arquivo": "[^"]*"'
  done <<< "$VISTAS"
done
$R Tools/Testes/clima.py Clear 1 >/dev/null; $R Tools/Testes/hora.py 15 parar >/dev/null
