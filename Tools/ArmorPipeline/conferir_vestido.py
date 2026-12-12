"""Confere as peças exportadas (FBX com pesos) sobre o corpo do Kael v2, parado e numa pose (Blender 5.2, só leitura):
    blender -b -P Tools/ArmorPipeline/conferir_vestido.py -- <slug> [slug ...]
Importa Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx e Data/ArmorPipeline/Kael/<slug>/SKM_Kael_<slug>.fbx; cada peça é
religada à armadura do corpo (mesmos nomes de osso) e renderizada em pose A e numa pose de teste (braços abaixados,
perna esquerda à frente, tronco girado), para ver se os pesos acompanham.
Saída: Saved/ArmorPipeline/conferir/{a,pose}_{frente,tres_quartos,lado,costas}.png. Imprime CONFERIR {json}.
"""
import json
import math
import os
import sys

import bpy

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
SAI = RAIZ + 'Saved/ArmorPipeline/conferir/'
os.makedirs(SAI, exist_ok=True)
slugs = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=RAIZ + 'Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx', automatic_bone_orientation=False,
                         ignore_leaf_bones=False)
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
corpo = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
pele = bpy.data.materials.new('pele')
pele.diffuse_color = (0.78, 0.58, 0.48, 1)
corpo.data.materials.clear()
corpo.data.materials.append(pele)
r = {'pecas': {}}
for s in slugs:
    antes = set(bpy.context.scene.objects)
    bpy.ops.import_scene.fbx(filepath=RAIZ + 'Data/ArmorPipeline/Kael/%s/SKM_Kael_%s.fbx' % (s, s),
                             automatic_bone_orientation=False, ignore_leaf_bones=False)
    novos = [o for o in bpy.context.scene.objects if o not in antes]
    for o in novos:
        if o.type == 'MESH':
            mw = o.matrix_world.copy()
            o.parent = arm
            o.matrix_world = mw
            for m in o.modifiers:
                if m.type == 'ARMATURE':
                    m.object = arm
            r['pecas'][s] = {'tris': len(o.data.polygons), 'grupos': len(o.vertex_groups)}
    for o in novos:
        if o.type == 'ARMATURE':
            bpy.data.objects.remove(o, do_unlink=True)

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x, sc.render.resolution_y = 800, 1100
sc.world = bpy.data.worlds.new('w')
sc.world.color = (0.12, 0.12, 0.14)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 2.1
cam.data.clip_start, cam.data.clip_end = 0.01, 30
sc.camera = cam


def fotos(prefixo):
    for vista, ang in (('frente', 0), ('tres_quartos', 35), ('lado', 90), ('costas', 180)):
        a = math.radians(ang)
        cam.location = (5 * math.sin(a), -5 * math.cos(a), 0.95)
        cam.rotation_euler = (math.radians(90), 0, a)
        sc.render.filepath = SAI + '%s_%s.png' % (prefixo, vista)
        bpy.ops.render.render(write_still=True)


fotos('a')
# pose de teste: rotações no espaço da armadura em volta de eixos do mundo (independe da orientação local dos ossos)
from mathutils import Matrix, Quaternion, Vector  # noqa: E402


def girar(osso, eixo, graus):
    pb = arm.pose.bones[osso]
    b = arm.data.bones[osso]
    loc = (b.matrix_local.to_3x3().inverted() @ Vector(eixo)).normalized()
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Quaternion(loc, math.radians(graus)) @ pb.rotation_quaternion


girar('upperarm_l', (0, 1, 0), 35)
girar('upperarm_r', (0, 1, 0), -35)
girar('lowerarm_l', (1, 0, 0), 40)
girar('thigh_l', (1, 0, 0), 30)
girar('calf_l', (1, 0, 0), -45)
girar('spine_03', (0, 0, 1), 20)
bpy.context.view_layer.update()
fotos('pose')
print('CONFERIR ' + json.dumps(r))
