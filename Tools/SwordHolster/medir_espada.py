"""Perfil da espada pré-processada (só leitura): largura e espessura por fatia ao longo do comprimento (Z, pomo em +Z).
    blender -b Data/SwordHolster/espada_limpo.blend -P Tools/SwordHolster/medir_espada.py
Acha pomo, cabo (trecho mais fino entre pomo e guarda), guarda (largura máxima perto do cabo), base da lâmina e ponta.
Imprime MEDIR_ESPADA {json} (unidades do .blend, comprimento total ~0,12) e grava Saved/SwordHolster/perfil_espada.json.
"""
import json
import os

import bpy
import numpy as np

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
ob = next(o for o in bpy.context.scene.objects if o.type == 'MESH')
me = ob.data
co = np.empty(len(me.vertices) * 3)
me.vertices.foreach_get('co', co)
co = co.reshape(-1, 3)
mw = np.array(ob.matrix_world)
w = co @ mw[:3, :3].T + mw[:3, 3]
zmin, zmax = float(w[:, 2].min()), float(w[:, 2].max())
N = 120
bordas = np.linspace(zmin, zmax, N + 1)
idx = np.clip(np.digitize(w[:, 2], bordas) - 1, 0, N - 1)
perfil = []
for i in range(N):
    s = w[idx == i]
    if len(s) == 0:
        perfil.append(None)
        continue
    perfil.append({'z': round(float((bordas[i] + bordas[i + 1]) / 2), 5),
                   'larg': round(float(np.ptp(s[:, 0])), 5), 'esp': round(float(np.ptp(s[:, 1])), 5),
                   'cx': round(float((s[:, 0].max() + s[:, 0].min()) / 2), 5),
                   'cy': round(float((s[:, 1].max() + s[:, 1].min()) / 2), 5), 'n': int(len(s))})
L = zmax - zmin
# guarda: largura máxima no terço de cima (o pomo fica em +Z)
cima = [p for p in perfil if p and p['z'] > zmax - L / 3]
guarda = max(cima, key=lambda p: p['larg'])
# cabo: entre a guarda e o pomo, o trecho mais fino (média de 3 fatias)
entre = [p for p in perfil if p and guarda['z'] < p['z'] < zmax - 0.03 * L]
cabo_fino = min(entre, key=lambda p: p['larg']) if entre else None
R = {'zmin': zmin, 'zmax': zmax, 'comprimento': L, 'guarda': guarda, 'cabo_mais_fino': cabo_fino,
     'tris': sum(len(p.vertices) - 2 for p in me.polygons), 'vertices': len(me.vertices), 'perfil': perfil}
os.makedirs(RAIZ + 'Saved/SwordHolster', exist_ok=True)
json.dump(R, open(RAIZ + 'Saved/SwordHolster/perfil_espada.json', 'w'), indent=1)
print('MEDIR_ESPADA ' + json.dumps({k: v for k, v in R.items() if k != 'perfil'}))
for p in perfil:
    if p:
        print('FATIA %.5f larg %.5f esp %.5f cx %.5f cy %.5f n %d' % (p['z'], p['larg'], p['esp'], p['cx'], p['cy'], p['n']))
