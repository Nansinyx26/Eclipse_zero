"""Máscara do brilho azul/ciano a partir do albedo (sem mapa de emissão no GLB; o brilho está pintado na cor).
    python Tools/SwordHolster/mascara_brilho.py            (python normal: precisa de PIL e numpy)
Pixels de azul dominante, saturados e claros -> 1; o resto -> 0 (transição suave). Saída em tons de cinza, 4096²:
    Data/SwordHolster/espada/T_Sword_GlowMask.png   (limiares mais largos: runas e núcleo da lâmina)
    Data/SwordHolster/coldre/T_Harness_GlowMask.png (mais restrito: veios nas bordas e gemas, brilho discreto)
Prévias reduzidas em Docs/Evidencias/Kael_Espada/mascara_<peça>.png (albedo | máscara). Imprime MASCARA {json}.
"""
import json
import os

import numpy as np
from PIL import Image

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
#        peça,     entrada,                         saída,                                v0,   v1,   s0,   s1
PECAS = [('espada', 'Data/SwordHolster/espada/T_espada_cor.png', 'Data/SwordHolster/espada/T_Sword_GlowMask.png',
          0.55, 0.85, 0.40, 0.75),
         ('coldre', 'Data/SwordHolster/coldre/T_coldre_cor.png', 'Data/SwordHolster/coldre/T_Harness_GlowMask.png',
          0.60, 0.90, 0.45, 0.80)]


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


R = {}
for peca, ent, sai, v0, v1, s0, s1 in PECAS:
    im = Image.open(RAIZ + ent).convert('RGB')
    a = np.asarray(im).astype(np.float32) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    v = a.max(-1)
    s = (v - a.min(-1)) / np.maximum(v, 1e-4)
    azul = (b >= np.maximum(r, g)).astype(np.float32) * suave(0.08, 0.25, b - r)
    m = suave(v0, v1, v) * suave(s0, s1, s) * azul
    out = Image.fromarray((m * 255 + 0.5).astype(np.uint8), 'L')
    out.save(RAIZ + sai)
    prev = Image.new('RGB', (1024, 512))
    prev.paste(im.resize((512, 512)), (0, 0))
    prev.paste(out.resize((512, 512)).convert('RGB'), (512, 0))
    os.makedirs(RAIZ + 'Docs/Evidencias/Kael_Espada', exist_ok=True)
    prev.save(RAIZ + 'Docs/Evidencias/Kael_Espada/mascara_%s.png' % peca)
    R[peca] = {'arquivo': sai, 'tam': list(out.size), 'cobertura_pct': round(float((m > 0.5).mean() * 100), 1),
               'media': round(float(m.mean()), 3)}
print('MASCARA ' + json.dumps(R, ensure_ascii=False))
