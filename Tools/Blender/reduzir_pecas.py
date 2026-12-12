"""Reduz as peças da armadura do Kael (GLB do Meshy, ~1 milhão de faces cada) para o jogo, sem alterar os originais:
    "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P Tools/Blender/reduzir_pecas.py -- <pasta_pecas> <pasta_saida> [faces=40000] [tex=2048]
Para cada GLB: Decimate (colapso, preserva UVs) até ~faces, texturas reduzidas para tex px, exporta
<pasta_saida>/<peca>.glb e renderiza <pasta_saida>/<peca>_frente.png e _lado.png (Workbench com a textura) para
conferir forma e detalhes. Imprime REDUZIDO {json}."""
import json
import os
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
pasta, saida = os.path.abspath(a[0]), os.path.abspath(a[1])
alvo = int(next((x.split('=')[1] for x in a[2:] if x.startswith('faces=')), 40000))
tex = int(next((x.split('=')[1] for x in a[2:] if x.startswith('tex=')), 2048))
os.makedirs(saida, exist_ok=True)
rel = {}


def foto(objs, base):
    cena = bpy.context.scene
    cena.render.engine = 'BLENDER_WORKBENCH'
    cena.display.shading.light = 'STUDIO'
    cena.display.shading.color_type = 'TEXTURE'
    cena.render.resolution_x, cena.render.resolution_y = 700, 900
    mn, mx = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn, mx = Vector(map(min, mn, w)), Vector(map(max, mx, w))
    centro, tam = (mn + mx) / 2, max(mx - mn)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cena.collection.objects.link(cam)
    cena.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = tam * 1.2
    for nome, d in (('frente', Vector((0, -1, 0))), ('lado', Vector((1, 0, 0)))):
        cam.location = centro + d * tam * 4
        cam.rotation_euler = (centro - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.clip_end = tam * 10
        cena.render.filepath = base + '_%s.png' % nome
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    return [round(v, 4) for v in (mx - mn)]


for f in sorted(os.listdir(pasta)):
    if not f.lower().endswith('.glb'):
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(pasta, f))
    malhas = [o for o in bpy.data.objects if o.type == 'MESH']
    antes = sum(len(o.data.polygons) for o in malhas)
    for o in malhas:
        # o Meshy grava cada triângulo com 3 vértices próprios (3 milhões de vértices para 1 milhão de faces):
        # sem soldar, o Decimate desmancha a superfície em pontos soltos. As UVs ficam (são por canto de face).
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.remove_doubles(threshold=0.00001)
        bpy.ops.object.mode_set(mode='OBJECT')
        n = len(o.data.polygons)
        if n > alvo:
            m = o.modifiers.new('reduzir', 'DECIMATE')
            m.ratio = alvo / n
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=m.name)
    for img in bpy.data.images:
        if img.size[0] > tex:
            img.scale(tex, tex)
    depois = sum(len(o.data.polygons) for o in malhas)
    nome = os.path.splitext(f)[0].replace(' ', '_').replace('(', '').replace(')', '')
    tam = foto(malhas, os.path.join(saida, nome))
    bpy.ops.export_scene.gltf(filepath=os.path.join(saida, nome + '.glb'), export_format='GLB', export_image_format='JPEG',
                              export_jpeg_quality=92)
    rel[nome] = {'faces_antes': antes, 'faces_depois': depois, 'tam_m': tam,
                 'mb': round(os.path.getsize(os.path.join(saida, nome + '.glb')) / 1e6, 1)}
print('REDUZIDO ' + json.dumps(rel, ensure_ascii=False))
