#!/bin/bash
# Testes da Fase 1 no jogo standalone (UnrealEditor -game), sem o editor e sem salvar nada no projeto.
#   bash medir_fase1.sh menu <nome> "<args do jogo>"      # N1: menu de verdade (-EZHero=kael = novo jogo; -EZContinue)
#   bash medir_fase1.sh fps  <nome> <mapa> "<ExecCmds extras, começando com vírgula>"   # N2: FPS (método do FASE_0)
# 'menu' abre o jogo pelo mapa padrão (L_MenuPrincipal), espera o mundo carregar, tira uma foto da janela e fecha.
# 'fps' usa o mesmo método do baseline da Fase 0: 2.400 quadros de CsvProfiler, resumo dos últimos 800.
# NUNCA usar -EZAutoTest: ele grava no slot 0 do save. Os saves são copiados para Saved/Backups antes.
export MSYS_NO_PATHCONV=1
P=C:/EclipseZero/EclipseZero_Unreal/EclipseZero
UE="/c/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe"
CSVDIR="$LOCALAPPDATA/UnrealEngine/5.8/Saved/Profiling/CSV"
EV=$P/Docs/eclipse-zero/evidencias/FASE_1
FOTO_PS=$P/Docs/eclipse-zero/evidencias/FASE_0/foto_janela.ps1
modo=$1; nome=$2
LOG=$P/Saved/Logs/fase1_$nome.log
OUT=$EV/medir_$nome.txt
mkdir -p "$P/Saved/Backups/saves_fase1" && cp -n "$P/Saved/SaveGames/"*.sav "$P/Saved/Backups/saves_fase1/" 2>/dev/null
livre() { powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d '\r'; }
ram_min=999999; abortou=""
# o jogo -game no mundo de 30 km passa de ~11 GB de RAM: com o editor aberto (12+ GB) não cabe em 32 GB
# (2026-12-12: 3 medições abortadas). Espera até 60 s a RAM do jogo anterior voltar e exige 12 GB livres para começar.
RAM_INICIO_MB=12000
for i in $(seq 1 12); do m=$(livre); [ "$m" -ge $RAM_INICIO_MB ] && break; sleep 5; done
if [ "$m" -lt $RAM_INICIO_MB ]; then
	echo "== $modo $nome: NÃO COMEÇOU, só ${m} MB de RAM livre (mínimo ${RAM_INICIO_MB}); feche o editor" | tee "$OUT"; exit 3
fi
t_ini=$(date +%s)

case "$modo" in
menu)
	args=$3
	"$UE" "$P/EclipseZero.uproject" -game -windowed -ResX=1920 -ResY=1080 -nosound $args -nosplash -log=fase1_$nome.log &
	pid=$!; sleep 3; wpid=$(cat /proc/$pid/winpid 2>/dev/null)
	carregou=""
	for i in $(seq 1 72); do   # até 6 min para o mundo carregar
		sleep 5; m=$(livre); [ "$m" -lt "$ram_min" ] && ram_min=$m
		[ "$m" -lt 1500 ] && { abortou="RAM livre ${m} MB"; break; }
		grep -aq "Took .* seconds to LoadMap(/Game/EclipseZero/Maps/L_Eclipse_Mundo" "$LOG" 2>/dev/null && { carregou=$(date +%s); break; }
		kill -0 $pid 2>/dev/null || { abortou="o jogo fechou sozinho"; break; }
	done
	if [ -n "$carregou" ]; then
		sleep 30   # streaming inicial em volta do herói
		[ -n "$wpid" ] && powershell -NoProfile -ExecutionPolicy Bypass -File "$FOTO_PS" $wpid "$(cygpath -w "$EV")\\medir_$nome.png"
	fi
	[ -n "$wpid" ] && taskkill //F //T //PID $wpid >/dev/null 2>&1; kill $pid 2>/dev/null; sleep 6
	{
		echo "== menu $nome  $(date '+%Y-%m-%d %H:%M')  args: $args"
		[ -n "$abortou" ] && echo "ABORTADO: $abortou"
		[ -n "$carregou" ] && echo "mundo carregado $((carregou - t_ini)) s depois de abrir o jogo (inclui o menu)"
		echo "RAM livre mínima do PC: ${ram_min} MB"
		grep -a "EZ_AUTOTESTE menu\|Menu: entrando no mundo\|Salvamento do mapa\|EZWorldExpansion\|expandido\|Took .* seconds to LoadMap\|LogEclipseZero: Warning\|LogEclipseZero: Error" "$LOG" | cut -c1-220 | head -20
		echo "total avisos: $(grep -ac ': Warning:' "$LOG")  total erros: $(grep -ac ': Error:' "$LOG")"
	} > "$OUT"
	;;
