#!/bin/bash
# Fotos das MURALHAS DE AURORA (antes/depois da troca pelo kit; PIE rodando no L_Eclipse_Mundo), pela SceneCapture
# 'Teste_Camera' (sem HUD). Manhã (9 h: o sol bate nas faces −Y/norte) e tarde (17 h: faces +Y/sul), céu limpo.
#   bash Tools/Muralhas/fotos_aurora.sh <prefixo: antes|depois> <z_plataforma_m>
# Saída: Saved/Screenshots/Muralhas/Aurora/<prefixo>_<hora>_<vista>.png
# Convenção (Tools/Mundo/construir_cidade.py): −Y = norte, +X = leste. Praça: origem (120, −260) m, lado 49,4 m;
# bairro: origem (179,4; −302,1) m, lado 46,1 m.
cd "$(dirname "$0")/../.." || exit 1
export MSYS_NO_PATHCONV=1
R="python -I Tools/UnrealRemote/ez_remote.py"
P=${1:-antes}; Z=${2:-0}
OUT="C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Saved/Screenshots/Muralhas/Aurora"
mkdir -p "$OUT"
c() { python -c "print(round($1, 2))"; }
PX=120; PY=-260; W=49.4; BX=179.4; BY=-302.1; WB=46.1
# o herói no meio da praça (o World Partition carrega as células em volta)
$R Tools/Testes/ir_para.py $(c "($PX + $W / 2) * 100") $(c "($PY + $W / 2) * 100") 0 0 >/dev/null; sleep 8
$R Tools/Testes/ir_para.py soltar >/dev/null; sleep 4
# vista:câmera x:y:altura:alvo x:y:z absoluto:fov
VISTAS="praca_norte_fora:$(c "$PX+$W/2"):$(c "$PY-24"):1.7:$(c "$PX+$W/2"):$PY:$(c "$Z+5"):75
praca_leste_portao:$(c "$PX+$W+16"):$(c "$PY+27.2"):1.7:$(c "$PX+$W+1"):$(c "$PY+27.2"):$(c "$Z+4.5"):70
praca_passagem_dentro:$(c "$PX+$W-13"):$(c "$PY+13"):1.7:$(c "$PX+$W"):$(c "$PY+8.4"):$(c "$Z+4"):70
praca_dentro_noroeste:$(c "$PX+$W*0.72"):$(c "$PY+$W*0.78"):1.7:$(c "$PX+$W*0.15"):$(c "$PY+$W*0.08"):$(c "$Z+6"):75
praca_sul_aberto:$(c "$PX+$W/2"):$(c "$PY+$W+26"):3:$(c "$PX+$W/2"):$(c "$PY+$W/2"):$(c "$Z+4"):75
bairro_norte_fora:$(c "$BX+$WB/2"):$(c "$BY-24"):1.7:$(c "$BX+$WB/2"):$BY:$(c "$Z+5"):75
bairro_leste_fora:$(c "$BX+$WB+24"):$(c "$BY+$WB/2"):1.7:$(c "$BX+$WB"):$(c "$BY+$WB/2"):$(c "$Z+5"):75
aerea:$(c "$PX+$W+70"):$(c "$PY+$W+55"):45:$(c "$PX+$W/2+18"):$(c "$PY+$W/4"):$(c "$Z+2"):70"
for COND in "manha:9" "tarde:17"; do
  IFS=: read -r NOME HORA <<< "$COND"
  $R Tools/Testes/hora.py $HORA parar >/dev/null; $R Tools/Testes/clima.py Clear 1 >/dev/null; sleep 5
  while IFS=: read -r V CX CY CH TX TY TZ FOV; do
    $R Tools/Testes/foto_ponto.py mirar $CX $CY $CH $TX $TY $TZ $FOV 1920 1080 >/dev/null; sleep 1.5
    $R Tools/Testes/foto_ponto.py salvar "$OUT/${P}_${NOME}_${V}.png" | grep -o '"arquivo": "[^"]*"'
  done <<< "$VISTAS"
done
$R Tools/Testes/hora.py 15 parar >/dev/null
