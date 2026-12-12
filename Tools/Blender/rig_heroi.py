"""Rigging automático de um herói do Eclipse Zero (GLB do Meshy, sem esqueleto) no Blender sem janela.

Uso:
  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P Tools/Blender/rig_heroi.py -- <entrada.glb> <saida.glb> [voxel_m]
      [--mao <z0> <z1>]   faixa da altura (fração) onde procurar as mãos (padrão 0.30 0.75; pose T: 0.30 0.85)
      [--poses]           grava as poses "sentado" e "deitado" (moradores: o pacote do manequim não tem essas)

- Lê o GLB original (não altera o arquivo) e grava um GLB NOVO com esqueleto e pesos.
- Esqueleto com os nomes do manequim da UE5 (root, pelvis, spine_01..03, neck_01, head, clavicle/upperarm/
  lowerarm/hand, thigh/calf/foot/ball _l/_r): o IK Retargeter da Unreal mapeia as cadeias sozinho.
- Juntas posicionadas pelas medidas da própria malha (mãos pelos extremos laterais, resto por proporção da altura).
- Pesos: "pesos automáticos" numa cópia fechada da malha (remalha por voxels) transferidos para a malha real,
  o mesmo princípio de tools/blender/corpo_pose_a.py do original (o GLB do Meshy não é fechado).
- Imprime RIG_RESULTADO {json} com as medidas e as juntas.
"""
import json
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
ENTRADA, SAIDA = args[0], args[1]
VOXEL = float(args[2]) if len(args) > 2 and not args[2].startswith('--') else 0.012
FAIXA_MAO = (float(args[args.index('--mao') + 1]), float(args[args.index('--mao') + 2])) if '--mao' in args else (0.30, 0.75)
POSES = '--poses' in args

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=ENTRADA)
malhas = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in bpy.context.scene.objects:
    o.select_set(o in malhas)
bpy.context.view_layer.objects.active = malhas[0]
if len(malhas) > 1:
    bpy.ops.object.join()
corpo = bpy.context.view_layer.objects.active
corpo.name = 'corpo'
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# Pés no chão, centro em x/y = 0 (no Blender a frente do modelo é -Y)
vs = [corpo.matrix_world @ v.co for v in corpo.data.vertices]
minz = min(v.z for v in vs)
cx = (min(v.x for v in vs) + max(v.x for v in vs)) / 2
cy = (min(v.y for v in vs) + max(v.y for v in vs)) / 2
for v in corpo.data.vertices:
    v.co -= Vector((cx, cy, minz))
vs = [v.co.copy() for v in corpo.data.vertices]
H = max(v.z for v in vs)


def faixa(z0, z1):
    return [v for v in vs if z0 * H <= v.z <= z1 * H]


def y_medio(z0, z1):
    f = faixa(z0, z1)
    return sum(v.y for v in f) / max(1, len(f))


# Mãos: pontos mais laterais entre 30% e 75% da altura (pose A do Meshy)
braco = faixa(*FAIXA_MAO)
mao_l = max(braco, key=lambda v: v.x)   # +X = lado esquerdo do personagem (frente -Y)
mao_r = min(braco, key=lambda v: v.x)

yc = y_medio(0.45, 0.85)
J = {
    'root': Vector((0, 0, 0)),
    'pelvis': Vector((0, yc, 0.53 * H)),
    'spine_01': Vector((0, yc, 0.58 * H)),
    'spine_02': Vector((0, yc, 0.65 * H)),
    'spine_03': Vector((0, yc, 0.72 * H)),
    'neck_01': Vector((0, y_medio(0.82, 0.86), 0.835 * H)),
    'head': Vector((0, y_medio(0.86, 0.9), 0.875 * H)),
    'head_end': Vector((0, y_medio(0.9, 1.0), 1.0 * H)),
}
for lado, sx, mao in (('l', 1, mao_l), ('r', -1, mao_r)):
    ombro = Vector((sx * 0.105 * H, yc, 0.81 * H))
    m = Vector((mao.x - sx * 0.02 * H, mao.y, mao.z + 0.03 * H))   # punho um pouco acima da ponta da mão
    J['clavicle_' + lado] = Vector((sx * 0.02 * H, yc, 0.80 * H))
    J['upperarm_' + lado] = ombro
    J['lowerarm_' + lado] = (ombro + m) / 2 + Vector((0, 0.015 * H, 0))   # cotovelo levemente para trás
    J['hand_' + lado] = m
    J['hand_end_' + lado] = m + (m - ombro).normalized() * 0.09 * H
    J['thigh_' + lado] = Vector((sx * 0.055 * H, yc, 0.50 * H))
    J['calf_' + lado] = Vector((sx * 0.06 * H, yc - 0.01 * H, 0.27 * H))
    J['foot_' + lado] = Vector((sx * 0.065 * H, yc + 0.01 * H, 0.045 * H))
    J['ball_' + lado] = Vector((sx * 0.07 * H, yc - 0.065 * H, 0.012 * H))
    J['ball_end_' + lado] = Vector((sx * 0.07 * H, yc - 0.11 * H, 0.012 * H))

