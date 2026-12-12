#!/bin/bash
# Foto de um poder do Kael no PIE com a HUD: câmera lenta + 'Shot showui', repetindo até a foto ser da janela do
# jogo (às vezes o pedido cai no viewport do editor: foto sem HUD, com grade). Uso: bash Tools/Testes/foto_poder.sh <1-4> <slomo> <espera_s> <saida.png>
cd "$(dirname "$0")/../.." || exit 1
export MSYS_NO_PATHCONV=1
R="python -I Tools/UnrealRemote/ez_remote.py"
DIR=Saved/Screenshots/WindowsEditor
$R Tools/Testes/foto_poder.py "$1" "$2" | grep FOTO_PODER
sleep "$3"
ok=""
for t in 1 2 3 4 5; do
  antes=$(ls -t $DIR/ScreenShot*.png 2>/dev/null | head -1)
  $R Tools/Testes/foto_tela.py >/dev/null
  sleep 1.5
  novo=$(ls -t $DIR/ScreenShot*.png | head -1)
  [ "$novo" = "$antes" ] && continue
  larg=$(python -c "from PIL import Image; print(Image.open('$novo').size[0])")
  if [ "$larg" -ge 3800 ]; then ok="$novo"; break; fi
done
$R Tools/Testes/foto_poder.py fim | grep FOTO_PODER
if [ -n "$ok" ]; then
  python -c "from PIL import Image; Image.open('$ok').crop((12,400,3050,1905)).save('$4')"
  echo "FOTO_OK $4 (tentativa $t)"
else
  echo "FOTO_FALHOU"
fi
