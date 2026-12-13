#!/usr/bin/env bash
# Fase 1 (prompt mestre v2.5): gera, cria e prepara o mundo expandido pelo pipeline do 8k (Tools/Mundo/perfil_mundo.py).
# Mundo pela variável MUNDO (padrão 30k, pedido do usuário em 2026-12-12; 20k fica de reserva):
#   MUNDO=30k bash Tools/Mundo/fase1_mundo.sh dados    # SEM editor: relevo, camadas, layout, blocos de flora (numpy)
#   MUNDO=30k bash Tools/Mundo/fase1_mundo.sh editor   # editor ABERTO, PIE parado, ninguém mais usando o editor
#   MUNDO=30k DESDE=04 bash Tools/Mundo/fase1_mundo.sh editor   # retoma do passo 04 (abre o mapa do perfil antes)
#   MUNDO=30k bash Tools/Mundo/fase1_mundo.sh hlod     # editor FECHADO: HLOD pelo commandlet
#   bash Tools/Mundo/fase1_mundo.sh build [args UBT]   # editor FECHADO: compila o C++ (EclipseZeroEditor)
# Logs em Docs/eclipse-zero/evidencias/FASE_1/<MUNDO>_*.txt. Para no primeiro erro e se a memória (commit) acabar.
# Reverter: bEnableWorldExpansion=False em Config/DefaultGame.ini (o jogo volta ao L_Eclipse_Mundo); os mapas novos
# não alteram nenhum outro mapa.
set -u
MUNDO="${MUNDO:-30k}"
RAIZ="C:/EclipseZero/EclipseZero_Unreal/EclipseZero"
UE="C:/Program Files/Epic Games/UE_5.8/Engine"
EV="$RAIZ/Docs/eclipse-zero/evidencias/FASE_1"
MAPA="/Game/EclipseZero/Maps/L_Eclipse_Mundo_$MUNDO"
DESDE="${DESDE:-00}"      # primeiro passo do 'editor' a rodar (00..11); os anteriores já estão salvos
COMMIT_MIN_GB=6          # abaixo disso o editor (compartilhado) corre risco de fechar por falta de memória
export MSYS_NO_PATHCONV=1
mkdir -p "$EV"
cd "$RAIZ" || exit 1

editor_aberto() {   # tasklist //FI não funciona com MSYS_NO_PATHCONV=1; pergunta ao PowerShell
	[ "$(powershell -NoProfile -Command "(Get-Process UnrealEditor -ErrorAction SilentlyContinue | Measure-Object).Count")" != "0" ]
}

memoria() {   # para se a folga de memória do Windows (commit) estiver baixa
	local livre
	livre=$(powershell -NoProfile -Command "[math]::Floor((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory/1MB)")
	echo "   (commit livre: ${livre} GB)"
	if [ "${livre:-0}" -lt "$COMMIT_MIN_GB" ]; then
		echo "!! só ${livre} GB de folga de memória (mínimo ${COMMIT_MIN_GB}): reinicie o editor antes de continuar"; exit 1
	fi
}

rodar() {   # rodar <rótulo> <script> [args...]: um script no editor pelo ez_remote, com log e checagem
	local rotulo="$1"; shift
	if [[ "$rotulo" != 00_* && "$rotulo" < "$DESDE" ]]; then echo "-- $rotulo: pulado (DESDE=$DESDE)"; return; fi
	local log="$EV/${MUNDO}_editor_${rotulo}.txt"
	echo "== $(date '+%H:%M:%S') $rotulo: $*"
	memoria
	# espera até 2 min o editor responder (ocupado compilando texturas, ele demora a aparecer: falhou assim em 17:27)
	python -I Tools/UnrealRemote/ez_remote.py --espera-editor 120 "$@" 2>&1 | iconv -f latin1 -t utf-8 > "$log"
	local cod=${PIPESTATUS[0]}
	tail -c 1500 "$log"; echo
	if [ "$cod" != 0 ] || grep -aq "^ERRO\|Traceback" "$log"; then
		echo "!! $rotulo falhou (código $cod): ver $log"; exit 1
	fi
}

