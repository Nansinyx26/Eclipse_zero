"""Foto (Blender 5.2, sem editor) das peças do Kael v2 numa pose REAL do jogo, cada peça de uma cor, para achar qual malha
forma um defeito (ex.: a "barra" entre as pernas, 2026-12-11):
    blender -b --factory-startup -P Tools/ArmorPipeline/foto_pecas_pose.py -- <poses.json> <quadro|ref> <saida_prefixo> [slug1,slug2,...]
Mesmo skinning linear de medir_calca_pose.py (matrizes dos ossos gravadas no PIE por teste_calca_jogo.py).
5º argumento opcional 'mascara': apaga as faces que a máscara de opacidade (cor de vértice R < 0,333) esconde no jogo.
Saída: <prefixo>_frente.png, _tras.png, _lado.png; imprime FOTO_PECAS {json} com as cores de cada peça.
"""
import json
import math
import sys

import bmesh
import bpy
import numpy as np

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
a = sys.argv[sys.argv.index('--') + 1:]
POSES, QUADRO, SAIDA = a[0], a[1], a[2]
MASCARA = len(a) > 4 and a[4] == 'mascara'          # 5º argumento 'mascara': some o que a máscara do material esconde
SLUGS = a[3].split(',') if len(a) > 3 and a[3] != '-' else ['fantasy_pants', 'Fantasy_Armor', 'Botas_Alta_Fenda', 'Subarmadura_Tecno',
                                            'Manto_do_Abismo_Rachado_fix']
CORES = [(0.55, 0.6, 0.68, 1), (0.95, 0.7, 0.15, 1), (0.2, 0.75, 0.3, 1), (0.8, 0.3, 0.8, 1), (0.9, 0.15, 0.1, 1),
         (0.2, 0.5, 0.95, 1), (0.95, 0.95, 0.95, 1)]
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
if QUADRO == 'ref':
    MS = np.array([mat(t) for t in P['ref']])
else:
    MS = np.array([mat(t) for t in [q for q in P['quadros'] if 't%.2f' % q['t'] == QUADRO][0]['m']])
S = np.einsum('bij,bjk->bik', MS, REF_INV)
R = {'quadro': QUADRO, 'pecas': {}}
for k_slug, slug in enumerate(SLUGS):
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
    out = out @ np.linalg.inv(C).T
    nova = me.data.copy()
    nova.vertices.foreach_set('co', out.astype(np.float32).ravel())
    if MASCARA and nova.color_attributes:                 # como no jogo: Opacity Mask = VertexColor.R, corte 0,333
        ca = nova.color_attributes[0]
        c = np.empty(len(ca.data) * 4, np.float32)
        ca.data.foreach_get('color', c)
        r = c.reshape(-1, 4)[:, 0]
        if ca.domain == 'POINT':
            vi = np.empty(len(nova.loops), np.int32)
            nova.loops.foreach_get('vertex_index', vi)
            r = r[vi]
        bm = bmesh.new()
        bm.from_mesh(nova)
        bm.faces.ensure_lookup_table()
        fora = [f for f in bm.faces if max(r[l.index] for l in f.loops) < 0.333]
        R.setdefault('faces_mascaradas', {})[slug] = len(fora)
        bmesh.ops.delete(bm, geom=fora, context='FACES_ONLY')
        bm.to_mesh(nova)
        bm.free()
    ob = bpy.data.objects.new(slug, nova)
    cena.collection.objects.link(ob)
    ob.color = CORES[k_slug % len(CORES)]
    R['pecas'][slug] = [round(c, 2) for c in CORES[k_slug % len(CORES)][:3]]
    for o in nv:
        bpy.data.objects.remove(o)
sh = cena.display.shading
cena.render.engine = 'BLENDER_WORKBENCH'
sh.light = 'STUDIO'
sh.color_type = 'OBJECT'
sh.show_cavity = True
cena.render.resolution_x, cena.render.resolution_y = 900, 1200
cena.render.image_settings.file_format = 'PNG'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cena.collection.objects.link(cam)
cena.camera = cam
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 1.3
zc = 0.55
for nome, loc, rot in (('frente', (0, -4, zc), (90, 0, 0)), ('tras', (0, 4, zc), (90, 0, 180)),
                       ('lado', (4, 0, zc), (90, 0, 90))):
    cam.location = loc
    cam.rotation_euler = tuple(math.radians(r) for r in rot)
    cena.render.filepath = SAIDA + '_' + nome + '.png'
    bpy.ops.render.render(write_still=True)
print('FOTO_PECAS ' + json.dumps(R))