# (osso, pai, ponta)
OSSOS = [
    ('root', None, Vector((0, -0.1 * H, 0))),
    ('pelvis', 'root', 'spine_01'), ('spine_01', 'pelvis', 'spine_02'), ('spine_02', 'spine_01', 'spine_03'),
    ('spine_03', 'spine_02', 'neck_01'), ('neck_01', 'spine_03', 'head'), ('head', 'neck_01', 'head_end'),
]
for l in ('l', 'r'):
    OSSOS += [
        ('clavicle_' + l, 'spine_03', 'upperarm_' + l), ('upperarm_' + l, 'clavicle_' + l, 'lowerarm_' + l),
        ('lowerarm_' + l, 'upperarm_' + l, 'hand_' + l), ('hand_' + l, 'lowerarm_' + l, 'hand_end_' + l),
        ('thigh_' + l, 'pelvis', 'calf_' + l), ('calf_' + l, 'thigh_' + l, 'foot_' + l),
        ('foot_' + l, 'calf_' + l, 'ball_' + l), ('ball_' + l, 'foot_' + l, 'ball_end_' + l),
    ]

arm_data = bpy.data.armatures.new('esqueleto')
arm = bpy.data.objects.new('esqueleto', arm_data)
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for nome, pai, ponta in OSSOS:
    b = arm_data.edit_bones.new(nome)
    b.head = J[nome]
    b.tail = J[ponta] if isinstance(ponta, str) else J[nome] + ponta
    if (b.tail - b.head).length < 1e-3:
        b.tail = b.head + Vector((0, 0, 0.02 * H))
for nome, pai, _ in OSSOS:
    if pai:
        arm_data.edit_bones[nome].parent = arm_data.edit_bones[pai]
bpy.ops.object.mode_set(mode='OBJECT')

# Pesos por distância aos ossos (o "bone heat" do Blender falha nos GLB do Meshy, que não são fechados):
# cada vértice segue os 1–2 ossos mais próximos (distância ao segmento), peso ∝ 1/d⁴, normalizado.
import numpy as np

co = np.array([v.co[:] for v in corpo.data.vertices], dtype=np.float64)
deform = [(n, np.array(J[n][:]), np.array((J[p][:] if isinstance(p, str) else (J[n] + p)[:])))
          for n, _, p in OSSOS if n != 'root']
dist = np.empty((len(co), len(deform)))
for i, (_, a, b) in enumerate(deform):
    ab = b - a
    t = np.clip(((co - a) @ ab) / max(ab @ ab, 1e-9), 0.0, 1.0)
    dist[:, i] = np.linalg.norm(co - (a + t[:, None] * ab), axis=1)
ordem = np.argsort(dist, axis=1)
lin = np.arange(len(co))
d1, d2 = dist[lin, ordem[:, 0]], dist[lin, ordem[:, 1]]
w1 = 1.0 / (d1 + 1e-4) ** 4
w2 = np.where(d2 < d1 * 1.6, 1.0 / (d2 + 1e-4) ** 4, 0.0)
soma = w1 + w2
w1, w2 = w1 / soma, w2 / soma
grupos = [corpo.vertex_groups.new(name=n) for n, _, _ in deform]
for vi in range(len(co)):
    grupos[ordem[vi, 0]].add([vi], float(w1[vi]), 'REPLACE')
    if w2[vi] > 0.01:
        grupos[ordem[vi, 1]].add([vi], float(w2[vi]), 'REPLACE')
grupos_proxy = len(grupos)

# Malha presa ao esqueleto
mod = corpo.modifiers.new('esqueleto', 'ARMATURE')
mod.object = arm
corpo.parent = arm

sem_peso = sum(1 for v in corpo.data.vertices if not v.groups)


