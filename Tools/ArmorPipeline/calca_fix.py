"""Calça do Kael sob os tassets (brief P1 "saia/tassets atravessam as coxas"), Blender 5.2. Gera a CÓPIA fantasy_pants_fix
(o original Data/ArmorPipeline/Kael/fantasy_pants/ não é tocado):
    blender -b --factory-startup -P Tools/ArmorPipeline/calca_fix.py -- [R0_cm=4] [R1_cm=9]
Medida (medir_calca_pose.py nas poses REAIS da corrida, 2026-12-11): a calça fura a parte de cima dos tassets da
Fantasy_Armor do lado da coxa levantada (até 491 de 20.924 pontos, máx. 7,4 cm, z 76-103 cm). Causa: a placa é rígida na coxa
(repesar_rigido.py) e gira em torno do quadril; a calça ali segue pelve + ossos corretivos (pesos de pele do MetaHuman).
Correção ("Data Transfer de pesos com a coxa dominante", sugerida no brief), SÓ pesos, nenhum vértice se move:
- placas = vértices da Fantasy_Armor abaixo de ZMAX_M com osso dominante em thigh_l/thigh_r/pelvis;
- para cada vértice da calça, a placa mais próxima (KDTree) à distância d: f = 1 até R0, suave até 0 em R1;
- pesos novos = (1 - f) * pesos da calça + f * pesos da placa; até 8 influências, normalizados.
Debaixo da placa a calça passa a se mover como a placa (a folga de repouso se mantém); fora delas nada muda.
Exporta Data/ArmorPipeline/Kael/fantasy_pants_fix/SKM_Kael_fantasy_pants_fix.fbx (+ PNGs copiados com _fix) e relatorio.json.
Imprime CALCA_FIX {json}.
"""
import json
import os
import shutil
import sys
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

t0 = time.time()
RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
ORIG = RAIZ + 'Data/ArmorPipeline/Kael/fantasy_pants/'
SAI = RAIZ + 'Data/ArmorPipeline/Kael/fantasy_pants_fix/'
PLACAS = RAIZ + 'Data/ArmorPipeline/Kael/Fantasy_Armor/SKM_Kael_Fantasy_Armor.fbx'
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
R0 = (float(a[0]) if a else 4.0) / 100.0
R1 = (float(a[1]) if len(a) > 1 else 9.0) / 100.0
MODO = a[2] if len(a) > 2 else 'raio'        # 'raio': placa logo ACIMA do vértice (raio pela normal); 'perto': placa mais próxima
ZMAX_M = 1.05
OSSOS_PLACA = {'thigh_l', 'thigh_r', 'pelvis'}
MAX_INF = 8
R = {'r0_cm': R0 * 100, 'r1_cm': R1 * 100, 'zmax_m': ZMAX_M, 'modo': MODO}
bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene


def importar(fbx):
    antes = set(cena.objects)
    bpy.ops.import_scene.fbx(filepath=fbx, automatic_bone_orientation=False, ignore_leaf_bones=False)
    nv = [o for o in cena.objects if o not in antes]
    return [o for o in nv if o.type == 'ARMATURE'][0], [o for o in nv if o.type == 'MESH'][0], nv


def mundo(me_ob):
    n = len(me_ob.data.vertices)
    co = np.empty(n * 3, np.float32)
    me_ob.data.vertices.foreach_get('co', co)
    mw = np.array(me_ob.matrix_world)
    return co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]


def pesos(me_ob, i, nomes):
    return {nomes[g.group]: g.weight for g in me_ob.data.vertices[i].groups if g.weight > 0}


# ---- placas (tassets da Fantasy_Armor) ----
arm_f, placa, obs_f = importar(PLACAS)
nomes_f = {g.index: g.name for g in placa.vertex_groups}
co_f = mundo(placa)
idx_placa = []
for i in np.nonzero(co_f[:, 2] < ZMAX_M)[0]:
    w = pesos(placa, int(i), nomes_f)
    if w and max(w, key=w.get) in OSSOS_PLACA:
        idx_placa.append(int(i))
kd = KDTree(len(idx_placa))
for k, i in enumerate(idx_placa):
    kd.insert(Vector(co_f[i]), k)
kd.balance()
w_placa = [pesos(placa, i, nomes_f) for i in idx_placa]
R['placas_vertices'] = len(idx_placa)
# BVH só das faces das placas (todos os vértices da face entre os selecionados) para o raio
pos_k = {i: k for k, i in enumerate(idx_placa)}
faces_p = [[pos_k[v] for v in f.vertices] for f in placa.data.polygons if all(v in pos_k for v in f.vertices)]
bvh_p = BVHTree.FromPolygons([Vector(co_f[i]) for i in idx_placa], faces_p)
R['placas_faces'] = len(faces_p)
for o in obs_f:
    bpy.data.objects.remove(o)

