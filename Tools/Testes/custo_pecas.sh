#!/bin/bash
# Custo das PEÇAS da Metrópole (PIE já rodando no L_Eclipse_Mundo): GPU com e sem as peças visíveis, de pé na rua ao
# sul da Praça Central olhando ao longo do meio-fio (vista com mais peças na tela). CSV do CsvProfiler; resumo pelo
# Tools/Testes/resumir_bench.py.   bash Tools/Testes/custo_pecas.sh [x_cm y_cm yaw]
export MSYS_NO_PATHCONV=1
cd /c/EclipseZero/EclipseZero_Unreal/EclipseZero
R="python -I Tools/UnrealRemote/ez_remote.py"
X=${1:--271700}; Y=${2:-112000}; YAW=${3:-0}
$R Tools/Testes/ir_para.py $X $Y $YAW -10 z=-25000 >/dev/null; sleep 6; $R Tools/Testes/ir_para.py soltar >/dev/null; sleep 20
for v in sim nao sim; do
  $R Tools/Testes/pecas_visiveis.py $v >/dev/null; sleep 6
  $R Tools/Testes/perfil_quadro.py iniciar >/dev/null; sleep 12; $R Tools/Testes/perfil_quadro.py parar >/dev/null; sleep 4
  novo=$(ls -t Saved/Profiling/CSV/*.csv 2>/dev/null | head -1)
  echo "pecas=$v: $(python -I Tools/Testes/resumir_bench.py "$novo" 300 2>&1 | tail -3 | tr '\n' ' ')"
done
$R Tools/Testes/pecas_visiveis.py sim >/dev/null