def gravar_poses():
    """Poses paradas dos moradores (2 quadros cada), no espaço do esqueleto (frente = -Y, cima = +Z).
    sentado: pelve desce o comprimento da coxa, coxas para a frente, canelas para baixo, mãos sobre os joelhos.
    deitado: braços ao longo do corpo, pernas retas (o C++ deita o corpo na cama)."""
    from mathutils import Matrix
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    ossos = arm_data.bones
    coxa = (J['calf_l'] - J['thigh_l']).length
    nomes = []

    def apontar(nome, cabeca, direcao):
        b = ossos[nome]
        rest = b.matrix_local.to_3x3()
        q = (rest @ Vector((0, 1, 0))).rotation_difference(direcao.normalized())
        arm.pose.bones[nome].matrix = Matrix.Translation(cabeca) @ (q.to_matrix() @ rest).to_4x4()
        bpy.context.view_layer.update()
        return cabeca + direcao.normalized() * b.length

    def manter(nome, cabeca):
        b = ossos[nome]
        arm.pose.bones[nome].matrix = Matrix.Translation(cabeca) @ b.matrix_local.to_3x3().to_4x4()
        bpy.context.view_layer.update()
        return cabeca + (b.matrix_local.to_3x3() @ Vector((0, 1, 0))) * b.length

    def nova_acao(nome, montar):
        for pb in arm.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
        acao = bpy.data.actions.new(nome)
        arm.animation_data_create()
        arm.animation_data.action = acao
        montar()
        for quadro in (1, 2):
            for pb in arm.pose.bones:
                pb.keyframe_insert('location', frame=quadro)
                pb.keyframe_insert('rotation_quaternion', frame=quadro)
                pb.keyframe_insert('scale', frame=quadro)
        trilha = arm.animation_data.nla_tracks.new()
        trilha.name = nome
        trilha.strips.new(nome, 1, acao)
        trilha.mute = True   # senão o Blender aplica esta pose de novo enquanto a próxima é montada
        arm.animation_data.action = None
        acao.use_fake_user = True
        nomes.append(nome)

    def sentado():
        desce = Vector((0, 0, -coxa))
        b = ossos['pelvis']
        arm.pose.bones['pelvis'].matrix = Matrix.Translation(desce) @ b.matrix_local
        bpy.context.view_layer.update()
        for l, sx in (('l', 1), ('r', -1)):
            joelho = apontar('thigh_' + l, J['thigh_' + l] + desce, Vector((sx * 0.06, -1, -0.04)))
            tornozelo = apontar('calf_' + l, joelho, Vector((0, 0.06, -1)))
            manter('ball_' + l, manter('foot_' + l, tornozelo))
            cotovelo = apontar('upperarm_' + l, J['upperarm_' + l] + desce, Vector((sx * 0.12, -0.45, -1)))
            punho = apontar('lowerarm_' + l, cotovelo, Vector((-sx * 0.05, -1, -0.45)))
            apontar('hand_' + l, punho, Vector((-sx * 0.05, -1, -0.6)))

    def deitado():
        for l, sx in (('l', 1), ('r', -1)):
            cotovelo = apontar('upperarm_' + l, J['upperarm_' + l], Vector((sx * 0.1, 0.02, -1)))
            punho = apontar('lowerarm_' + l, cotovelo, Vector((sx * 0.04, -0.05, -1)))
            apontar('hand_' + l, punho, Vector((sx * 0.02, -0.05, -1)))

    nova_acao('sentado', sentado)
    nova_acao('deitado', deitado)
    for trilha in arm.animation_data.nla_tracks:
        trilha.mute = False
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.ops.object.mode_set(mode='OBJECT')
    return nomes


poses = gravar_poses() if POSES else []
bpy.ops.object.select_all(action='SELECT')
if poses:
    bpy.ops.export_scene.gltf(filepath=SAIDA, export_format='GLB', export_skins=True, export_animations=True,
                              export_animation_mode='NLA_TRACKS', export_yup=True, export_apply=False)
else:
    bpy.ops.export_scene.gltf(filepath=SAIDA, export_format='GLB', export_skins=True, export_animations=False,
                              export_yup=True, export_apply=False)

print('RIG_RESULTADO ' + json.dumps({
    'altura_m': round(H, 3), 'vertices': len(corpo.data.vertices), 'ossos': len(arm_data.bones),
    'grupos_no_proxy': grupos_proxy, 'grupos_na_malha': len(corpo.vertex_groups), 'vertices_sem_peso': sem_peso,
    'mao_l': [round(c, 3) for c in mao_l], 'mao_r': [round(c, 3) for c in mao_r], 'saida': SAIDA, 'poses': poses,
}))