fps)
	mapa=$3; extra=$4
	antes=$(ls -t "$CSVDIR/"*.csv 2>/dev/null | head -1)
	"$UE" "$P/EclipseZero.uproject" "$mapa" -game -windowed -ResX=2560 -ResY=1440 -nosound \
		-csvCaptureFrames=2400 -csvExitOnCompletion \
		-ExecCmds="t.MaxFPS 0,r.VSync 0$extra" -nosplash -log=fase1_$nome.log &
	pid=$!; sleep 3; wpid=$(cat /proc/$pid/winpid 2>/dev/null)
	csv=""
	for i in $(seq 1 90); do
		sleep 5; m=$(livre); [ "$m" -lt "$ram_min" ] && ram_min=$m
		[ "$m" -lt 1500 ] && { abortou="RAM livre ${m} MB"; break; }
		n=$(ls -t "$CSVDIR/"*.csv 2>/dev/null | head -1); [ -n "$n" ] && [ "$n" != "$antes" ] && { csv=$n; break; }
	done
	t_csv=$(date +%s); t0=-1; est=0; foto=""
	if [ -z "$abortou" ]; then
		for i in $(seq 1 120); do
			sleep 5; m=$(livre); [ "$m" -lt "$ram_min" ] && ram_min=$m
			[ "$m" -lt 1500 ] && { abortou="RAM livre ${m} MB"; break; }
			if [ -z "$foto" ] && [ $(( $(date +%s) - t_csv )) -ge 40 ] && [ -n "$wpid" ]; then
				powershell -NoProfile -ExecutionPolicy Bypass -File "$FOTO_PS" $wpid "$(cygpath -w "$EV")\\medir_$nome.png" && foto=1
			fi
			t=$(stat -c %s "$csv" 2>/dev/null || echo 0)
			if [ "$t" = "$t0" ] && [ "$t" != 0 ]; then est=$((est+1)); [ $est -ge 2 ] && break; else est=0; fi
			t0=$t
			kill -0 $pid 2>/dev/null || break
		done
	fi
	[ -n "$wpid" ] && taskkill //F //T //PID $wpid >/dev/null 2>&1; kill $pid 2>/dev/null; sleep 6
	{
		echo "== fps $nome  $(date '+%Y-%m-%d %H:%M')  mapa $mapa  2560x1440  -game -nosound  ExecCmds: t.MaxFPS 0,r.VSync 0$extra"
		[ -n "$abortou" ] && echo "ABORTADO: $abortou"
		echo "RAM livre mínima do PC durante a medição: ${ram_min} MB"
		echo "editor aberto durante a medição: $(powershell -NoProfile -Command "(Get-Process UnrealEditor -ErrorAction SilentlyContinue | Where-Object { \$_.MainWindowTitle -notmatch '^$' } | Measure-Object).Count")"
		echo "csv: ${csv/$LOCALAPPDATA/%LOCALAPPDATA%}"
		[ -n "$csv" ] && python -I "$P/Tools/Testes/resumir_bench.py" "$csv"
		echo "-- carregamento (log do jogo) --"
		grep -a "Took .* seconds to LoadMap" "$LOG" | cut -c1-200 | head -4
		echo "-- avisos e erros do log do jogo, por categoria --"
		grep -aoE "Log[A-Za-z0-9_]+: (Warning|Error):" "$LOG" | sort | uniq -c | sort -rn | head -15
		echo "total avisos: $(grep -ac ': Warning:' "$LOG")  total erros: $(grep -ac ': Error:' "$LOG")"
	} > "$OUT"
	;;
*) sed -n 2,7p "$0"; exit 2 ;;
esac
cp "$LOG" "$EV/" 2>/dev/null
cat "$OUT"
