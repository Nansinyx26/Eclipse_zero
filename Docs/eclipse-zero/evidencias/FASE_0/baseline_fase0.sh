#!/bin/bash
# Baseline da Fase 0 (prompt mestre v2.5, item 5.2.q): jogo standalone (UnrealEditor -game), sem salvar nada no projeto.
#   bash baseline_fase0.sh <nome> "<comandos extras do ExecCmds, começando com vírgula>"
# Mesmo método do Tools/Testes/bench_clima.sh: 2.400 quadros de CsvProfiler, resumo dos últimos 800.
export MSYS_NO_PATHCONV=1
P=C:/EclipseZero/EclipseZero_Unreal/EclipseZero
UE="/c/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe"
CSVDIR="$LOCALAPPDATA/UnrealEngine/5.8/Saved/Profiling/CSV"
EV=$P/docs/eclipse-zero/evidencias/FASE_0
mkdir -p "$EV"
nome=$1; extra=$2
OUT=$EV/baseline_$nome.txt
antes=$(ls -t "$CSVDIR/"*.csv 2>/dev/null | head -1)
t_ini=$(date +%s)
"$UE" "$P/EclipseZero.uproject" /Game/EclipseZero/Maps/L_Eclipse_Mundo -game -windowed -ResX=2560 -ResY=1440 -nosound \
  -csvCaptureFrames=2400 -csvExitOnCompletion \
  -ExecCmds="t.MaxFPS 0,r.VSync 0$extra" -nosplash -log=fase0_$nome.log &
pid=$!; sleep 3; wpid=$(cat /proc/$pid/winpid 2>/dev/null)
echo "jogo pid=$pid winpid=$wpid"
ram_min=999999; abortou=""
livre() { powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d '\r'; }
csv=""
for i in $(seq 1 90); do
  sleep 5; m=$(livre); [ "$m" -lt "$ram_min" ] && ram_min=$m
  if [ "$m" -lt 1500 ]; then abortou="RAM livre ${m} MB"; break; fi
  n=$(ls -t "$CSVDIR/"*.csv 2>/dev/null | head -1); [ -n "$n" ] && [ "$n" != "$antes" ] && { csv=$n; break; }
done
t_csv=$(date +%s)
t0=-1; est=0; foto=""
if [ -z "$abortou" ]; then
  for i in $(seq 1 120); do
    sleep 5; m=$(livre); [ "$m" -lt "$ram_min" ] && ram_min=$m
    if [ "$m" -lt 1500 ]; then abortou="RAM livre ${m} MB"; break; fi
    # captura da janela do jogo no meio da medição (só a janela, não a tela inteira)
    if [ -z "$foto" ] && [ $(( $(date +%s) - t_csv )) -ge 40 ] && [ -n "$wpid" ]; then
      powershell -NoProfile -ExecutionPolicy Bypass -File "$(dirname "$0")/foto_janela.ps1" $wpid "$(cygpath -w "$EV")\\baseline_$nome.png" && foto=1
    fi
    t=$(stat -c %s "$csv" 2>/dev/null || echo 0)
    if [ "$t" = "$t0" ] && [ "$t" != 0 ]; then est=$((est+1)); [ $est -ge 2 ] && break; else est=0; fi
    t0=$t
    kill -0 $pid 2>/dev/null || break
  done
fi
[ -n "$wpid" ] && taskkill //F //T //PID $wpid >/dev/null 2>&1; kill $pid 2>/dev/null; sleep 6   # só o processo deste jogo
LOG=$P/Saved/Logs/fase0_$nome.log
{
  echo "== baseline $nome  $(date '+%Y-%m-%d %H:%M')  mapa L_Eclipse_Mundo  2560x1440  -game -nosound  ExecCmds: t.MaxFPS 0,r.VSync 0$extra"
  [ -n "$abortou" ] && echo "ABORTADO: $abortou"
  echo "RAM livre mínima do PC durante a medição: ${ram_min} MB (o editor compartilhado ficou aberto)"
  echo "csv: $csv"
  [ -n "$csv" ] && python -I "$P/Tools/Testes/resumir_bench.py" "$csv"
  echo "-- carregamento (log do jogo) --"
  grep -a "Took .* seconds to LoadMap\|LogLoad: .*LoadMap" "$LOG" | cut -c1-200 | head -4
  echo "-- avisos e erros do log do jogo, por categoria --"
  grep -aoE "Log[A-Za-z0-9_]+: (Warning|Error):" "$LOG" | sort | uniq -c | sort -rn | head -25
  echo "total avisos: $(grep -ac ': Warning:' "$LOG")  total erros: $(grep -ac ': Error:' "$LOG")"
} > "$OUT"
cp "$LOG" "$EV/" 2>/dev/null
cat "$OUT"
