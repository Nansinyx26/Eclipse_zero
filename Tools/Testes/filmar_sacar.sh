#!/bin/bash
# Filma o gesto de SACAR a espada do Kael no PIE apertando o golpe leve de verdade (Enhanced Input, apertar.py)
# com a espada nas costas (editor aberto, PIE parado):
#   bash Tools/Testes/filmar_sacar.sh <pasta> [lado: dir|esq|tras|frente]
# Câmera lenta 0,05× antes de apertar, 8 fotos do sacar (foto_arma.py), depois o golpe que sai em seguida.
export MSYS_NO_PATHCONV=1
cd /c/EclipseZero/EclipseZero_Unreal/EclipseZero
R="python -I Tools/UnrealRemote/ez_remote.py"; D=$1; L=${2:-dir}
$R Saved/pie.py iniciar >/dev/null; sleep 35
$R Tools/Testes/hora.py 13 parar >/dev/null; $R Tools/Testes/fps_fundo.py livre >/dev/null; $R Tools/Testes/clima.py Clear 1 >/dev/null
$R Tools/Testes/estado_idle.py 2>&1 | grep -o '"estado": [0-9], "anim": "[A-Za-z0-9_]*", "arma_na_mao": [a-z]*'
$R Tools/Testes/foto_arma.py mirar ${DIST:-380} $L >/dev/null; $R Tools/Testes/foto_arma.py salvar $D/0_antes.png >/dev/null
$R Saved/cmd.py slomo ${SLOMO:-0.05} >/dev/null
$R Tools/Testes/apertar.py LightAttack 2>&1 | grep APERTAR
for n in 1 2 3 4 5 6 7 8; do
  $R Tools/Testes/estado_idle.py 2>&1 | grep -o '"t": [0-9.]*, "estado": [0-9], "anim": "[A-Za-z0-9_]*", "arma_na_mao": [a-z]*'
  $R Tools/Testes/foto_arma.py mirar ${DIST:-380} $L >/dev/null; $R Tools/Testes/foto_arma.py salvar $D/sacar_$n.png >/dev/null
done
$R Saved/cmd.py slomo 1 >/dev/null; sleep 1
$R Tools/Testes/estado_idle.py 2>&1 | grep -o '"estado": [0-9], "anim": "[A-Za-z0-9_]*", "arma_na_mao": [a-z]*'
$R Tools/Testes/foto_arma.py mirar ${DIST:-380} $L >/dev/null; $R Tools/Testes/foto_arma.py salvar $D/9_depois.png >/dev/null
echo FIM
