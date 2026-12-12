"""Auditoria dos pesos (skin) das peças do Kael v2 (Blender 5.2, só leitura dos FBX exportados):
    blender -b -P Tools/ArmorPipeline/auditar_pesos.py -- [slug ...]
Para cada Data/ArmorPipeline/Kael/<slug>/SKM_Kael_<slug>.fbx (amostra de 1 a cada PASSO vértices):
- influências por vértice (peso > 0,01): média e máximo; fração de vértices "misturados" (maior peso < 0,9);
- ossos dominantes (fração de vértices em que o osso é o maior peso);
- ossos de braço/perna em peças de tronco (o peitoral seguir o braço deforma a placa).
Imprime PESOS {json} e grava Saved/ArmorPipeline/auditoria_pesos.json.
"""
import json
import os
import sys
from collections import Counter

import bpy

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
BASE = RAIZ + 'Data/ArmorPipeline/Kael/'
PASSO = 20
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
slugs = args or sorted(d for d in os.listdir(BASE) if os.path.isfile(BASE + d + '/SKM_Kael_' + d + '.fbx'))
res = {}
for slug in slugs:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=BASE + slug + '/SKM_Kael_' + slug + '.fbx', automatic_bone_orientation=False,
                             ignore_leaf_bones=False)
    malhas = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    r = {'objetos': len(malhas), 'tris': 0}
    infl, mist, n = [], 0, 0
    dom = Counter()
    toca = Counter()
    for o in malhas:
        me = o.data
        r['tris'] += sum(len(p.vertices) - 2 for p in me.polygons)
        nomes = {g.index: g.name for g in o.vertex_groups}
        for i in range(0, len(me.vertices), PASSO):
            gs = [(nomes[g.group], g.weight) for g in me.vertices[i].groups if g.weight > 0.01]
            if not gs:
                dom['(sem peso)'] += 1
                n += 1
                continue
            gs.sort(key=lambda x: -x[1])
            infl.append(len(gs))
            if gs[0][1] < 0.9:
                mist += 1
            dom[gs[0][0]] += 1
            for b, _w in gs:
                toca[b] += 1
            n += 1
    r['amostra'] = n
    r['infl_media'] = round(sum(infl) / max(len(infl), 1), 2)
    r['infl_max'] = max(infl) if infl else 0
    r['misturados_pct'] = round(100.0 * mist / max(n, 1), 1)
    r['dominantes'] = {k: round(100.0 * v / n, 1) for k, v in dom.most_common(12)}
    r['n_ossos_tocam'] = len(toca)
    membros = ('upperarm', 'lowerarm', 'hand', 'thigh', 'calf', 'foot', 'ball', 'neck', 'head', 'clavicle')
    r['tocam_membros_pct'] = {k: round(100.0 * v / n, 1) for k, v in toca.most_common() if k.split('_')[0] in membros}
    res[slug] = r
    print('PECA %s %s' % (slug, json.dumps(r)))
os.makedirs(RAIZ + 'Saved/ArmorPipeline', exist_ok=True)
json.dump(res, open(RAIZ + 'Saved/ArmorPipeline/auditoria_pesos.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('PESOS ' + json.dumps(res))
