#!/bin/bash
# Filma o gesto de GUARDAR a espada do Kael no PIE (editor aberto, PIE parado):
#   bash Tools/Testes/filmar_guardar.sh <pasta> [lado: dir|esq|tras|frente]
# Golpe leve, espera o 'guardar' começar, câmera lenta 0,04× e 8 fotos (foto_arma.py), depois uma foto parado.
export MSYS_NO_PATHCONV=1
cd /c/EclipseZero/EclipseZero_Unreal/EclipseZero
R="python -I Tools/UnrealRemote/ez_remote.py"; D=$1; L=${2:-dir}
$R Saved/pie.py iniciar >/dev/null; sleep 35
$R Tools/Testes/hora.py 13 parar >/dev/null; $R Tools/Testes/fps_fundo.py livre >/dev/null; $R Tools/Testes/clima.py Clear 1 >/dev/null
$R Tools/Testes/foto_arma.py mirar ${DIST:-380} $L >/dev/null; $R Tools/Testes/foto_arma.py salvar $D/0_antes.png >/dev/null
$R Tools/Testes/estado_idle.py golpe leve 2>&1 | grep -o '"estado": [0-9], "anim": "[A-Za-z0-9_]*"'
$R Saved/cmd.py slomo 0.25 >/dev/null   # o guardar dura 1,4 s: mais lento antes, para pegar o começo
achou=0
for i in $(seq 1 150); do
  l=$($R Tools/Testes/estado_idle.py 2>&1 | grep -o '"t": [0-9.]*, "estado": [0-9], "anim": "[A-Za-z0-9_]*"')
  if echo "$l" | grep -q guardar; then $R Saved/cmd.py slomo 0.04 >/dev/null; achou=1; echo "guardar: $l"; break; fi
done
[ $achou = 0 ] && echo "NAO ACHOU O GUARDAR"
for n in 1 2 3 4 5 6 7 8; do $R Tools/Testes/foto_arma.py mirar ${DIST:-380} $L >/dev/null; $R Tools/Testes/foto_arma.py salvar $D/guardar_$n.png >/dev/null; done
$R Saved/cmd.py slomo 1 >/dev/null; sleep 5
$R Tools/Testes/estado_idle.py 2>&1 | grep -o '"estado": [0-9], "anim": "[A-Za-z0-9_]*"'
$R Tools/Testes/foto_arma.py mirar ${DIST:-380} $L >/dev/null; $R Tools/Testes/foto_arma.py salvar $D/9_depois.png >/dev/null
echo FIM
