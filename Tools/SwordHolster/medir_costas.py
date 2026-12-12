"""Perfil das costas do Kael v2 vestido (pose de referência), para posicionar espada e coldre (Blender 5.2, só leitura):
    blender -b -P Tools/SwordHolster/medir_costas.py
Lê os FBX vestidos de Data/ArmorPipeline/Kael/<peça>/SKM_Kael_<peça>.fbx e mede, por faixa de altura (5 cm), o ponto
mais para trás perto da linha do meio (|x| < 4 cm) e a largura nas costas. Coordenadas da Unreal (cm, espaço do
componente do corpo): +Y = frente, -Y = costas, +X = esquerda, Z = altura. Grava Saved/SwordHolster/perfil_costas.json e
imprime COSTAS {json} (por faixa: y mínimo de cada peça e o geral).
"""
import json
import os

import bpy
import numpy as np

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
PECAS = ['Fantasy_Armor', 'Manto_do_Abismo_Rachado', 'Subarmadura_Tecno', 'Elmo_Corvo_Rachado', 'Tassete_Asa_de_Corvo',
         'fantasy_pants']
FAIXA = 5.0
res = {}
for slug in PECAS:
    fbx = RAIZ + 'Data/ArmorPipeline/Kael/%s/SKM_Kael_%s.fbx' % (slug, slug)
    if not os.path.exists(fbx):
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx, automatic_bone_orientation=False, ignore_leaf_bones=False)
    pts = []
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        co = np.empty(len(ob.data.vertices) * 3)
        ob.data.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        mw = np.array(ob.matrix_world)
        pts.append(co @ mw[:3, :3].T + mw[:3, 3])
    w = np.concatenate(pts) * 100.0                      # m -> cm
    ue = np.stack([w[:, 0], -w[:, 1], w[:, 2]], 1)        # Blender -> Unreal (frente +Y)
    meio = np.abs(ue[:, 0]) < 4.0
    d = {}
    for z0 in np.arange(60.0, 195.0, FAIXA):
        s = (ue[:, 2] >= z0) & (ue[:, 2] < z0 + FAIXA)
        if not (s & meio).any():
            continue
        d['%d' % z0] = {'y_costas_meio': round(float(ue[s & meio, 1].min()), 1),
                        'larg_x': round(float(np.ptp(ue[s, 0])), 1) if s.any() else None}
    res[slug] = d
geral = {}
for slug, d in res.items():
    for z, v in d.items():
        g = geral.setdefault(z, {'y': 0.0, 'peca': ''})
        if v['y_costas_meio'] < g['y']:
            g['y'] = v['y_costas_meio']
            g['peca'] = slug
os.makedirs(RAIZ + 'Saved/SwordHolster', exist_ok=True)
json.dump({'pecas': res, 'geral': geral}, open(RAIZ + 'Saved/SwordHolster/perfil_costas.json', 'w'), indent=1)
for z in sorted(geral, key=float):
    print('COSTAS z=%s y_min=%.1f (%s)' % (z, geral[z]['y'], geral[z]['peca']))
