"""Cria o esqueleto dos dedos nas mãos do corpo riggado do Kael (sem alterar o original):
    "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P Tools/Blender/rig_dedos_corpo.py -- <rig.glb> <saida.glb> <pasta_fotos>
O kael_rig tem 1 osso por mão (dedos sem peso próprio: não fecham na espada). Para cada mão:
- vértices da mão = peso dominante em hand_<l|r>; dedos = os que estão além de 42 % do comprimento da mão;
- 5 grupos (k-means no plano perpendicular ao eixo da mão); polegar = grupo mais deslocado na direção da palma;
  os outros ordenados pela distância ao polegar (indicador, médio, anelar, mínimo);
- 3 falanges por dedo com os nomes do manequim UE5 (thumb_01_l … pinky_03_r), os mesmos que já estão no esqueleto
  do Kael na Unreal; cada vértice do dedo passa para a falange da sua altura (mistura com a mão perto do nó);
- fotos da mão esquerda aberta e com os dedos dobrados 60° (prova). Imprime RIG_DEDOS {json}."""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
entrada, saida, fotos = [os.path.abspath(x) for x in a[:3]]
os.makedirs(fotos, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=entrada)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
corpo = next(o for o in bpy.data.objects if o.type == 'MESH')
DEDOS = ['thumb', 'index', 'middle', 'ring', 'pinky']
rel = {}


def junta(n, cauda=False):
    b = arm.data.bones[n]
    return arm.matrix_world @ (b.tail_local if cauda else b.head_local)


def kmeans(pts, k, it=30):
    random.seed(7)
    cs = sorted(pts, key=lambda p: p.x)
    cs = [cs[int(i * (len(cs) - 1) / (k - 1))] for i in range(k)]
    for _ in range(it):
        g = [[] for _ in range(k)]
        for p in pts:
            g[min(range(k), key=lambda i: (p - cs[i]).length_squared)].append(p)
        cs = [sum(x, Vector((0, 0))) / len(x) if x else cs[i] for i, x in enumerate(g)]
    return cs