# ---- calça ----
arm_p, calca, _ = importar(ORIG + 'SKM_Kael_fantasy_pants.fbx')
tris0 = sum(len(p.vertices) - 2 for p in calca.data.polygons)
nv0 = len(calca.data.vertices)
nomes_p = {g.index: g.name for g in calca.vertex_groups}
co_p = mundo(calca)
nrm = np.empty(len(calca.data.vertices) * 3, np.float32)
calca.data.vertices.foreach_get('normal', nrm)
nrm = nrm.reshape(-1, 3) @ np.linalg.inv(np.array(calca.matrix_world)[:3, :3])      # normais para o mundo (inversa-transposta)
nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
cand = np.nonzero(co_p[:, 2] < ZMAX_M + R1)[0]
dists = []
mud = {'f1': 0, 'parcial': 0, 'pelo_raio': 0}
osso_novo = set()
for i in cand:
    i = int(i)
    _, k, d = kd.find(Vector(co_p[i]))
    if MODO == 'raio':                         # placa logo acima do vértice: pesos do vértice da face atingida mais perto
        n = Vector(nrm[i])
        hit, _, fi, dr = bvh_p.ray_cast(Vector(co_p[i]) + n * 0.001, n, R1)
        if hit is not None:
            k = min(faces_p[fi], key=lambda kk: (Vector(co_f[idx_placa[kk]]) - hit).length)
            d = dr
            mud['pelo_raio'] += 1
    dists.append(d)
    if d >= R1:
        continue
    f = 1.0 if d <= R0 else 1.0 - ((d - R0) / (R1 - R0)) ** 2 * (3 - 2 * (d - R0) / (R1 - R0))
    if f <= 0.0:
        continue
    mud['f1' if f >= 1.0 else 'parcial'] += 1
    wo = pesos(calca, i, nomes_p)
    novo = {n: (1 - f) * w for n, w in wo.items()}
    for n, w in w_placa[k].items():
        novo[n] = novo.get(n, 0.0) + f * w
    top = sorted(novo.items(), key=lambda x: -x[1])[:MAX_INF]
    s = sum(w for _, w in top)
    for n in wo:                                      # tira os grupos antigos deste vértice
        calca.vertex_groups[n].remove([i])
    for n, w in top:
        g = calca.vertex_groups.get(n)
        if g is None:
            g = calca.vertex_groups.new(name=n)
            osso_novo.add(n)
        g.add([i], w / s, 'REPLACE')
dists = np.array(dists) * 100
R['calca'] = {'vertices': nv0, 'tris': tris0, 'candidatos': int(len(cand)), 'mudados_f1': mud['f1'],
              'mudados_parcial': mud['parcial'], 'pesos_pelo_raio': mud['pelo_raio'], 'grupos_novos': sorted(osso_novo),
              'dist_placa_cm_p10_p50_p90': [round(float(np.percentile(dists, q)), 2) for q in (10, 50, 90)]}
assert len(calca.data.vertices) == nv0 and sum(len(p.vertices) - 2 for p in calca.data.polygons) == tris0, 'geometria mudou'
assert all(not any(n not in arm_p.data.bones for n in [g.name]) for g in calca.vertex_groups if g.name in osso_novo)

# ---- exportação (cópia _fix; original intacto) ----
os.makedirs(SAI, exist_ok=True)
for f in os.listdir(ORIG):
    if f.endswith('.png'):
        shutil.copy2(ORIG + f, SAI + f.replace('fantasy_pants', 'fantasy_pants_fix'))
for o in cena.objects:
    o.select_set(False)
arm_p.select_set(True)
calca.select_set(True)
calca.name = 'SKM_Kael_fantasy_pants_fix'
fbx = SAI + 'SKM_Kael_fantasy_pants_fix.fbx'
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         bake_anim=False, path_mode='AUTO', embed_textures=False, mesh_smooth_type='FACE',
                         use_armature_deform_only=False)
R['fbx'] = fbx
R['fbx_mb'] = round(os.path.getsize(fbx) / 1e6, 1)
R['segundos'] = round(time.time() - t0, 1)
json.dump(R, open(SAI + 'relatorio.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('CALCA_FIX ' + json.dumps(R, ensure_ascii=False))
