#!/bin/bash
# CUSTO do kit de muralha na ÁREA DE COMPARAÇÃO (PIE rodando no L_Eclipse_Mundo, área montada por area_comparacao.py).
# O herói fica ao sul da área olhando para o norte (kit + réplica na tela); mede o quadro com tudo visível, só a réplica
# (kit escondido), nada da área e tudo de novo. CSV do CsvProfiler, resumo pelo Tools/Testes/resumir_bench.py.
#   bash Tools/Muralhas/custo_muralha.sh [x_centro_m y_m]
cd "$(dirname "$0")/../.." || exit 1
export MSYS_NO_PATHCONV=1
R="python -I Tools/UnrealRemote/ez_remote.py"
X=${1:-200}; Y=${2:--360}
c() { python -c "print(round($1, 2))"; }
$R Tools/Testes/ir_para.py $(c "($X - 6) * 100") $(c "($Y - 30) * 100") 90 -5 >/dev/null; sleep 6
$R Tools/Testes/ir_para.py soltar >/dev/null; sleep 15
for v in "sim tudo" "nao kit" "nao tudo" "sim tudo"; do
  $R Tools/Muralhas/visibilidade_area.py sim tudo >/dev/null
  [ "$v" != "sim tudo" ] && $R Tools/Muralhas/visibilidade_area.py $v >/dev/null
  sleep 6
  $R Tools/Testes/perfil_quadro.py iniciar >/dev/null; sleep 12; $R Tools/Testes/perfil_quadro.py parar >/dev/null; sleep 4
  novo=$(ls -t Saved/Profiling/CSV/*.csv 2>/dev/null | head -1)
  echo "area=[$v]: $(python -I Tools/Testes/resumir_bench.py "$novo" 300 2>&1 | tail -3 | tr '\n' ' ')"
done
$R Tools/Muralhas/visibilidade_area.py sim tudo >/dev/null