mw = corpo.matrix_world
idx = {g.name: g.index for g in corpo.vertex_groups}
for lado in ('l', 'r'):
    H, T = junta('hand_' + lado), junta('hand_' + lado, True)
    eixo = (T - H).normalized()
    gi = idx['hand_' + lado]
    vs = []
    for v in corpo.data.vertices:
        tot = sum(g.weight for g in v.groups)
        wm = sum(g.weight for g in v.groups if g.group == gi)
        if tot > 0 and wm / tot > 0.5:
            vs.append(v)
    pts_all = [(v, mw @ v.co) for v in vs]
    comp = max((p - H).dot(eixo) for _, p in pts_all)          # comprimento real da mão (até a ponta do dedo maior)
    w0 = Vector((0, 1, 0))
    w = (w0 - eixo * eixo.dot(w0)).normalized()
    n = eixo.cross(w)
    dedo = [(v, (p - H).dot(eixo), Vector(((p - H).dot(w), (p - H).dot(n)))) for v, p in pts_all if (p - H).dot(eixo) > 0.42 * comp]
    if len(dedo) < 100:
        rel[lado] = 'poucos vértices de dedo: %d' % len(dedo)
        continue
    cs = kmeans([q for _, _, q in dedo], 5)
    grupos = {i: [] for i in range(5)}
    for v, t, q in dedo:
        grupos[min(range(5), key=lambda i: (q - cs[i]).length_squared)].append((v, t, q))
    med = sum(c.y for c in cs) / 5
    pol = max(range(5), key=lambda i: abs(cs[i].y - med))
    ordem = [pol] + sorted([i for i in range(5) if i != pol], key=lambda i: abs(cs[i].x - cs[pol].x))
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    inv = arm.matrix_world.inverted()
    info = {}
    faixas = {}
    for nome, gi_ in zip(DEDOS, ordem):
        g = grupos[gi_]
        if len(g) < 20:
            continue
        t0, t1 = min(t for _, t, _ in g), max(t for _, t, _ in g)
        if nome == 'thumb':
            t0 = max(0.15 * comp, t0 - 0.2 * comp)
        cortes = [t0, t0 + (t1 - t0) * 0.45, t0 + (t1 - t0) * 0.75, t1]

        def ponto(t, g=g, t0=t0, t1=t1, gi_=gi_):
            perto = [q for _, tt, q in g if abs(tt - t) < (t1 - t0) * 0.12] or [cs[gi_]]
            c = sum(perto, Vector((0, 0))) / len(perto)
            return H + eixo * t + w * c.x + n * c.y
        pai = eb['hand_' + lado]
        for k in range(3):
            nb = '%s_0%d_%s' % (nome, k + 1, lado)
            if nb in eb:
                eb.remove(eb[nb])
            b = eb.new(nb)
            b.head, b.tail = inv @ ponto(cortes[k]), inv @ ponto(cortes[k + 1])
            if (b.tail - b.head).length < 0.004:
                b.tail = b.head + (inv.to_3x3() @ eixo) * 0.01
            b.parent = pai
            b.use_connect = k > 0
            pai = b
        faixas[nome] = (gi_, t0, t1)
        info[nome] = {'vertices': len(g), 'comp_cm': round((t1 - t0) * 100, 1)}
    bpy.ops.object.mode_set(mode='OBJECT')
    mao = corpo.vertex_groups['hand_' + lado]
    for nome, (gi_, t0, t1) in faixas.items():
        vgs = [corpo.vertex_groups.get('%s_0%d_%s' % (nome, k + 1, lado)) or corpo.vertex_groups.new(name='%s_0%d_%s' % (nome, k + 1, lado))
               for k in range(3)]
        for v, t, _ in grupos[gi_]:
            u = (t - t0) / max(1e-5, t1 - t0)
            k = 0 if u < 0.45 else (1 if u < 0.75 else 2)
            for gr in corpo.vertex_groups:
                try:
                    gr.remove([v.index])
                except RuntimeError:
                    pass
            if k == 0 and u < 0.15:
                f = u / 0.15
                vgs[0].add([v.index], f, 'REPLACE')
                mao.add([v.index], 1 - f, 'REPLACE')
            else:
                vgs[k].add([v.index], 1.0, 'REPLACE')
    rel[lado] = info

# fotos da mão esquerda: aberta e dobrada (rotação local X de 60° nas falanges)
cena = bpy.context.scene
cena.render.engine = 'BLENDER_WORKBENCH'
cena.display.shading.light = 'STUDIO'
cena.display.shading.color_type = 'TEXTURE'
cena.render.resolution_x, cena.render.resolution_y = 600, 600
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cena.collection.objects.link(cam)
cena.camera = cam
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 0.3
H, T = junta('hand_l'), junta('hand_l', True)
c = H + (T - H).normalized() * 0.06          # 6 cm além do punho: a mão inteira no quadro
for nome, d in (('dorso', Vector((1, -0.4, 0))), ('palma', Vector((-1, -0.4, 0)))):
    cam.location = c + d.normalized() * 2
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for estado, ang in (('aberta', 0), ('dobrada', 60)):
        for pb in arm.pose.bones:
            if pb.name.split('_')[0] in DEDOS:
                pb.rotation_mode = 'XYZ'
                pb.rotation_euler = (math.radians(ang), 0, 0)
        bpy.context.view_layer.update()
        cena.render.filepath = os.path.join(fotos, 'dedos_%s_%s.png' % (estado, nome))
        bpy.ops.render.render(write_still=True)
for pb in arm.pose.bones:
    pb.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
bpy.data.objects.remove(cam)
bpy.ops.export_scene.gltf(filepath=saida, export_format='GLB', export_image_format='AUTO')
rel['saida'] = saida
print('RIG_DEDOS ' + json.dumps(rel, ensure_ascii=False))
