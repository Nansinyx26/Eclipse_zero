#!/bin/bash
# Custo dos pisos (PIE já rodando na L_Demo_Pisos, sol): GPU com e sem Nanite Tessellation, câmera do herói olhando
# as faixas. CSV do CsvProfiler em Saved/Profiling/CSV; resumo pelo Tools/Testes/resumir_bench.py.
#   bash Tools/Testes/custo_pisos.sh [x_cm y_cm yaw]   (padrão: olhando as faixas da L_Demo_Pisos)
export MSYS_NO_PATHCONV=1
cd /c/EclipseZero/EclipseZero_Unreal/EclipseZero
R="python -I Tools/UnrealRemote/ez_remote.py"
X=${1:-3600}; Y=${2:--1300}; YAW=${3:-90}
$R Tools/Testes/ir_para.py $X $Y $YAW -20 >/dev/null; sleep 4; $R Tools/Testes/ir_para.py soltar >/dev/null; sleep 4
for t in 1 0; do
  $R Saved/cmd.py r.Nanite.Tessellation $t >/dev/null; sleep 4
  antes=$(ls -t Saved/Profiling/CSV/*.csv 2>/dev/null | head -1)
  $R Tools/Testes/perfil_quadro.py iniciar >/dev/null; sleep 12; $R Tools/Testes/perfil_quadro.py parar >/dev/null; sleep 4
  novo=$(ls -t Saved/Profiling/CSV/*.csv 2>/dev/null | head -1)
  echo "tessellation=$t: $(python -I Tools/Testes/resumir_bench.py "$novo" 300 2>&1 | tail -3 | tr '\n' ' ')"
done
$R Saved/cmd.py r.Nanite.Tessellation 1 >/dev/null
