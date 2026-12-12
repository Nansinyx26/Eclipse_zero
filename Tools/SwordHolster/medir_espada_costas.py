"""Folga da espada nas costas contra manto _fix, ombreiras/peitoral, elmo etc. (Blender 5.2, só leitura), 2026-12-06:
    blender -b --factory-startup -P Tools/SwordHolster/medir_espada_costas.py -- [folga_cm=4]
Brief P2: "espada nas costas atravessa o manto e as ombreiras" -> afastar 3-5 cm.
Espada = Data/SwordHolster/espada/SM_Kael_Sword.fbx (pivô = centro da pegada, +X lâmina, ±Z gumes, ±Y faces) no socket
Sword_Back atual (Tools/SwordHolster/ue_sockets_corpo.py: cabo em COSTAS_CM, topo inclinado INCLINA_GRAUS para trás).
Para cada ponto da espada (amostra), um raio vindo DE TRÁS acha a superfície mais externa de cada peça naquela (x, z):
folga = quanto a espada está atrás dela (negativo = enterrada/coberta). Depois procura inclinação (giro no cabo, em torno
do eixo lateral) e recuo que deixam a folga mínima = folga_cm com a espada o mais junto possível das costas.
Coordenadas da Unreal (cm, componente do corpo): +Y frente, -Y costas, Z altura. Imprime ESPADA_COSTAS {json} e grava
Saved/SwordHolster/folga_espada_costas.json.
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
PECAS = ['Manto_do_Abismo_Rachado_fix', 'Fantasy_Armor', 'Elmo_Corvo_Rachado', 'Subarmadura_Tecno', 'Tassete_Asa_de_Corvo',
         'fantasy_pants', 'Armored_Gauntlet_fix']
COSTAS_CM = np.array([0.0, -27.0, 163.0])     # = ue_sockets_corpo.py
INCLINA_GRAUS = 6.0
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FOLGA = float(a[0]) if a else 4.0
R = {'folga_alvo_cm': FOLGA}
bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene


def importar(fbx):
    antes = set(cena.objects)
    bpy.ops.import_scene.fbx(filepath=fbx, automatic_bone_orientation=False, ignore_leaf_bones=False)
    return [o for o in cena.objects if o not in antes and o.type == 'MESH']


# ---- espada no espaço local (cm) ----
esp = importar(RAIZ + 'Data/SwordHolster/espada/SM_Kael_Sword.fbx')[0]
co = np.empty(len(esp.data.vertices) * 3, np.float32)
esp.data.vertices.foreach_get('co', co)
co = co.reshape(-1, 3) @ np.array(esp.matrix_world)[:3, :3].T
esc = 87.71 / co[:, 0].max()                 # ponta da lâmina = 87,71 cm (sockets.json)
loc = co * esc
R['espada_caixa_cm'] = [loc.min(0).round(1).tolist(), loc.max(0).round(1).tolist()]
rng = np.random.default_rng(1)
loc = loc[rng.choice(len(loc), min(20000, len(loc)), replace=False)]
bpy.data.objects.remove(esp)

# ---- peças: BVH no mundo do Blender (m; -Y = frente) ----
bvh = {}
for slug in PECAS:
    fbx = RAIZ + 'Data/ArmorPipeline/Kael/%s/SKM_Kael_%s.fbx' % (slug, slug)
    if not os.path.exists(fbx):
        continue
    obs = importar(fbx)
    dg = bpy.context.evaluated_depsgraph_get()
    ob = obs[0]
    me = ob.evaluated_get(dg).to_mesh()
    me.transform(ob.matrix_world)
    vs = [v.co.copy() for v in me.vertices]
    fs = [tuple(p.vertices) for p in me.polygons]
    if slug == 'Manto_do_Abismo_Rachado_fix' and 'Col' in me.color_attributes:   # partes mascaradas não aparecem
        cor = me.color_attributes['Col']
        vis = np.array([d.color[0] > 0.5 for d in cor.data])
        fs = [f for f in fs if any(vis[i] for i in f)]
    bvh[slug] = BVHTree.FromPolygons(vs, fs)
    ob.to_mesh_clear() if hasattr(ob, 'to_mesh_clear') else None
    for o in list(cena.objects):
        bpy.data.objects.remove(o)


def quadro(inclina, recuo):
    """Socket: X = lâmina (para baixo), Z = gume (lateral +X), Y = Z x X. inclina > 0 = topo para trás (ponta para a frente)."""
    b = math.radians(inclina)
    X = np.array([0.0, math.sin(b), -math.cos(b)])
    Z = np.array([1.0, 0.0, 0.0])
    Y = np.cross(Z, X)
    o = COSTAS_CM + np.array([0.0, -recuo, 0.0])
    return o, X, Y, Z


def pontos(inclina, recuo):
    o, X, Y, Z = quadro(inclina, recuo)
    return o + np.outer(loc[:, 0], X) + np.outer(loc[:, 1], Y) + np.outer(loc[:, 2], Z)


def envoltorio(p):
    """y (UE, cm) da superfície mais de trás de cada peça na (x, z) de cada ponto; nan = nada atrás/na frente ali."""
    env = {}
    for slug, t in bvh.items():
        ys = np.full(len(p), np.nan)
        for i, (x, y, z) in enumerate(p):
            h = t.ray_cast(Vector((x / 100.0, 3.0, z / 100.0)), Vector((0.0, -1.0, 0.0)), 6.0)
            if h[0] is not None:
                ys[i] = -h[0].y * 100.0
        env[slug] = ys
    return env


def folgas(p, env):
    return {s: (e - p[:, 1]) for s, e in env.items()}   # >0: espada atrás da peça


# 1) situação atual
p0 = pontos(INCLINA_GRAUS, 0.0)
env0 = envoltorio(p0)
f0 = folgas(p0, env0)
R['atual'] = {}
for s, f in f0.items():
    m = ~np.isnan(f)
    if not m.any():
        continue
    ruim = m & (f < 3.0)
    R['atual'][s] = {'folga_min_cm': round(float(np.nanmin(f)), 1), 'pontos_menos_3cm': int(ruim.sum()),
                     'z_faixa_cm': [round(float(p0[ruim, 2].min()), 0), round(float(p0[ruim, 2].max()), 0)] if ruim.any() else None}

# 2) busca: para cada inclinação, recuo mínimo que dá FOLGA em todas as peças (o envoltório depende só de x,z)
melhor = None
tabela = []
for inc in range(-24, 13, 2):
    p = pontos(float(inc), 0.0)
    env = envoltorio(p)
    pior = -1e9
    for s, e in env.items():
        f = e - p[:, 1]
        if np.isnan(f).all():
            continue
        pior = max(pior, float(np.nanmax(FOLGA - f)))     # quanto falta recuar
    recuo = max(0.0, pior)
    pr = p + np.array([0.0, -recuo, 0.0])
    todas = np.nanmin(np.vstack([env[s] for s in env]), axis=0)  # superfície mais de trás no total
    gap = pr[:, 1] - todas                                         # negativo = atrás
    afast = float(np.nanmean(-gap))
    o, X, _, _ = quadro(float(inc), recuo)
    lin = {'inclina': inc, 'recuo_cm': round(recuo, 1), 'afast_medio_cm': round(afast, 1),
           'cabo_y': round(float(o[1]), 1), 'ponta_y': round(float((o + X * 87.71)[1]), 1),
           'ponta_z': round(float((o + X * 87.71)[2]), 1)}
    tabela.append(lin)
    if melhor is None or afast < melhor['afast_medio_cm']:
        melhor = lin
R['busca'] = tabela
R['melhor'] = melhor
# 3) depois: folga por peça no encaixe escolhido
p1 = pontos(float(melhor['inclina']), melhor['recuo_cm'])
f1 = folgas(p1, envoltorio(p1))
R['depois'] = {s: {'folga_min_cm': round(float(np.nanmin(f)), 1), 'pontos_menos_3cm': int((~np.isnan(f) & (f < 3.0)).sum())}
               for s, f in f1.items() if not np.isnan(f).all()}
os.makedirs(RAIZ + 'Saved/SwordHolster', exist_ok=True)
json.dump(R, open(RAIZ + 'Saved/SwordHolster/folga_espada_costas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ESPADA_COSTAS ' + json.dumps(R, ensure_ascii=False))
