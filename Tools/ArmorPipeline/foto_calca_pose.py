"""Fotos antes × depois da calça sob os tassets numa pose REAL do jogo (Blender 5.2, sem editor):
    blender -b --factory-startup -P Tools/ArmorPipeline/foto_calca_pose.py -- <poses.json> <quadro ex. t2.33> <saida_prefixo>
Posa fantasy_pants (esquerda) e fantasy_pants_fix (direita) + Fantasy_Armor com as matrizes dos ossos gravadas no PIE
(teste_calca_jogo.py) — o mesmo skinning linear de medir_calca_pose.py — e renderiza (Workbench) de lado (coxa levantada) e
de frente. Calça cinza-azulada, armadura dourada; em VERMELHO, a calça onde um ponto dos tassets ficou dentro dela (calça furando a placa).
Saída: <saida_prefixo>_lado.png e _frente.png.
"""
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
a = sys.argv[sys.argv.index('--') + 1:]
POSES, QUADRO, SAIDA = a[0], a[1], a[2]
P = json.load(open(POSES, encoding='utf-8'))
OSSOS = {n: i for i, n in enumerate(P['ossos'])}
bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene
C = np.diag([100.0, -100.0, 100.0])


def mat(t):
    x, y, z, qx, qy, qz, qw, sx, sy, sz = t
    R = np.array([[1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qz * qw), 2 * (qx * qz + qy * qw)],
                  [2 * (qx * qy + qz * qw), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qx * qw)],
                  [2 * (qx * qz - qy * qw), 2 * (qy * qz + qx * qw), 1 - 2 * (qx * qx + qy * qy)]])
    M = np.eye(4)
    M[:3, :3] = R * np.array([sx, sy, sz])
    M[:3, 3] = [x, y, z]
    return M


REF_INV = np.array([np.linalg.inv(mat(t)) for t in P['ref']])
q = [q for q in P['quadros'] if 't%.2f' % q['t'] == QUADRO][0]
MS = np.array([mat(t) for t in q['m']])
S = np.einsum('bij,bjk->bik', MS, REF_INV)


def posada(slug, nome, dx, cor):
    antes = set(cena.objects)
    bpy.ops.import_scene.fbx(filepath=RAIZ + 'Data/ArmorPipeline/Kael/%s/SKM_Kael_%s.fbx' % (slug, slug),
                             automatic_bone_orientation=False, ignore_leaf_bones=False)
    nv = [o for o in cena.objects if o not in antes]
    me = [o for o in nv if o.type == 'MESH'][0]
    n = len(me.data.vertices)
    co = np.empty(n * 3, np.float32)
    me.data.vertices.foreach_get('co', co)
    mw = np.array(me.matrix_world)
    co = (co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]) @ C.T
    gn = {g.index: g.name for g in me.vertex_groups}
    idx = np.zeros((n, 8), np.int32)
    wts = np.zeros((n, 8), np.float32)
    for v in me.data.vertices:
        gs = sorted(((g.weight, gn[g.group]) for g in v.groups if g.weight > 0 and gn[g.group] in OSSOS), reverse=True)[:8]
        for k, (w, b) in enumerate(gs):
            idx[v.index, k] = OSSOS[b]
            wts[v.index, k] = w
    wts /= np.maximum(wts.sum(1, keepdims=True), 1e-9)
    v4 = np.c_[co, np.ones(n)]
    out = np.zeros((n, 3))
    for k in range(8):
        m = wts[:, k] > 0
        if m.any():
            out[m] += wts[m, k, None] * np.einsum('nij,nj->ni', S[idx[m, k]][:, :3, :], v4[m])
    out = out @ np.linalg.inv(C).T                         # volta para metros do Blender (winding original vale)
    out[:, 0] += dx
    nova = me.data.copy()
    nova.vertices.foreach_set('co', out.astype(np.float32).ravel())
    ob = bpy.data.objects.new(nome, nova)
    cena.collection.objects.link(ob)
    at = nova.color_attributes.new('cor', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.tile(np.array(cor, np.float32), n).ravel())
    nova.color_attributes.active_color = at
    for o in nv:
        bpy.data.objects.remove(o)
    return ob, out, co


