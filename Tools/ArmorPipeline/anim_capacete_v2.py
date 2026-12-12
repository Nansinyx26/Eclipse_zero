"""Animação v2 de colocar/tirar o elmo do Kael v2 (elmo que se MATERIALIZA / EVAPORA), Blender 5.2:
    blender -b -P Tools/ArmorPipeline/anim_capacete_v2.py
Por que v2: a v1 (anim_capacete.py) só tinha as poses "baixo" e "cabeça"; cada osso girava pelo caminho mais curto e os
braços abriam para os lados (em "T") no caminho, levantando o manto. Aqui as mãos sobem e descem PELA FRENTE do peito,
cotovelos para baixo/frente, e seguram os lados do elmo enquanto ele se forma (HelmetFormSeconds = 0,8 s = 24 quadros).
30 quadros/s:
   0 braços abaixados          8 mãos na frente do peito (cotovelos baixos)
  14 mãos nos lados do elmo    <- troca (HelmetSwapFraction = 14/52) e início da formação/evaporação
  26 mãos 1,5 cm mais juntas (aperto)     38 ainda no elmo (fim da formação)
  45 mãos na frente do peito  52 braços abaixados
Corpo: Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx (encaixe_comum). Saída: Data/ArmorPipeline/Kael/Animacoes/A_KaelV2_Elmo_v2.fbx
(não sobrescreve a v1). Imprime ANIM_ELMO_V2 {json}.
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
FIM = 52
sc.frame_start, sc.frame_end = 0, FIM
pb = arm.pose.bones
mwi = arm.matrix_world.inverted()


def zerar():
    for b in pb:
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


zerar()
P = lambda n: ec.ponto_osso(arm, n)  # noqa: E731
# eixos do corpo (mundo): frente pelo pé (foot -> ball), esquerda pelo ombro esquerdo, cima Z
frente = (P('ball_l') - P('foot_l')) + (P('ball_r') - P('foot_r'))   # média dos dois pés (cada um aponta um pouco para fora)
frente.z = 0
frente.normalize()
esq = (P('upperarm_l') - P('upperarm_r'))
esq.z = 0
esq.normalize()
cima = Vector((0, 0, 1))
cab = P('head')
peito = (P('spine_05') + P('neck_01')) * 0.5


def girar_para(nome, dir_mundo):
    bpy.context.view_layer.update()
    b = pb[nome]
    dc = ec.direcao_osso(arm, nome)
    dt = (mwi.to_3x3() @ Vector(dir_mundo)).normalized()
    R = dc.rotation_difference(dt).to_matrix().to_4x4()
    h = b.head.copy()
    b.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ b.matrix
    bpy.context.view_layer.update()


def ik_braco(lado, alvo, polo):
    """Punho (hand) em 'alvo' (mundo), cotovelo para o lado de 'polo' (direção no mundo)."""
    S = P('upperarm_' + lado)
    E0 = P('lowerarm_' + lado)
    W0 = P('hand_' + lado)
    L1, L2 = (E0 - S).length, (W0 - E0).length
    T = Vector(alvo)
    d = min((T - S).length, L1 + L2 - 0.005)
    di = (T - S).normalized()
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    h = math.sqrt(max(L1 * L1 - a * a, 0.0))
    pv = Vector(polo)
    n = (pv - di * pv.dot(di)).normalized()
    E = S + di * a + n * h
    girar_para('upperarm_' + lado, E - S)
    girar_para('lowerarm_' + lado, T - P('lowerarm_' + lado))
    girar_para('hand_' + lado, (T - P('lowerarm_' + lado)).normalized())
    return (P('hand_' + lado) - T).length


def ponto(base, dx_esq, dy_frente, dz):
    return base + esq * dx_esq + frente * dy_frente + cima * dz


# alvos por lado (s = +1 esquerda, -1 direita) e polos do cotovelo
def poses(s):
    return {
        # igual à v1: mãos ao lado da coxa (a pose de ligação do MetaHuman é em "A", braços a 45°)
        'baixo': (Vector((0.24 * s, -0.02, 0.98)), Vector((0.6 * s, 0.6, 0.2))),
        'peito': (ponto(peito, s * 0.13, 0.30, -0.02), esq * s * 0.5 - cima * 1.0 + frente * 0.2),
        'cabeca': (ponto(cab, s * 0.16, 0.03, 0.07), esq * s * 0.8 - cima * 0.6 + frente * 0.5),
        'aperto': (ponto(cab, s * 0.145, 0.03, 0.075), esq * s * 0.8 - cima * 0.6 + frente * 0.5),
    }


ossos_chave = [n for n in pb.keys() if any(n.startswith(p) for p in ('upperarm_', 'lowerarm_', 'hand_', 'head', 'neck_', 'spine_05'))
               and (n[-2:] in ('_l', '_r') or n in ('head', 'neck_01', 'neck_02', 'spine_05'))]
erros = {}


def aplicar(nome, cabeca_graus=0.0, quadro=0):
    zerar()
    if True:
        for lado, s in (('l', 1), ('r', -1)):
            alvo, polo = poses(s)[nome]
            erros['%s_%d' % (lado, quadro)] = round(ik_braco(lado, alvo, polo) * 100, 2)
    if cabeca_graus:
        b = pb['head']
        b.rotation_mode = 'QUATERNION'
        eixo = (b.bone.matrix_local.to_3x3().inverted() @ (mwi.to_3x3() @ esq)).normalized()
        b.rotation_quaternion = Quaternion(eixo, math.radians(cabeca_graus))   # queixo um pouco para baixo
    bpy.context.view_layer.update()


def chave(quadro):
    for n in ossos_chave:
        b = pb[n]
        b.rotation_mode = 'QUATERNION'
        b.keyframe_insert('rotation_quaternion', frame=quadro)
        b.keyframe_insert('location', frame=quadro)


arm.animation_data_create()
arm.animation_data.action = bpy.data.actions.new('A_KaelV2_Elmo_v2')
ROTEIRO = ((0, 'baixo', 0), (8, 'peito', 4), (14, 'cabeca', 8), (26, 'aperto', 10), (38, 'cabeca', 8), (45, 'peito', 4),
           (52, 'baixo', 0))
for quadro, pose, graus in ROTEIRO:
    aplicar(pose, graus, quadro)
    chave(quadro)
# meio-termos: confere que os punhos não abrem para os lados no caminho (distância lateral máxima do ombro)
lateral = {}
for f in range(0, FIM + 1):
    sc.frame_set(f)
    bpy.context.view_layer.update()
    for lado, s in (('l', 1), ('r', -1)):
        d = (P('hand_' + lado) - P('upperarm_' + lado)).dot(esq * s)
        lateral[lado] = max(lateral.get(lado, -9), d)
sc.frame_set(0)
r = {'quadros': FIM + 1, 'fps': 30, 'troca_fracao': round(14 / FIM, 3), 'erro_ik_cm': erros,
     'punho_mais_aberto_cm': {k: round(v * 100, 1) for k, v in lateral.items()},
     'frente': [round(v, 3) for v in frente], 'esquerda': [round(v, 3) for v in esq]}
arm.name = 'Armature'
arm.data.name = 'Armature'
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
fbx = SAI + 'A_KaelV2_Elmo_v2.fbx'
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={'ARMATURE'}, add_leaf_bones=False, bake_anim=True,
                         bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
                         bake_anim_step=1.0, bake_anim_simplify_factor=0.0, use_armature_deform_only=False)
r['fbx'] = fbx
r['kb'] = round(os.path.getsize(fbx) / 1024)
print('ANIM_ELMO_V2 ' + json.dumps(r))
