"""Prévia em palitos de uma animação gerada (Python do sistema; numpy + Pillow):
    python Tools/Animacao/previa_golpe.py <nome> [quadros...]
Desenha o esqueleto (frente e lado) e a lâmina nos quadros pedidos (padrão: 6 quadros espalhados).
Saída: Data/Combate/anims/<nome>_previa.png.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import golpes_kael as G  # noqa: E402

G.R = G.Rig()
nome = sys.argv[1]
A = json.load(open(os.path.join(G.SAI, nome + '.json')))
n = A['quadros']
idx = [int(x) for x in sys.argv[2:]] or [int(round(i * (n - 1) / 5)) for i in range(6)]
W, H = 260, 300
img = Image.new('RGB', (W * len(idx), H * 2), (25, 25, 30))
d = ImageDraw.Draw(img)
for col, f in enumerate(idx):
    cq, ct = {}, {}
    for b in G.R.ordem:
        q = np.array(A['trilhas'][b]['q'][f])
        t = np.array(A['trilhas'][b]['t'][f])
        p = G.PAI[b]
        if p is None:
            cq[b], ct[b] = q, t
        else:
            cq[b] = G.qmul(cq[p], q)
            ct[b] = ct[p] + G.qrot(cq[p], t)
    ponta = ct['hand_r'] + G.qrot(cq['hand_r'], G.R.lamina_na_mao) * 120 * 0.63
    cabo = ct['hand_r'] - G.qrot(cq['hand_r'], G.R.lamina_na_mao) * 15
    for lin, (ex, ey, sx) in enumerate((('x', 'z', -1), ('y', 'z', 1))):     # frente (x invertido) e lado (y)
        def pt(v):
            a = {'x': v[0], 'y': v[1], 'z': v[2]}
            return (col * W + W / 2 + sx * a[ex] * 1.1, lin * H + H - 20 - a[ey] * 1.1)
        for b in G.R.ordem:
            p = G.PAI[b]
            if p and p != 'root':
                cor = (230, 90, 90) if b.endswith('_r') else (90, 150, 230) if b.endswith('_l') else (220, 220, 220)
                d.line([pt(ct[p]), pt(ct[b])], fill=cor, width=3)
        d.line([pt(cabo), pt(ponta)], fill=(255, 230, 80), width=3)
        d.ellipse([pt(ct['head'])[0] - 9, pt(ct['head'])[1] - 9, pt(ct['head'])[0] + 9, pt(ct['head'])[1] + 9], outline=(220, 220, 220))
    d.text((col * W + 5, 5), '%s q%d' % (nome, f), fill=(255, 255, 0))
img.save(os.path.join(G.SAI, nome + '_previa.png'))
print('ok', idx)
