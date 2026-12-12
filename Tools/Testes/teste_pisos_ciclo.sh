#!/bin/bash
# Ciclo de teste dos pisos na L_Demo_Pisos (editor aberto nesse nível, PIE parado):
#   bash Tools/Testes/teste_pisos_ciclo.sh <pasta> [prefixo]
# sol 13 h -> pôr do sol 18,6 h -> noite 22 h (lampiões) -> noite com tempestade -> volta o sol e seca
# (fotos aos 1, 2,5 e 5,5 min). Fotos: Tools/Testes/foto_demo_pisos.py (perto/baixo/geral).
export MSYS_NO_PATHCONV=1
cd /c/EclipseZero/EclipseZero_Unreal/EclipseZero
R="python -I Tools/UnrealRemote/ez_remote.py"; D=$1; P=${2:-c}
f() { $R Tools/Testes/foto_demo_pisos.py $D ${2:-todas} _${P}_$1 2>&1 | grep -o '"clima.*'; }
$R Saved/pie.py iniciar >/dev/null; sleep 35
$R Tools/Testes/fps_fundo.py livre >/dev/null
$R Tools/Testes/clima.py Clear 1 >/dev/null
$R Tools/Testes/hora.py 13 parar >/dev/null; sleep 10; echo "sol $(f 1sol)"
$R Tools/Testes/hora.py 18.6 parar >/dev/null; sleep 8; echo "por $(f 2por perto)"
$R Tools/Testes/hora.py 22 parar >/dev/null; sleep 8; echo "noite $(f 3noite perto)"
$R Tools/Testes/clima.py Thunderstorm 10 >/dev/null; sleep 80; echo "noite_chuva $(f 4noitechuva todas)"
$R Tools/Testes/hora.py 13 parar >/dev/null; $R Tools/Testes/clima.py Clear 20 >/dev/null
sleep 60; echo "seca1 $(f 5seca1min perto)"
sleep 90; echo "seca2 $(f 6seca2min30 perto)"
sleep 180; echo "seca3 $(f 7seca5min30 perto)"
echo FIM
