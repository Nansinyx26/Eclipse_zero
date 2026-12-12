#!/bin/bash
# Fotos de UM poder em várias fases (PIE rodando, herói posicionado): câmera lenta e 'Shot showui' nos tempos dados
# (segundos REAIS depois da tecla). Fica só com as fotos da janela do jogo (3840 de largura) e recorta o viewport.
#   bash Tools/Testes/fotos_fases.sh <1-4> <slomo> <prefixo> <t1> [t2 ...]
cd "$(dirname "$0")/../.." || exit 1
export MSYS_NO_PATHCONV=1
R="python -I Tools/UnrealRemote/ez_remote.py"
DIR=Saved/Screenshots/WindowsEditor
P=$1; S=$2; PRE=$3; shift 3
$R Tools/Testes/teste_poderes.py recarga0 >/dev/null; $R Tools/Testes/teste_poderes.py energia 100 >/dev/null
t0=$(date +%s.%N)
$R Tools/Testes/foto_poder.py "$P" "$S" | grep -o '"ativou": [a-z]*'
for t in "$@"; do
  agora=$(date +%s.%N); falta=$(python -c "print(max(0, $t - ($agora - $t0)))"); sleep "$falta"
  antes=$(ls -t $DIR/ScreenShot*.png | head -1)
  $R Tools/Testes/foto_tela.py >/dev/null; sleep 1.2
  novo=$(ls -t $DIR/ScreenShot*.png | head -1)
  if [ "$novo" != "$antes" ]; then
    larg=$(python -c "from PIL import Image; print(Image.open('$novo').size[0])")
    if [ "$larg" -ge 3800 ]; then python -c "from PIL import Image; Image.open('$novo').crop((12,400,3050,1905)).save('Saved/Screenshots/Poderes/${PRE}_${t}s.png')"; echo "FOTO ${PRE}_${t}s"; else echo "FOTO_EDITOR ${t}s"; fi
  fi
done
$R Tools/Testes/foto_poder.py fim >/dev/null
