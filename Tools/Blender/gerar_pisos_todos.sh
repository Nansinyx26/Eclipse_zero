#!/bin/bash
# Gera o conjunto de texturas de piso (Tools/Blender/gerar_pisos.py) em 2K; registro em Data/Pisos/gerar_todos.log
#   bash Tools/Blender/gerar_pisos_todos.sh [padrao[:resolucao] ...]   (ex.: lajes:4096)
cd /c/EclipseZero/EclipseZero_Unreal/EclipseZero
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
L=Data/Pisos/gerar_todos.log
P=${@:-paralelepipedo lajes blocos espinha castelo fortaleza terra terra_pedras madeira}
: > $L
for item in $P; do
  p=${item%%:*}; res=2048; [ "$item" != "$p" ] && res=${item##*:}   # padrao[:resolucao]
  "$B" -b -P Tools/Blender/gerar_pisos.py -- $p "C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Pisos" $res 7 2>&1 | grep -F -e "PISOS" -e "Traceback" -e "Error:" -e "line " | cut -c1-260 >> $L
  echo "fim $p" >> $L
done
echo TUDO >> $L
