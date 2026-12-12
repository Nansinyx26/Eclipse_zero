"""Busca o giro (em volta do membro), o lado e a escala de uma peça de membro que menos atravessa o corpo (Blender 5.2):
    blender -b -P Tools/ArmorPipeline/busca_membro.py -- "<peça>" '<json base do encaixe com "seg">'
Testa rolo 0..345 (passo 15), espelho_antes não/sim e esc 1,0/1,1/1,2 sobre uma amostra de 1 em cada 60 vértices.
Métrica: vértices mais de 8 mm dentro do corpo (menor = melhor); empate: menor escala. Imprime BUSCA_MEMBRO {json}.
"""
import json
import os
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import encaixe_comum as ec  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
nome, base = args[0], json.loads(args[1])
bpy.ops.wm.read_factory_settings(use_empty=True)
arm, corpo = ec.importar_corpo()
if base.get('pose'):
    ec.aplicar_pose(arm, base['pose'])
malhas, _ = ec.importar_peca(nome)
orig = {o.name: o.matrix_world.copy() for o in malhas}
amostra = [(o, [o.data.vertices[i].co.copy() for i in range(0, len(o.data.vertices), 60)]) for o in malhas]
dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(corpo.evaluated_get(dg), dg)
mw_c = corpo.matrix_world
inv = mw_c.inverted()
esc_c = mw_c.to_scale()[0]
nm = mw_c.to_3x3().inverted().transposed()
res = []
for esp in (False, True):
    for esc in (1.0, 1.1, 1.2):
        for rolo in range(0, 360, 15):
            for o in malhas:
                o.matrix_world = orig[o.name]
            p = dict(base)
            p.update({'rolo': rolo, 'esc': esc, 'espelho_antes': esp})
            ec.encaixar(malhas, p, arm)
            fundo = 0
            perto = 0
            n = 0
            for o, cos in amostra:
                mw = o.matrix_world
                for co in cos:
                    w = mw @ co
                    h = bvh.find_nearest(inv @ w, 0.1 / esc_c)
                    n += 1
                    if h[0] is None:
                        continue
                    perto += 1
                    if (w - (mw_c @ h[0])).dot((nm @ h[1]).normalized()) < -0.008:
                        fundo += 1
            res.append({'rolo': rolo, 'esc': esc, 'espelho_antes': esp, 'fundo': fundo, 'perto': perto, 'n': n})
res.sort(key=lambda r: (r['fundo'], r['esc']))
print('BUSCA_MEMBRO ' + json.dumps({'peca': nome, 'melhores': res[:6], 'pior': res[-1]}))