CALCA = (0.55, 0.6, 0.68, 1)
OURO = (0.95, 0.7, 0.15, 1)
VERMELHO = np.array((0.9, 0.05, 0.05, 1), np.float32)


def marcar(calca, placa):
    """Pinta de vermelho a calça onde um ponto dos tassets (z de repouso < 98 cm) ficou DENTRO dela (calça furando a placa)."""
    ob, pc, _ = calca
    _, pp, rest = placa
    bvh = BVHTree.FromPolygons([Vector(v) for v in pc], [tuple(f.vertices) for f in ob.data.polygons])
    ztopo = float(np.percentile(pc[:, 2], 99.5)) - 0.03
    kd = KDTree(len(pc))
    for i, v in enumerate(pc):
        kd.insert(Vector(v), i)
    kd.balance()
    cores = np.empty(len(pc) * 4, np.float32)
    ob.data.color_attributes['cor'].data.foreach_get('color', cores)
    cores = cores.reshape(-1, 4)
    dentro = 0
    for i in np.nonzero(rest[:, 2] < 98.0)[0][::2]:
        v = Vector(pp[i])
        if v.z > ztopo:
            continue
        loc, nrm, _, _ = bvh.find_nearest(v, 0.2)
        if loc is not None and (v - loc).dot(nrm) < 0:
            dentro += 1
            for _, j, _ in kd.find_range(loc, 0.02):
                cores[j] = VERMELHO
    ob.data.color_attributes['cor'].data.foreach_set('color', cores.ravel())
    return dentro


ca = posada('fantasy_pants', 'antes_calca', -0.5, CALCA)
pla = posada('Fantasy_Armor', 'antes_placas', -0.5, OURO)
cd = posada('fantasy_pants_fix', 'depois_calca', 0.5, CALCA)
pld = posada('Fantasy_Armor', 'depois_placas', 0.5, OURO)
pa = ca[1]
zc = MS[OSSOS['pelvis']][2, 3] / 100.0 - 0.1                    # um pouco abaixo da pelve
lado = 'l' if (MS[OSSOS['calf_l']][2, 3] > MS[OSSOS['calf_r']][2, 3]) else 'r'   # coxa mais levantada
sh = cena.display.shading
cena.render.engine = 'BLENDER_WORKBENCH'
sh.light = 'STUDIO'
sh.color_type = 'VERTEX'
sh.show_cavity = True
cena.render.resolution_x, cena.render.resolution_y = 1600, 900
cena.render.image_settings.file_format = 'PNG'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cena.collection.objects.link(cam)
cena.camera = cam
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 1.9
R = {'quadro': QUADRO, 'coxa_levantada': lado, 'pontos_dentro_antes': marcar(ca, pla), 'pontos_dentro_depois': marcar(cd, pld)}
# frente: o Kael olha para -Y no Blender (Y da Unreal espelhado); câmera em -Y olhando +Y
cam.location = (0.0, -4.0, zc)
cam.rotation_euler = (math.radians(90), 0, 0)
cena.render.filepath = SAIDA + '_frente.png'
bpy.ops.render.render(write_still=True)
# lado: as duas cópias lado a lado precisam ir para Y; reposiciona e olha pelo lado da coxa levantada
s = 1 if lado == 'l' else -1                                     # câmera do lado da coxa levantada (x+ = esquerda)
for ob in cena.objects:
    if ob.type == 'MESH':
        dx = -0.5 if ob.name.startswith('antes') else 0.5
        ob.location = (-dx, dx * s, 0)                               # antes à esquerda da tela, depois à direita
cam.location = (4.0 * s, 0.0, zc)
cam.rotation_euler = (math.radians(90), 0, math.radians(90 * s))
cena.render.filepath = SAIDA + '_lado.png'
bpy.ops.render.render(write_still=True)
print('FOTO_CALCA ' + json.dumps(R))