case "${1:-}" in
dados)
	echo "== $(date '+%H:%M:%S') dados $MUNDO (Python do sistema)"
	python Tools/Mundo/gerar_mundo8k.py "mundo=$MUNDO" > "$EV/${MUNDO}_dados_relevo.txt" 2>&1 || { tail -20 "$EV/${MUNDO}_dados_relevo.txt"; exit 1; }
	tail -5 "$EV/${MUNDO}_dados_relevo.txt"
	python Tools/Mundo/flora_celulas8k.py "mundo=$MUNDO" > "$EV/${MUNDO}_dados_flora.txt" 2>&1 || { tail -20 "$EV/${MUNDO}_dados_flora.txt"; exit 1; }
	tail -3 "$EV/${MUNDO}_dados_flora.txt"
	;;
editor)
	rodar 00_sujos Saved/sujos.py
	rodar 00_pie Tools/Testes/pie.py estado
	grep -aq "PIE_ESTADO False" "$EV/${MUNDO}_editor_00_pie.txt" || { echo "!! PIE ligado: pare o PIE antes"; exit 1; }
	# retomando (editor reiniciado): os passos 04+ trabalham no mapa aberto, então abre o do perfil
	[ "$DESDE" != 00 ] && [ "$DESDE" != 01 ] && DESDE=00 rodar 00_abrir Tools/Mundo/abrir_mapa_perfil.py "mundo=$MUNDO"
	rodar 01_criar Tools/Mundo/criar_mundo8k.py "mundo=$MUNDO"
	rodar 02_limpar Tools/Mundo/limpar_paisagens.py apagar "mundo=$MUNDO"
	rodar 03_agua Tools/Mundo/agua_mundo8k.py "mundo=$MUNDO"
	rodar 04_inicio Tools/Mundo/inicio_mundo8k.py carmesin "mundo=$MUNDO"
	rodar 05_clima Tools/Clima/regioes_clima.py "mundo=$MUNDO"
	rodar 06_flora Tools/Mundo/povoar_flora8k.py "mundo=$MUNDO"
	rodar 07_fauna Tools/Mundo/povoar_fauna8k.py "mundo=$MUNDO"
	rodar 08_streaming Tools/Mundo/streaming.py 1536
	rodar 09_verificar Tools/Mundo/verificar_mundo8k.py "mundo=$MUNDO"
	rodar 10_fotos Tools/Mundo/foto_mundo8k.py f1 cima obliqua carmesin velmora "mundo=$MUNDO"
	rodar 11_sujos Saved/sujos.py
	echo "== editor: pronto. Feche o editor (sujos vazio) antes de 'hlod' e 'build'."
	;;
hlod)
	editor_aberto && { echo "!! editor aberto"; exit 1; }
	echo "== $(date '+%H:%M:%S') HLOD $MAPA"
	"$UE/Binaries/Win64/UnrealEditor-Cmd.exe" "$RAIZ/EclipseZero.uproject" -run=WorldPartitionBuilderCommandlet \
		"$MAPA" -Builder=WorldPartitionHLODsBuilder -AllowCommandletRendering -unattended -nop4 -nosplash \
		> "$EV/${MUNDO}_hlod.txt" 2>&1
	cod=$?
	grep -a "LogWorldPartition.*HLOD\|Error\|Warning: " "$EV/${MUNDO}_hlod.txt" | tail -25
	echo "== HLOD terminou com código $cod (código 1 com só 'Failed import for Landscape' = órfãos do template, ver BUGS)"
	;;
build)
	editor_aberto && { echo "!! editor aberto"; exit 1; }
	echo "== $(date '+%H:%M:%S') build"
	"$UE/Build/BatchFiles/Build.bat" EclipseZeroEditor Win64 Development -Project="$RAIZ/EclipseZero.uproject" \
		-WaitMutex -NoHotReloadFromIDE "${@:2}" > "$EV/build.txt" 2>&1
	cod=$?
	grep -a "error\|warning C\|Result:\|Succeeded\|Failed" "$EV/build.txt" | tail -20
	echo "== build terminou com código $cod"
	exit $cod
	;;
*)
	sed -n 2,10p "$0"; exit 2 ;;
esac
