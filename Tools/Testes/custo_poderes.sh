#!/bin/bash
# Custo dos PODERES DO KAEL (PIE já rodando no L_Eclipse_Mundo): GPU parado sem poderes x disparando Corte, Lâmina e
# Explosão a cada 0,35 s (pior caso), no mesmo ponto e direção. CSV do CsvProfiler, resumo pelo resumir_bench.py.
#   bash Tools/Testes/custo_poderes.sh [x_cm y_cm yaw]      (padrão: praça de Aurora olhando para o campo)
export MSYS_NO_PATHCONV=1
cd /c/EclipseZero/EclipseZero_Unreal/EclipseZero
R="python -I Tools/UnrealRemote/ez_remote.py"
X=${1:-21700}; Y=${2:--26000}; YAW=${3:-60}
$R Tools/Testes/ir_para.py $X $Y $YAW -10 >/dev/null; sleep 6; $R Tools/Testes/ir_para.py soltar >/dev/null; sleep 15
for v in sem com sem; do
  if [ "$v" = com ]; then $R Tools/Testes/custo_poderes.py iniciar >/dev/null; sleep 2; fi
  $R Tools/Testes/perfil_quadro.py iniciar >/dev/null; sleep 12; $R Tools/Testes/perfil_quadro.py parar >/dev/null; sleep 4
  if [ "$v" = com ]; then echo "disparos: $($R Tools/Testes/custo_poderes.py parar | grep -o '"disparos": [0-9]*')"; sleep 3; fi
  novo=$(ls -t Saved/Profiling/CSV/*.csv 2>/dev/null | head -1)
  echo "poderes=$v: $(python -I Tools/Testes/resumir_bench.py "$novo" 300 2>&1 | tail -3 | tr '\n' ' ')"
done
