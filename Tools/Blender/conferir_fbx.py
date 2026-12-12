"""Confere um FBX de armadura vestida (pesos e UV) no Blender sem janela:
    blender.exe -b -P Tools/Blender/conferir_fbx.py -- <armadura.fbx> <foto.png> [textura_png]
Abaixa os dois braços (upperarm 60 graus) e dobra um cotovelo, renderiza de frente com textura e imprime
CONFERIR {json} com UVs, grupos e quanto os vértices dos braços se moveram (0 = pesos não pegaram).
"""
import json
import math
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
FBX, FOTO = a[0], a[1]
TEX = a[2] if len(a) > 2 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX, automatic_bone_orientation=False, ignore_leaf_bones=False)
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
m = next(o for o in bpy.context.scene.objects if o.type == 'MESH')
r = {'uv': [u.name for u in m.data.uv_layers], 'grupos': len(m.vertex_groups), 'vertices': len(m.data.vertices),
     'materiais': [s.material.name if s.material else None for s in m.material_slots],
     'imagens': [i.name for i in bpy.data.images]}
dg = bpy.context.evaluated_depsgraph_get()
antes = [v.co.copy() for v in m.evaluated_get(dg).data.vertices]
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
for s, sinal in (('l', 1), ('r', -1)):
    pb = arm.pose.bones.get('upperarm_' + s)
    if pb:
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0, 0, math.radians(60) * sinal)
pb = arm.pose.bones.get('lowerarm_l')
if pb:
    pb.rotation_mode = 'XYZ'
    pb.rotation_euler = (0, 0, math.radians(-70))
bpy.ops.object.mode_set(mode='OBJECT')
dg = bpy.context.evaluated_depsgraph_get()
depois = [v.co.copy() for v in m.evaluated_get(dg).data.vertices]
mov = sorted((d - b).length for d, b in zip(depois, antes))
r['mov_max'] = round(mov[-1], 4)
r['mov_p90'] = round(mov[int(len(mov) * 0.9)], 4)
r['movidos'] = sum(1 for x in mov if x > 1e-4)
if TEX:
    img = bpy.data.images.load(TEX)
    mat = bpy.data.materials.new('conf')
    mat.use_nodes = True
    t = mat.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = img
    mat.node_tree.links.new(t.outputs[0], mat.node_tree.nodes['Principled BSDF'].inputs[0])
    m.data.materials.clear()
    m.data.materials.append(mat)
cena = bpy.context.scene
cena.render.engine = 'BLENDER_WORKBENCH'
cena.render.resolution_x, cena.render.resolution_y = 800, 1100
cena.display.shading.light = 'STUDIO'
cena.display.shading.color_type = 'TEXTURE'
cam_d = bpy.data.cameras.new('cam')
cam_d.type = 'ORTHO'
mn = Vector([min(v[i] for v in [m.matrix_world @ x for x in depois[::50]]) for i in range(3)])
mx = Vector([max(v[i] for v in [m.matrix_world @ x for x in depois[::50]]) for i in range(3)])
c = (mn + mx) / 2
cam_d.ortho_scale = max(mx - mn) * 1.1
cam = bpy.data.objects.new('cam', cam_d)
cena.collection.objects.link(cam)
# frente do corpo: lado para onde aponta o pé (ball - foot)
f = (arm.matrix_world @ arm.data.bones['ball_l'].head_local) - (arm.matrix_world @ arm.data.bones['foot_l'].head_local)
f.z = 0
f.normalize()
cam.location = c + f * 5
cam.rotation_euler = (-f).to_track_quat('-Z', 'Y').to_euler()
cena.camera = cam
cena.render.filepath = FOTO
bpy.ops.render.render(write_still=True)
print('CONFERIR ' + json.dumps(r))
