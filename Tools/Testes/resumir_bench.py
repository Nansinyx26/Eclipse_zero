"""Resume um CSV do CsvProfiler: python -I Tools/Testes/resumir_bench.py <arquivo.csv> [ultimos_quadros]
Imprime mediana e p95 de quadro, game thread, render thread, GPU e memória nos últimos N quadros (padrão 800)."""
import csv, statistics as st, sys
csv.field_size_limit(10 ** 9)
rows = list(csv.reader(open(sys.argv[1], encoding='utf-8', errors='ignore')))
h = rows[0]
# o CsvProfiler regrava o cabeçalho no fim quando surgem colunas novas ([HasHeaderRowAtEnd])
for r in reversed(rows):
    if 'FrameTime' in r:
        h = r
        break
i = h.index('FrameTime')
d = [r for r in rows[1:] if len(r) > i and r is not h and r[i].replace('.', '', 1).isdigit()]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 800
seg = d[-n:]
print('quadros', len(d), 'analisados', len(seg))
for c in ('FrameTime', 'GameThreadTime', 'RenderThreadTime', 'GPUTime', 'PhysicalUsedMB'):
    if c in h:
        k = h.index(c)
        v = sorted(float(r[k]) for r in seg if len(r) > k and r[k])
        print('%-18s med %8.2f  p95 %8.2f' % (c, st.median(v), v[int(len(v) * .95) - 1]))
