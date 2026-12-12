"""Procura geometria ENTRE as pernas do Kael v2 (queixa do usuário 2026-12-11: "calça tem um objeto entre elas, faz as pernas
estarem grudadas"). Blender 5.2, só leitura:
    blender -b --factory-startup -P Tools/ArmorPipeline/entre_pernas.py -- [slug1,slug2,...]
Para cada peça (FBX em Data/ArmorPipeline/Kael/<slug>/): ilhas de malha (partes soltas) e, por faixa de altura abaixo da virilha,
quantos vértices ficam no vão entre as coxas (|x| < metade do vão do corpo naquela altura). Também diz se a ilha cruza x = 0
(liga as duas pernas) e os ossos dominantes. Imprime ENTRE {json} e salva Saved/ArmorPipeline/calca/entre_pernas.json.
"""
import json
import sys
from collections import Counter

import bmesh
import bpy
import numpy as np

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SLUGS = a[0].split(',') if a else ['fantasy_pants', 'Fantasy_Armor', 'Subarmadura_Tecno', 'Tassete_Asa_de_Corvo',
                                   'Botas_Alta_Fenda', 'Manto_do_Abismo_Rachado_fix']
bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene


def carregar(slug):
    antes = set(cena.objects)
    bpy.ops.import_scene.fbx(filepath=RAIZ + 'Data/ArmorPipeline/Kael/%s/SKM_Kael_%s.fbx' % (slug, slug),
                             automatic_bone_orientation=False, ignore_leaf_bones=False)
    nv = [o for o in cena.objects if o not in antes]
    return [o for o in nv if o.type == 'ARMATURE'][0], [o for o in nv if o.type == 'MESH'][0], nv


R = {}
for slug in SLUGS:
    try:
        arm, me, nv = carregar(slug)
    except Exception as e:
        R[slug] = {'erro': str(e)[:200]}
        continue
    mw = np.array(me.matrix_world)
    n = len(me.data.vertices)
    co = np.empty(n * 3, np.float32)
    me.data.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    # virilha e coxas pelo esqueleto (repouso)
    bw = lambda b: np.array((arm.matrix_world @ arm.data.bones[b].head_local)[:])
    tl, tr, cl, cr = bw('thigh_l'), bw('thigh_r'), bw('calf_l'), bw('calf_r')
    zv = min(tl[2], tr[2]) - 0.08                                 # um pouco abaixo da articulação do quadril
    # ilhas
    bm = bmesh.new()
    bm.from_mesh(me.data)
    bm.verts.ensure_lookup_table()
    ilha = np.full(n, -1, np.int32)
    k = 0
    for v0 in bm.verts:
        if ilha[v0.index] >= 0:
            continue
        pilha = [v0]
        ilha[v0.index] = k
        while pilha:
            v = pilha.pop()
            for e in v.link_edges:
                o = e.other_vert(v)
                if ilha[o.index] < 0:
                    ilha[o.index] = k
                    pilha.append(o)
        k += 1
    bm.free()
    gn = {g.index: g.name for g in me.vertex_groups}
    # vão: entre as coxas a meia-altura, a linha que liga thigh->calf de cada lado dá o centro de cada perna
    faixas = []
    for z0 in np.arange(zv, cl[2] - 0.05, -0.05):
        m = (co[:, 2] <= z0) & (co[:, 2] > z0 - 0.05)
        if not m.any():
            continue
        t = (tl[2] - z0) / max(1e-6, tl[2] - cl[2])
        xl = tl[0] + t * (cl[0] - tl[0])
        xr = tr[0] + t * (cr[0] - tr[0])
        meio = abs(xl - xr) / 2.0
        vao = m & (np.abs(co[:, 0]) < meio * 0.35)                  # faixa central (35 % da distância ao centro da perna)
        ils = Counter(ilha[vao].tolist())
        faixas.append({'z_cm': round(float(z0) * 100), 'centro_perna_x_cm': round(float(meio) * 100, 1),
                       'vertices_no_vao': int(vao.sum()), 'ilhas': ils.most_common(4)})
    # ilhas que atravessam o vão abaixo da virilha
    suspeitas = []
    for il in range(k):
        mi = ilha == il
        abaixo = mi & (co[:, 2] < zv)
        if abaixo.sum() < 50:
            continue
        x = co[abaixo, 0]
        no_vao = int((np.abs(x) < 0.03).sum())
        if no_vao < 20:
            continue
        idx = np.nonzero(mi)[0]
        ossos = Counter()
        for i in idx[::max(1, len(idx) // 3000)]:
            gs = [(g.weight, gn[g.group]) for g in me.data.vertices[int(i)].groups]
            if gs:
                ossos[max(gs)[1]] += 1
        suspeitas.append({'ilha': il, 'vertices': int(mi.sum()), 'abaixo_virilha': int(abaixo.sum()),
                          'em_x0_3cm': no_vao, 'cruza_x0': bool((x > 0.02).any() and (x < -0.02).any()),
                          'z_cm': [round(float(co[mi, 2].min()) * 100), round(float(co[mi, 2].max()) * 100)],
                          'x_cm': [round(float(co[mi, 0].min()) * 100), round(float(co[mi, 0].max()) * 100)],
                          'y_cm': [round(float(co[mi, 1].min()) * 100), round(float(co[mi, 1].max()) * 100)],
                          'ossos': ossos.most_common(5)})
    R[slug] = {'vertices': n, 'ilhas': k, 'virilha_z_cm': round(float(zv) * 100), 'faixas': faixas,
               'ilhas_no_vao': sorted(suspeitas, key=lambda s: -s['em_x0_3cm'])[:8]}
    for o in nv:
        bpy.data.objects.remove(o)
json.dump(R, open(RAIZ + 'Saved/ArmorPipeline/calca/entre_pernas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ENTRE ' + json.dumps(R, ensure_ascii=False))
