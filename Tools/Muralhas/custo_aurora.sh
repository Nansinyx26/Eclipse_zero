#!/bin/bash
# CUSTO das muralhas de Aurora (PIE rodando no L_Eclipse_Mundo). O herói fica no sul da praça olhando para o
# nordeste (muro norte, muro leste com os 2 portões e o bairro ao fundo na tela). Mede o quadro 12 s com o
# CsvProfiler e resume pelo Tools/Testes/resumir_bench.py.
#   bash Tools/Muralhas/custo_aurora.sh <rotulo> [alternar]
# Sem 'alternar': uma medida do estado atual (use 'antes' com as caixas antigas).
# Com 'alternar': kit visível → kit escondido → kit visível (o kit escondido = Aurora sem muralha nenhuma).
# Antes de rodar: Tools/Testes/fps_fundo.py livre (o editor em segundo plano limita a 3 fps); depois: restaurar.
cd "$(dirname "$0")/../.." || exit 1
export MSYS_NO_PATHCONV=1
R="python -I Tools/UnrealRemote/ez_remote.py"
ROT=${1:-medida}; ALT=${2:-}
c() { python -c "print(round($1, 2))"; }
PX=120; PY=-260; W=49.4
$R Tools/Testes/ir_para.py $(c "($PX + $W * 0.3) * 100") $(c "($PY + $W * 0.85) * 100") -45 -5 >/dev/null; sleep 6
$R Tools/Testes/ir_para.py soltar >/dev/null; sleep 15
mede() {
  sleep 6
  $R Tools/Testes/perfil_quadro.py iniciar >/dev/null; sleep 12; $R Tools/Testes/perfil_quadro.py parar >/dev/null; sleep 4
  novo=$(ls -t Saved/Profiling/CSV/*.csv 2>/dev/null | head -1)
  echo "$ROT [$1]: $(python -I Tools/Testes/resumir_bench.py "$novo" 300 2>&1 | grep -E "^(FrameTime|GameThread|GPUTime)" | tr '\n' ' ')"
}
if [ "$ALT" = "alternar" ]; then
  for v in sim nao sim; do
    $R Tools/Muralhas/visibilidade_aurora.py $v >/dev/null
    mede "kit $v"
  done
  $R Tools/Muralhas/visibilidade_aurora.py sim >/dev/null
else
  mede "atual"
fi
