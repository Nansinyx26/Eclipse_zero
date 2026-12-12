#!/bin/bash
# Custo de poderes/golpes em rajada (PIE rodando, herói já posicionado):
#   bash Tools/Testes/custo_poder_um.sh <1|2|3|1,2,3|storm|light1> [intervalo_s=0.35]
export MSYS_NO_PATHCONV=1
cd /c/EclipseZero/EclipseZero_Unreal/EclipseZero
R="python -I Tools/UnrealRemote/ez_remote.py"
$R Tools/Testes/custo_poderes.py iniciar "$1" ${2:-0.35} >/dev/null; sleep 2
$R Tools/Testes/perfil_quadro.py iniciar >/dev/null; sleep 9; $R Tools/Testes/perfil_quadro.py parar >/dev/null; sleep 3
$R Tools/Testes/custo_poderes.py parar >/dev/null; sleep 3
novo=$(ls -t Saved/Profiling/CSV/*.csv | head -1)
python - "$novo" "$1" <<'PY'
import csv, statistics as st, sys
csv.field_size_limit(10**9)
rows = list(csv.reader(open(sys.argv[1], encoding='utf-8', errors='ignore')))
h = rows[0]
for r in reversed(rows):
    if 'FrameTime' in r: h = r; break
i = h.index('FrameTime')
d = [r for r in rows[1:] if len(r) > i and r is not h and r[i].replace('.', '', 1).isdigit()]
o = {}
for c in ('FrameTime', 'GPUTime', 'DrawCall/ShadowDepths', 'SceneCulling/NumStaticInstances', 'GPUMem/LocalUsedMB', 'ActorCount/Actor'):
    if c in h:
        k = h.index(c); v = []
        for r in d:
            try:
                v.append(float(r[k]))
            except (IndexError, ValueError):
                pass   # linhas de metadados no fim do CSV ([pgoprofilingenabled]...)
        v.sort()
        o[c.split('/')[-1]] = (round(st.median(v), 1), round(v[int(len(v) * .95) - 1], 1)) if v else None
print('PODER', sys.argv[2], o)
PY
