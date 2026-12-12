"""Animação de colocar/tirar o elmo do Kael v2 no esqueleto do MetaHuman (Blender 5.2):
    blender -b -P Tools/ArmorPipeline/anim_capacete.py
Corpo: Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx. 30 quadros/s:
  0  braços abaixados (ao lado do corpo, cotovelo levemente dobrado)
  12 mãos dos lados da cabeça (segurando o elmo)  — o jogo troca o elmo em ~45% (HelmetSwapFraction)
  20 mãos ainda na cabeça
  34 braços abaixados de novo
Cotovelo por IK analítico de dois ossos (polo para fora e para trás). Cabeça inclina um pouco no meio.
Saída: Data/ArmorPipeline/Kael/Animacoes/A_KaelV2_Elmo.fbx (só a armadura, raiz 'Armature'). Imprime ANIM_ELMO {json}.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import encaixe_comum as ec  # noqa: E402

SAI = ec.RAIZ + 'Data/ArmorPipeline/Kael/Animacoes/'
os.makedirs(SAI, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
arm, corpo = ec.importar_corpo()
bpy.data.objects.remove(corpo, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 30
sc.frame_start, sc.frame_end = 0, 34
pb = arm.pose.bones
mw = arm.matrix_world
mwi = mw.inverted()


def zerar():
    for b in pb:
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


def girar_para(nome, dir_mundo):
    """Gira o osso (espaço da armadura) para a direção dada no mundo (pela junta seguinte, como encaixe_comum)."""
    bpy.context.view_layer.update()
    b = pb[nome]
    dc = ec.direcao_osso(arm, nome)
    dt = (mwi.to_3x3() @ Vector(dir_mundo)).normalized()
    R = dc.rotation_difference(dt).to_matrix().to_4x4()
    h = b.head.copy()
    b.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ b.matrix
    bpy.context.view_layer.update()


def ik_braco(lado, alvo, polo):
    """Põe o punho (hand) em 'alvo' (mundo) com o cotovelo para o lado de 'polo'."""
    S = ec.ponto_osso(arm, 'upperarm_' + lado)
    E0 = ec.ponto_osso(arm, 'lowerarm_' + lado)
    W0 = ec.ponto_osso(arm, 'hand_' + lado)
    L1, L2 = (E0 - S).length, (W0 - E0).length
    T = Vector(alvo)
    d = min((T - S).length, L1 + L2 - 0.005)
    di = (T - S).normalized()
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    h = math.sqrt(max(L1 * L1 - a * a, 0.0))
    P = Vector(polo)
    n = (P - di * P.dot(di)).normalized()
    E = S + di * a + n * h
    girar_para('upperarm_' + lado, E - S)
    E1 = ec.ponto_osso(arm, 'lowerarm_' + lado)
    girar_para('lowerarm_' + lado, T - E1)
    girar_para('hand_' + lado, (T - E1).normalized())


cab = ec.ponto_osso(arm, 'head')
POSES = {
    'baixo': {'l': ((0.24, -0.02, 0.98), (0.6, 0.6, 0.2)), 'r': ((-0.24, -0.02, 0.98), (-0.6, 0.6, 0.2)), 'cabeca': 0},
    'cabeca': {'l': ((0.14, cab.y - 0.03, cab.z + 0.09), (0.9, 0.35, -0.6)),
               'r': ((-0.14, cab.y - 0.03, cab.z + 0.09), (-0.9, 0.35, -0.6)), 'cabeca': 12},
}
ossos_chave = [n for n in pb.keys() if any(n.startswith(p) for p in ('upperarm_', 'lowerarm_', 'hand_', 'head', 'neck_'))
               and n[-2:] in ('_l', '_r', 'ad', '01', '02')]


def aplicar(nome_pose):
    zerar()
    p = POSES[nome_pose]
    for lado in ('l', 'r'):
        ik_braco(lado, *p[lado])
    if p['cabeca']:
        b = pb['head']
        b.rotation_mode = 'QUATERNION'
        eixo = (b.bone.matrix_local.to_3x3().inverted() @ (mwi.to_3x3() @ Vector((1, 0, 0)))).normalized()
        b.rotation_quaternion = Quaternion(eixo, math.radians(p['cabeca']))   # queixo um pouco para baixo
    bpy.context.view_layer.update()


def chave(quadro):
    for n in ossos_chave:
        b = pb[n]
        b.rotation_mode = 'QUATERNION'
        b.keyframe_insert('rotation_quaternion', frame=quadro)
        b.keyframe_insert('location', frame=quadro)


arm.animation_data_create()
arm.animation_data.action = bpy.data.actions.new('A_KaelV2_Elmo')
for quadro, pose in ((0, 'baixo'), (12, 'cabeca'), (20, 'cabeca'), (34, 'baixo')):
    aplicar(pose)
    chave(quadro)
r = {'ossos_com_chave': len(ossos_chave), 'quadros': 35, 'fps': 30}
# confere: punho esquerdo no quadro 12 perto do alvo
sc.frame_set(12)
bpy.context.view_layer.update()
r['punho_l_q12'] = [round(v, 3) for v in ec.ponto_osso(arm, 'hand_l')]
r['alvo_l'] = [round(v, 3) for v in POSES['cabeca']['l'][0]]
sc.frame_set(0)
arm.name = 'Armature'
arm.data.name = 'Armature'
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
fbx = SAI + 'A_KaelV2_Elmo.fbx'
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={'ARMATURE'}, add_leaf_bones=False, bake_anim=True,
                         bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
                         bake_anim_step=1.0, bake_anim_simplify_factor=0.0, use_armature_deform_only=False)
r['fbx'] = fbx
r['kb'] = round(os.path.getsize(fbx) / 1024)
print('ANIM_ELMO ' + json.dumps(r))
