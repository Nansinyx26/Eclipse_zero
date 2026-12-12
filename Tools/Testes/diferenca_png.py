"""Compara duas fotos PNG da mesma câmera (prova de movimento, ex.: vento nas árvores). Sem dependências externas.
    python -I Tools/Testes/diferenca_png.py <a.png> <b.png> [y0_frac y1_frac]
Imprime DIFERENCA {json}: diferença média (0–255) e % de pixels com diferença > 12, na faixa vertical pedida
(padrão: metade de cima, onde ficam as copas).
"""
import json
import struct
import sys
import zlib


def ler_png(caminho):
    dados = open(caminho, 'rb').read()
    assert dados[:8] == b'\x89PNG\r\n\x1a\n'
    pos, idat, w, h, cor = 8, b'', 0, 0, 0
    while pos + 8 <= len(dados):
        n, tipo = struct.unpack('>I4s', dados[pos:pos + 8])
        if tipo == b'IEND':
            break
        corpo = dados[pos + 8:pos + 8 + n]
        if tipo == b'IHDR':
            w, h, prof, cor = struct.unpack('>IIBB', corpo[:10])
            assert prof == 8, 'só PNG de 8 bits'
        elif tipo == b'IDAT':
            idat += corpo
        pos += 12 + n
    bpp = {2: 3, 6: 4, 0: 1, 4: 2}[cor]
    cru = zlib.decompress(idat)
    linha = w * bpp
    saida, ant = [], bytearray(linha)
    p = 0
    for _ in range(h):
        f = cru[p]
        cur = bytearray(cru[p + 1:p + 1 + linha])
        p += 1 + linha
        for i in range(linha):
            a = cur[i - bpp] if i >= bpp else 0
            b = ant[i]
            c = ant[i - bpp] if i >= bpp else 0
            if f == 1:
                cur[i] = (cur[i] + a) & 255
            elif f == 2:
                cur[i] = (cur[i] + b) & 255
            elif f == 3:
                cur[i] = (cur[i] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                cur[i] = (cur[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        saida.append(bytes(cur))
        ant = cur
    return w, h, bpp, saida


wa, ha, bpa, A = ler_png(sys.argv[1])
wb, hb, bpb, B = ler_png(sys.argv[2])
assert (wa, ha) == (wb, hb)
y0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
y1 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
soma, mudou, n = 0, 0, 0
for y in range(int(ha * y0), int(ha * y1)):
    la, lb = A[y], B[y]
    for x in range(0, wa * bpa, bpa):
        ga = (la[x] * 3 + la[x + 1] * 6 + la[x + 2]) // 10
        gb = (lb[x] * 3 + lb[x + 1] * 6 + lb[x + 2]) // 10
        d = abs(ga - gb)
        soma += d
        mudou += d > 12
        n += 1
print('DIFERENCA ' + json.dumps({'faixa': [y0, y1], 'media': round(soma / n, 2), 'pixels_mudaram_%': round(100 * mudou / n, 1)}))
