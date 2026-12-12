"""Referências de cor das texturas da criação, com as regras do original (js/criacao/montagem.js), no Blender sem janela:
    "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P Tools/Criacao/medir_texturas.py

- pele (corpos e rostos): mediana de R, G e B dos pixels com cara de pele (r > 70, r > g > b, r − b > 30), um a cada 29
  (tingirPele);
- fios (cabelos e barbas): mediana da luminância (0,3 r + 0,59 g + 0,11 b) dos pixels com l > 6, um a cada 23, no mínimo
  14 (tingirCabelo);
- íris (rostos): média da luminância dentro da máscara da íris (tingirOlhos), no mínimo 20.
Valores em 0–1 (bytes / 255). Grava Data/Criacao/refs.json.
"""
import json
import os

import bpy
import numpy as np

PASTA = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Criacao/'


def pixels(caminho):
    img = bpy.data.images.load(caminho)
    img.colorspace_settings.name = 'Non-Color'   # os bytes como estão (o original trabalha nos bytes da imagem)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
    bpy.data.images.remove(img)
    return a


with open(PASTA + 'catalogo.json', encoding='utf-8') as f:
    cat = json.load(f)
tipos = {k: v['tipo'] for k, v in cat['pecas'].items()}
tipos.update({k: 'corpo' for k in cat['corpos']})
refs = {}
for pid, tipo in tipos.items():
    arq = PASTA + 'tex/%s_tex.jpg' % pid
    if tipo not in ('corpo', 'rosto', 'cabelo', 'barba') or not os.path.exists(arq):
        continue
    px = pixels(arq)
    plano = px[:, :, :3].reshape(-1, 3)
    r = {}
    if tipo in ('corpo', 'rosto'):
        am = plano[::29] * 255.0
        m = (am[:, 0] > 70) & (am[:, 0] > am[:, 1]) & (am[:, 1] > am[:, 2]) & (am[:, 0] - am[:, 2] > 30)
        if m.sum() >= 24:
            r['pele'] = [round(float(np.median(am[m, c])) / 255.0, 4) for c in range(3)]
    if tipo in ('cabelo', 'barba'):
        l = (plano[::23] * 255.0) @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
        l = l[l > 6]
        if len(l) >= 24:
            r['fios'] = round(max(14.0, float(np.median(l))) / 255.0, 4)
    iris = PASTA + 'tex/%s_iris.png' % pid
    if tipo == 'rosto' and os.path.exists(iris):
        mk = pixels(iris)
        if mk.shape[:2] != px.shape[:2]:   # máscara noutra resolução: amostra pelo vizinho mais próximo
            ys = (np.arange(px.shape[0]) * mk.shape[0] // px.shape[0])
            xs = (np.arange(px.shape[1]) * mk.shape[1] // px.shape[1])
            mk = mk[ys][:, xs]
        sel = mk[:, :, 0] > 128 / 255.0
        if sel.sum() >= 8:
            l = (px[:, :, :3][sel] * 255.0) @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
            r['iris'] = round(max(20.0, float(l.mean())) / 255.0, 4)
    refs[pid] = r
with open(PASTA + 'refs.json', 'w', encoding='utf-8') as f:
    json.dump(refs, f, indent=1)
print('REFS ' + json.dumps({'texturas': len(refs), 'pele': sum('pele' in v for v in refs.values()),
                            'fios': sum('fios' in v for v in refs.values()), 'iris': sum('iris' in v for v in refs.values())}))
