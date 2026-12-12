"""Fotos de perto das mãos de um GLB riggado (sem alterar nada):
    "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P Tools/Blender/foto_maos.py -- <rig.glb> <pasta_fotos>
Mão esquerda e direita, de fora (dorso) e de dentro (palma), Workbench com textura. Imprime FOTO_MAOS {json}."""
import json
import os
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
glb, pasta = os.path.abspath(a[0]), os.path.abspath(a[1])
os.makedirs(pasta, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
cena = bpy.context.scene
cena.render.engine = 'BLENDER_WORKBENCH'
cena.display.shading.light = 'STUDIO'
cena.display.shading.color_type = 'TEXTURE'
cena.render.resolution_x, cena.render.resolution_y = 600, 600
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cena.collection.objects.link(cam)
cena.camera = cam
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 0.28
r = []
for lado, s in (('l', 1), ('r', -1)):
    b = arm.data.bones.get('hand_' + lado)
    H = arm.matrix_world @ b.head_local
    T = arm.matrix_world @ b.tail_local
    c = (H + T) / 2 + (T - H).normalized() * 0.05
    for nome, d in (('fora', Vector((s, -0.3, 0))), ('dentro', Vector((-s, -0.3, 0)))):
        cam.location = c + d.normalized() * 2
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cena.render.filepath = os.path.join(pasta, 'mao_%s_%s.png' % (lado, nome))
        bpy.ops.render.render(write_still=True)
        r.append(os.path.basename(cena.render.filepath))
print('FOTO_MAOS ' + json.dumps(r))
