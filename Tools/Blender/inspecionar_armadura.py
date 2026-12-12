"""Inspeciona as peças da armadura do Kael (GLB do Meshy) e compara com o corpo riggado (sem alterar nada):
    "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P Tools/Blender/inspecionar_armadura.py -- <pasta_pecas> <corpo_rig.glb> <saida.json> [foto.png]
Para cada GLB: malhas, vértices, faces, caixa (m), esqueleto, materiais e imagens. Com foto: renderiza (Workbench) o
corpo em cinza e as peças coloridas na posição em que vieram, de frente e de lado, para ver se já encaixam."""
import json
import os
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
pasta, corpo, saida = a[0], a[1], a[2]
foto = a[3] if len(a) > 3 else None
bpy.ops.wm.read_factory_settings(use_empty=True)


def importar(caminho):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=caminho)
    return [o for o in bpy.data.objects if o not in antes]


def caixa(objs):
    mn, mx = Vector((1e9, 1e9, 1e9)), Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type != 'MESH':
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    return mn, mx


r = {}
corpo_objs = importar(corpo)
mn, mx = caixa(corpo_objs)
r['_corpo'] = {'min': [round(v, 3) for v in mn], 'max': [round(v, 3) for v in mx], 'altura_m': round(mx.z - mn.z, 3)}
for o in corpo_objs:
    o['papel'] = 'corpo'
pecas = {}
for f in sorted(os.listdir(pasta)):
    if not f.lower().endswith('.glb'):
        continue
    objs = importar(os.path.join(pasta, f))
    for o in objs:
        o['papel'] = f
    malhas = [o for o in objs if o.type == 'MESH']
    mn, mx = caixa(malhas)
    pecas[f] = malhas
    r[f] = {
        'malhas': len(malhas),
        'vertices': sum(len(o.data.vertices) for o in malhas),
        'faces': sum(len(o.data.polygons) for o in malhas),
        'esqueleto': any(o.type == 'ARMATURE' for o in objs),
        'min': [round(v, 3) for v in mn], 'max': [round(v, 3) for v in mx],
        'tam_m': [round(v, 3) for v in (mx - mn)],
        'materiais': sorted({s.material.name for o in malhas for s in o.material_slots if s.material}),
        'imagens': sorted({(i.name, i.size[0]) for i in bpy.data.images if i.users} and
                          [f'{i.name}:{i.size[0]}x{i.size[1]}' for i in bpy.data.images if i.users]),
    }
json.dump(r, open(saida, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

if foto:
    cores = [(0.85, 0.3, 0.2, 1), (0.2, 0.6, 0.9, 1), (0.3, 0.8, 0.3, 1), (0.9, 0.8, 0.2, 1), (0.7, 0.3, 0.8, 1)]
    for i, (f, malhas) in enumerate(pecas.items()):
        for o in malhas:
            o.color = cores[i % len(cores)]
    for o in corpo_objs:
        if o.type == 'MESH':
            o.color = (0.6, 0.6, 0.6, 1)
    cena = bpy.context.scene
    cena.render.engine = 'BLENDER_WORKBENCH'
    cena.display.shading.color_type = 'OBJECT'
    cena.render.resolution_x, cena.render.resolution_y = 900, 1000
    mn, mx = caixa([o for o in bpy.data.objects if o.type == 'MESH'])
    centro = (mn + mx) / 2
    alt = mx.z - mn.z
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cena.collection.objects.link(cam)
    cena.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = alt * 1.15
    for nome, pos in (('frente', Vector((0, -10, 0))), ('lado', Vector((10, 0, 0)))):
        cam.location = centro + pos
        d = centro - cam.location
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cena.render.filepath = foto.replace('.png', '_%s.png' % nome)
        bpy.ops.render.render(write_still=True)
print('INSPECAO_OK')
