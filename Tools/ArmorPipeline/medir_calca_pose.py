"""Calça × tassets nas POSES REAIS do jogo (Blender 5.2, só leitura), brief P1 "saia/tassets atravessam as coxas":
    blender -b --factory-startup -P Tools/ArmorPipeline/medir_calca_pose.py -- <poses.json> [calca_slug] [saida.json]
poses.json = Saved/ArmorPipeline/calca/<prefixo>_poses.json (teste_calca_jogo.py): matrizes de todos os ossos do corpo no
espaço do componente, quadro a quadro, JÁ com os ossos corretivos do ABP_Body_PostProcess, e a pose de referência.
Skinning linear igual ao da Unreal: v' = soma w_i * (M_i(t) * M_i(ref)^-1) * v (até 8 influências normalizadas).
Mede, por quadro, quantos vértices dos tassets (Fantasy_Armor abaixo de 98 cm + Tassete_Asa_de_Corvo) ficam DENTRO da calça
(a calça aparece por cima da placa) e a profundidade. Coordenadas da Unreal (cm): x_u = 100 x_b, y_u = -100 y_b, z_u = 100 z_b.
Imprime CALCA_POSE {json} e grava em saida.json (padrão Saved/ArmorPipeline/calca/medida_<calca_slug>.json).
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
POSES = a[0]
CALCA = a[1] if len(a) > 1 else 'fantasy_pants'
SAIDA = a[2] if len(a) > 2 and a[2] != '-' else RAIZ + 'Saved/ArmorPipeline/calca/medida_%s.json' % CALCA
SO = a[3].split(',') if len(a) > 3 else None          # ex.: "ref" ou "ref,t2.33" (só esses quadros)
TASSETS = [('Fantasy_Armor', 98.0)]   # (slug, só abaixo de z cm). Tassete_Asa_de_Corvo saiu: é ombreira (clavícula/braço)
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


def carregar(slug):
    antes = set(cena.objects)
    bpy.ops.import_scene.fbx(filepath=RAIZ + 'Data/ArmorPipeline/Kael/%s/SKM_Kael_%s.fbx' % (slug, slug),
                             automatic_bone_orientation=False, ignore_leaf_bones=False)
    nv = [o for o in cena.objects if o not in antes]
    arm = [o for o in nv if o.type == 'ARMATURE'][0]
    me = [o for o in nv if o.type == 'MESH'][0]
    n = len(me.data.vertices)
    co = np.empty(n * 3, np.float32)
    me.data.vertices.foreach_get('co', co)
    mw = np.array(me.matrix_world)
    co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    co = co @ C.T                                            # cm, espaço do componente da Unreal
    gnome = {g.index: g.name for g in me.vertex_groups}
    K = 8
    idx = np.zeros((n, K), np.int32)
    wts = np.zeros((n, K), np.float32)
    faltam = set()
    for v in me.data.vertices:
        gs = sorted(((g.weight, gnome[g.group]) for g in v.groups if g.weight > 0), reverse=True)[:K]
        s = 0.0
        for k, (wv, nome) in enumerate(gs):
            i = OSSOS.get(nome)
            if i is None:
                faltam.add(nome)
                continue
            idx[v.index, k] = i
            wts[v.index, k] = wv
            s += wv
        if s > 0:
            wts[v.index] /= s
    # C espelha Y (det < 0): inverter a ordem dos vértices mantém as normais do BVH para FORA
    tris = [tuple(reversed(p.vertices)) for p in me.data.polygons]
    # alinhamento: osso da peça (repouso do FBX) × pose de referência da Unreal
    alin = {}
    for b in ('pelvis', 'thigh_l', 'calf_r'):
        if b in arm.data.bones and b in OSSOS:
            hb = np.array((arm.matrix_world @ arm.data.bones[b].head_local)[:]) @ C.T
            alin[b] = round(float(np.linalg.norm(hb - np.array(P['ref'][OSSOS[b]][:3]))), 2)
    for o in nv:
        bpy.data.objects.remove(o)
    return {'co': co, 'idx': idx, 'w': wts, 'tris': tris, 'faltam': sorted(faltam)[:20], 'n_faltam': len(faltam),
            'alinhamento_cm': alin}


def posar(peca, Ms):
    S = np.einsum('bij,bjk->bik', Ms, REF_INV)              # matriz de skinning por osso
    v4 = np.c_[peca['co'], np.ones(len(peca['co']))]
    out = np.zeros((len(v4), 3))
    for k in range(peca['idx'].shape[1]):
        wk = peca['w'][:, k]
        m = wk > 0
        if not m.any():
            continue
        Sk = S[peca['idx'][m, k]]
        out[m] += wk[m, None] * np.einsum('nij,nj->ni', Sk[:, :3, :], v4[m])
    return out


def angulo_coxa(Ms, lado):
    t = Ms[OSSOS['thigh_' + lado]][:3, 3]
    c = Ms[OSSOS['calf_' + lado]][:3, 3]
    d = (c - t) / np.linalg.norm(c - t)
    return round(math.degrees(math.acos(max(-1.0, min(1.0, -d[2])))), 1)     # 0 = coxa vertical


R = {'poses': os.path.basename(POSES), 'calca': CALCA, 'quadros': []}
calca = carregar(CALCA)
R['calca_info'] = {'vertices': len(calca['co']), 'ossos_fora_do_corpo': calca['n_faltam'], 'exemplos': calca['faltam'],
                   'alinhamento_cm': calca['alinhamento_cm']}
tas = []
for slug, zmax in TASSETS:
    p = carregar(slug)
    sel = np.nonzero(p['co'][:, 2] < zmax)[0] if zmax else np.arange(len(p['co']))
    sel = sel[::4]
    tas.append((slug, p, sel))
    R.setdefault('tassets_info', {})[slug] = {'amostra': int(len(sel)), 'ossos_fora_do_corpo': p['n_faltam'],
                                              'alinhamento_cm': p['alinhamento_cm']}

quadros = [('ref', np.array([mat(t) for t in P['ref']]), 0)]
for q in P['quadros']:
    quadros.append(('t%.2f' % q['t'], np.array([mat(t) for t in q['m']]), q['vel']))
from collections import Counter
bvh0 = BVHTree.FromPolygons([Vector(v) for v in calca['co']], calca['tris'])     # calça em repouso (folga original)


def dom(peca, i):
    b, w = P['ossos'][peca['idx'][i, 0]], float(peca['w'][i, 0])
    return b if w > 0.99 else '%s~%.1f' % (b, w)


for nome, Ms, vel in quadros:
    if SO and nome not in SO:
        continue
    pc = posar(calca, Ms)
    bvh = BVHTree.FromPolygons([Vector(v) for v in pc], calca['tris'])
    # a calça é aberta no cós: acima do topo o "mais perto" cai na borda e o sinal não vale -> ignora esses pontos
    ztopo = float(np.percentile(pc[:, 2], 99.5)) - 3.0
    lin = {'quadro': nome, 'vel': vel, 'coxa_l_graus': angulo_coxa(Ms, 'l'), 'coxa_r_graus': angulo_coxa(Ms, 'r'),
           'calca_topo_cm': round(ztopo + 3.0, 1)}
    for slug, p, sel in tas:
        pt = posar({'co': p['co'][sel], 'idx': p['idx'][sel], 'w': p['w'][sel]}, Ms)
        acima = int((pt[:, 2] > ztopo).sum())
        mz = pt[:, 2] <= ztopo
        pt, selz = pt[mz], sel[mz]
        prof, zs, xs = [], [], []
        d_placa, d_calca, folga = Counter(), Counter(), []
        for j, v in enumerate(pt):
            loc, n, fi, d = bvh.find_nearest(Vector(v), 20.0)
            if loc is None:
                continue
            s = (Vector(v) - loc).dot(n)
            if s < 0:
                prof.append(-s)
                zs.append(v[2])
                xs.append(v[0])
                d_placa[dom(p, selz[j])] += 1
                d_calca[dom(calca, calca['tris'][fi][0])] += 1
                folga.append(bvh0.find_nearest(Vector(p['co'][selz[j]]), 50.0)[3] or 0.0)
        lin[slug] = {'amostra_util': int(len(pt)), 'acima_do_cos': acima,
                     'dentro': len(prof), 'pct': round(100.0 * len(prof) / max(1, len(pt)), 2),
                     'prof_max_cm': round(max(prof), 2) if prof else 0.0,
                     'prof_p90_cm': round(float(np.percentile(prof, 90)), 2) if prof else 0.0,
                     'mais_1cm': int(sum(1 for x in prof if x > 1.0)),
                     'z_faixa_cm': [round(min(zs)), round(max(zs))] if zs else None,
                     'lado_x': [int(sum(1 for x in xs if x > 0)), int(sum(1 for x in xs if x <= 0))] if xs else None,
                     'osso_placa': d_placa.most_common(5), 'osso_calca_perto': d_calca.most_common(5),
                     'folga_repouso_cm_p10_p50_p90': [round(float(np.percentile(folga, q)), 1) for q in (10, 50, 90)]
                     if folga else None}
    R['quadros'].append(lin)
    print('QUADRO ' + json.dumps(lin, ensure_ascii=False), flush=True)
os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
json.dump(R, open(SAIDA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('CALCA_POSE ' + json.dumps({k: v for k, v in R.items() if k != 'quadros'}, ensure_ascii=False))
