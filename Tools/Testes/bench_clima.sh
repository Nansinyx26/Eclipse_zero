#!/bin/bash
# Benchmark do clima fora do editor (RTX, 1440p, floresta densa de Velmora, a cena mais pesada):
#   bash Tools/Testes/bench_clima.sh [estados...]   (padrão: clear heavy_rain thunderstorm blizzard dense_fog duststorm)
# Cada estado: jogo -game com weather.<estado> 0 (sem transição) e 2.400 quadros de CsvProfiler; o jogo não fecha
# sozinho, então mata o processo quando o CSV para de crescer. Resumo dos últimos 800 quadros em
# Saved/Profiling/bench_clima.txt (resumir_bench.py). A 1ª rodada depois de mudar materiais compila shaders: descartar.
export MSYS_NO_PATHCONV=1   # senão o Git Bash troca /Game/... por C:/Program Files/Git/Game/...
P=C:/EclipseZero/EclipseZero_Unreal/EclipseZero
UE="/c/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe"
OUT=$P/Saved/Profiling/bench_clima.txt
CSVDIR="$LOCALAPPDATA/UnrealEngine/5.8/Saved/Profiling/CSV"   # o jogo grava aqui, não no Saved do projeto
ESTADOS=${@:-clear heavy_rain thunderstorm blizzard dense_fog duststorm}
echo "bench clima $(date)" >> "$OUT"
for e in $ESTADOS; do
  antes=$(ls -t "$CSVDIR/"*.csv 2>/dev/null | head -1)
  "$UE" "$P/EclipseZero.uproject" /Game/EclipseZero/Maps/L_Eclipse_Mundo_8k -game -windowed -ResX=2560 -ResY=1440 \
    -csvCaptureFrames=2400 -csvExitOnCompletion \
    -ExecCmds="t.MaxFPS 0,r.VSync 0,ez.IrPara -112000 -35200 30,weather.$e 0" -nosplash -log=bench_$e.log &
  pid=$!; sleep 2; wpid=$(cat /proc/$pid/winpid 2>/dev/null)
  csv=""; for i in $(seq 1 90); do sleep 5; n=$(ls -t "$CSVDIR/"*.csv 2>/dev/null | head -1); [ "$n" != "$antes" ] && { csv=$n; break; }; done
  t0=-1; est=0
  for i in $(seq 1 120); do sleep 5; t=$(stat -c %s "$csv" 2>/dev/null || echo 0); if [ "$t" = "$t0" ] && [ "$t" != 0 ]; then est=$((est+1)); [ $est -ge 2 ] && break; else est=0; fi; t0=$t; done
  [ -n "$wpid" ] && taskkill //F //T //PID $wpid >/dev/null 2>&1; kill $pid 2>/dev/null; sleep 8   # só o processo do jogo
  { echo "== $e  ($csv)"; python -I "$P/Tools/Testes/resumir_bench.py" "$csv"; } >> "$OUT"
done
echo FIM >> "$OUT"
