"""Teste do esqueleto da mão do corpo MetaHuman do Kael (Blender 5.2, só leitura):
    blender -b -P Tools/ArmorPipeline/teste_mao.py -- [fbx]
Importa o corpo (padrão Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx), fecha a mão esquerda em punho (metacarpos leves,
falanges 01/02/03 de cada dedo e polegar) e gira o antebraço pelo osso de torção, depois renderiza a mão aberta e
fechada com os ossos visíveis: Saved/ArmorPipeline/mao/mao_{aberta,fechada}.png. Imprime MAO_TESTE {json}.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
SAI = RAIZ + 'Saved/ArmorPipeline/mao/'
os.makedirs(SAI, exist_ok=True)
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
fbx = a[0] if a else RAIZ + 'Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
corpo = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
mat = bpy.data.materials.new('pele')
mat.diffuse_color = (0.8, 0.58, 0.47, 1)
corpo.data.materials.clear()
corpo.data.materials.append(mat)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'MATERIAL'
sc.render.resolution_x, sc.render.resolution_y = 900, 700
sc.world = bpy.data.worlds.new('w')
sc.world.color = (0.15, 0.15, 0.17)
sc.render.film_transparent = False
sc.display.shading.show_xray = True
sc.display.shading.xray_alpha = 0.55
pb = arm.pose.bones
mao = arm.matrix_world @ arm.data.bones['hand_l'].head_local
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 60
alvo = mao + Vector((0.07, -0.02, -0.06))
cam.location = alvo + Vector((0.15, -0.45, 0.1))
cam.rotation_euler = (alvo - cam.location).to_track_quat('-Z', 'Y').to_euler()
# ossos como linhas: um objeto de malha com arestas entre cabeça e cauda dos ossos da mão (Workbench não desenha armaduras)


def esqueleto(nome):
    vs, es = [], []
    hand = arm.data.bones['hand_l']
    for b in [hand] + list(hand.children_recursive) + [arm.data.bones['lowerarm_twist_01_l']]:
        if any(s in b.name for s in ('bulge', 'side_', 'half', '_in_', 'pip', 'dip', 'mcp', 'palm', 'slide', '_in_l')):
            continue
        p = arm.pose.bones[b.name]
        h = arm.matrix_world @ p.head
        t = arm.matrix_world @ p.tail
        vs += [h, t]
        es.append((len(vs) - 2, len(vs) - 1))
    me = bpy.data.meshes.new(nome)
    me.from_pydata(vs, es, [])
    ob = bpy.data.objects.new(nome, me)
    sc.collection.objects.link(ob)
    mod = ob.modifiers.new('fio', 'SKIN')
    for v in ob.data.skin_vertices[0].data:
        v.radius = (0.0018, 0.0018)
    m2 = bpy.data.materials.new('osso')
    m2.diffuse_color = (0.1, 0.15, 0.6, 1)
    ob.data.materials.append(m2)
    return ob, len(es)


r = {'fbx': fbx, 'arquivos': []}
ob, r['ossos_desenhados'] = esqueleto('esq_aberta')
sc.render.filepath = SAI + 'mao_aberta.png'
bpy.ops.render.render(write_still=True)
r['arquivos'].append(sc.render.filepath)
bpy.data.objects.remove(ob)
dobra = {'01': 60, '02': 75, '03': 50}
mudados = 0
B = arm.data.bones
eixo = (B['pinky_01_l'].head_local - B['index_01_l'].head_local).normalized()   # linha dos nós dos dedos
palma = B['wrist_inner_l'].head_local


def girar(nome, ang, eixo_arm):
    pbn = pb[nome]
    loc = (B[nome].matrix_local.to_3x3().inverted() @ eixo_arm).normalized()
    pbn.rotation_mode = 'QUATERNION'
    from mathutils import Quaternion
    pbn.rotation_quaternion = Quaternion(loc, math.radians(ang))


def ponta(dedo):
    bpy.context.view_layer.update()
    return arm.pose.bones['%s_03_l' % dedo].tail


# sentido: o que aproxima a ponta do indicador do lado da palma (wrist_inner)
girar('index_01_l', 60, eixo)
d1 = (ponta('index') - palma).length
girar('index_01_l', -60, eixo)
d2 = (ponta('index') - palma).length
sinal = 1 if d1 < d2 else -1
r['sinal'] = sinal
for dedo in ('index', 'middle', 'ring', 'pinky'):
    for f, ang in dobra.items():
        girar('%s_%s_l' % (dedo, f), sinal * ang, eixo)
        mudados += 1
eixo_p = (B['thumb_03_l'].head_local - B['thumb_01_l'].head_local).cross(eixo).normalized()
for f, ang in (('02', 25), ('03', 35)):
    girar('thumb_%s_l' % f, sinal * ang, eixo)
    mudados += 1
bpy.context.view_layer.update()
ob, _ = esqueleto('esq_fechada')
sc.render.filepath = SAI + 'mao_fechada.png'
bpy.ops.render.render(write_still=True)
r['arquivos'].append(sc.render.filepath)
r['ossos_girados'] = mudados
r['ossos_mao_total'] = 1 + len(arm.data.bones['hand_l'].children_recursive)
print('MAO_TESTE ' + json.dumps(r))
