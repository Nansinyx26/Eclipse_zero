"""Manto _fix do Kael v2 (Blender 5.2): remodela uma CÓPIA do manto atrás do corpo (forma calculada), repesa e exporta.
    blender -b -P Tools/ArmorPipeline/drapear_manto.py -- previa   (só fotos do manto atual, nada é gravado)
    blender -b -P Tools/ArmorPipeline/drapear_manto.py -- forma    (~5 s)
Entrada (não é alterada): Data/ArmorPipeline/Kael/Manto_do_Abismo_Rachado/SKM_Kael_Manto_do_Abismo_Rachado.fbx
                          + corpo Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx (superfície de referência, sem os braços).
ATENÇÃO (2026-12-06): a simulação de pano do Blender foi abandonada — não estreita um sino e, com o corpo como colisor,
explodia. Os passos 1-2 abaixo viraram: laterais até 86°; barra = envelope do corpo (+FOLGA_CAIMENTO 6 cm: manto SOLTO,
pedido do usuário) + 50 % da abertura; 13 dobras; gola pelo raio (injetivo); triângulos quase colineares corrigidos.
Saída: Data/ArmorPipeline/Kael/Manto_do_Abismo_Rachado_fix/SKM_Kael_Manto_do_Abismo_Rachado_fix.fbx (+ PNGs copiados)
       e fotos frente/lado/costas em Docs/Evidencias/Kael_Tecido/manto_fix_<antes|depois>.png.
Por que (2026-12-06, pedido do usuário: capa ia para a frente do corpo, abria como asa, "caixa" na nuca): o manto Meshy é
um sino de 1,3 m de largura cujas pontas dão a volta até 33 cm à FRENTE do corpo; 72 % dos vértices seguiam a pelve e o
topo ficava 15-18 cm afastado das costas. O Chaos limita o tecido em volta da pose ANIMADA (distância máxima), então
nenhum preset corrige uma forma de repouso errada.
Como:
 1. Faixa do topo (acima de TOPO_Z, ombros/nuca) é puxada para a pele com folga FOLGA (encolhe-embrulha para fora).
 2. Pano do Blender: topo preso, gravidade com componente para TRÁS (assenta atrás do corpo), colisão com o corpo.
 3. Normais recalculadas (mesma orientação em toda a folha; maioria para fora).
 4. Pesos: topo -> neck_01/spine_05 (e clavículas perto dos ombros), resto 100 % spine_05 (sem pelve/pernas/braços:
    o tecido simulado faz o resto; o Chaos usa a pose animada como âncora).
Nenhum triângulo é criado ou removido (conferido); só posição de vértices, normais e pesos mudam.
Imprime DRAPEAR {json}.
"""
import json
import math
import os
import shutil
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
ORIG = RAIZ + 'Data/ArmorPipeline/Kael/Manto_do_Abismo_Rachado/'
SAI = RAIZ + 'Data/ArmorPipeline/Kael/Manto_do_Abismo_Rachado_fix/'
FOTOS = RAIZ + 'Docs/Evidencias/Kael_Tecido/'
CORPO_FBX = RAIZ + 'Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx'
TOPO_Z = 1.46        # m: acima disso = gola/ombros (presa)
FOLGA = 0.02         # m: distância da gola até a pele (colisor)
FOLGA_CAIMENTO = 0.06  # m: folga do manto pendurado sobre costas/glúteos (solto, não colado)
FOLGA_EMPURRA = 0.03  # m: vértice dentro/perto do colisor vai para fora; > soma das distâncias de colisão (0,016)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
modo = args[0] if args else 'previa'
QUADROS = int(args[1]) if len(args) > 1 else 90
TRAS = float(args[2]) if len(args) > 2 else 2.0
t0 = time.time()
R = {'modo': modo}

bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene


def importar(fbx):
    antes = set(cena.objects)
    bpy.ops.import_scene.fbx(filepath=fbx, automatic_bone_orientation=False, ignore_leaf_bones=False)
    novos = [o for o in cena.objects if o not in antes]
    return [o for o in novos if o.type == 'ARMATURE'][0], [o for o in novos if o.type == 'MESH'][0], novos


arm, manto, novos_manto = importar(ORIG + 'SKM_Kael_Manto_do_Abismo_Rachado.fbx')
arm_c, corpo, novos_corpo = importar(CORPO_FBX)
R['tris'] = sum(len(p.vertices) - 2 for p in manto.data.polygons)
R['verts'] = len(manto.data.vertices)


def fotos(nome):
    """Frente / lado / costas, ortográfica, Workbench (rápido)."""
    cena.render.engine = 'BLENDER_WORKBENCH'
    cena.display.shading.light = 'STUDIO'
    cena.display.shading.color_type = 'VERTEX' if manto.data.color_attributes else 'OBJECT'
    manto.color = (0.15, 0.35, 0.9, 1)
    corpo.color = (0.75, 0.72, 0.68, 1)
    cena.render.resolution_x, cena.render.resolution_y = 700, 1000
    cam_d = bpy.data.cameras.new('cam')
    cam_d.type = 'ORTHO'
    cam_d.ortho_scale = 2.0
    cam = bpy.data.objects.new('cam', cam_d)
    cena.collection.objects.link(cam)
    cena.camera = cam
    os.makedirs(FOTOS, exist_ok=True)
    partes = []
    for rot, pos, tag in (((90, 0, 0), (0, -5, 0.95), 'frente'), ((90, 0, 90), (5, 0, 0.95), 'lado'),
                          ((90, 0, 180), (0, 5, 0.95), 'costas')):
        cam.rotation_euler = [math.radians(a) for a in rot]
        cam.location = pos
        arq = bpy.app.tempdir + 'ez_%s_%s.png' % (nome, tag)
        cena.render.filepath = arq
        bpy.ops.render.render(write_still=True)
        partes.append(arq)
    # junta as 3 lado a lado
    imgs = [bpy.data.images.load(p) for p in partes]
    w, h = imgs[0].size
    junta = bpy.data.images.new('junta', w * 3, h)
    px = np.zeros((h, w * 3, 4), np.float32)
    for i, im in enumerate(imgs):
        a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
        px[:, i * w:(i + 1) * w] = a
    junta.pixels[:] = px.ravel()
    junta.filepath_raw = FOTOS + 'manto_fix_%s.png' % nome
    junta.file_format = 'PNG'
    junta.save()
    bpy.data.objects.remove(cam)
    return junta.filepath_raw


if modo == 'previa':
    R['foto'] = fotos('antes')
    print('DRAPEAR ' + json.dumps(R, ensure_ascii=False))
    raise SystemExit

# ---- 1-2. FORMA (sem simulação): o pano do Blender não estreita um sino (fica com a forma de cone) e com colisão no
# corpo explodia (2026-12-06). A forma é calculada: envelope do corpo atrás + barra mais perto + dobras verticais. ----
mw = manto.matrix_world.copy()
me_w = manto.data.copy()
me_w.transform(mw)
co0 = np.array([v.co[:] for v in me_w.vertices])
co = co0.copy()
bpy.data.meshes.remove(me_w)
# corpo em repouso SEM os braços (pose A: braços abertos inflariam as laterais do envelope)
dg = bpy.context.evaluated_depsgraph_get()
c_me = bpy.data.meshes.new_from_object(corpo.evaluated_get(dg))
c_me.transform(corpo.matrix_world)
nomes_c = {g.index: g.name for g in corpo.vertex_groups}
BRACO = ('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'metacarpal')
braco = np.zeros(len(c_me.vertices), bool)
for v in corpo.data.vertices:
    if v.groups:
        g = max(v.groups, key=lambda x: x.weight)
        braco[v.index] = any(b in nomes_c.get(g.group, '') for b in BRACO)
vs = [v.co.copy() for v in c_me.vertices]
bvh = BVHTree.FromPolygons(vs, [p.vertices[:] for p in c_me.polygons if not any(braco[i] for i in p.vertices)])
R['corpo_sem_bracos_faces'] = sum(1 for p in c_me.polygons if not any(braco[i] for i in p.vertices))
EIXO_Y = 0.012
ANG = np.radians(np.arange(-180, 181, 2.0))
ZS = np.arange(0.10, 1.64, 0.02)
rc = np.zeros((len(ZS), len(ANG)))
for iz, z in enumerate(ZS):
    for ia, a in enumerate(ANG):
        d = Vector((math.sin(a), math.cos(a), 0.0))
        hit, _, _, dist = bvh.ray_cast(Vector((0.0, EIXO_Y, z)) + d * 1.5, -d, 1.5)
        rc[iz, ia] = (1.5 - dist) if hit else 0.0
for ia in range(len(ANG)):             # acima do pescoço (sem cabeça na malha do corpo): repete o último raio com pele
    for iz in range(1, len(ZS)):
        if rc[iz, ia] <= 0 and ZS[iz] > 1.40:
            rc[iz, ia] = rc[iz - 1, ia]
env = rc.copy()                       # manto pendurado cai pela parte mais saliente ACIMA dele (costas, glúteos)
for iz in range(len(ZS) - 2, -1, -1):
    if ZS[iz] < TOPO_Z:
        env[iz] = np.maximum(env[iz], env[iz + 1])
env += FOLGA_CAIMENTO                  # manto SOLTO: não encosta no corpo (pedido do usuário 2026-12-06)


def env_em(z, a):
    fz = min(max((z - ZS[0]) / 0.02, 0.0), len(ZS) - 1.001)
    fa = min(max((a - ANG[0]) / (ANG[1] - ANG[0]), 0.0), len(ANG) - 1.001)
    iz, ia = int(fz), int(fa)
    tz, ta = fz - iz, fa - ia
    return ((env[iz, ia] * (1 - ta) + env[iz, ia + 1] * ta) * (1 - tz) +
            (env[iz + 1, ia] * (1 - ta) + env[iz + 1, ia + 1] * ta) * tz)


ANG0, ANG_MAX = math.radians(55), math.radians(86)    # laterais: no máximo 86° do eixo das costas (antes ~115°)
S_ABRE = 0.5           # quanto da abertura além do envelope fica (1 = sino original, 0 = colado)
N_DOBRAS, A_DOBRA = 13, 0.045
LADO_EXTRA = 0.0        # 0,12 testado: as abas viravam placas planas saindo das laterais (pior). Ficam ocultas pela máscara.
dentro_env = []
oculto = np.zeros(len(co), bool)   # abas que no original atravessavam o corpo pela frente -> máscara de opacidade
mudou = 0
for i in range(len(co)):
    x, y, z = co[i]
    k = min(1.0, max(0.0, ((TOPO_Z - 0.04) - z) / 0.12))    # 0 na gola, 1 abaixo dela
    if k <= 0:
        continue
    dx, dy = x, y - EIXO_Y
    r = math.hypot(dx, dy)
    a = math.atan2(dx, dy)                                 # 0 = para trás (+Y)
    a2 = a
    if abs(a) > ANG0:
        faixa = ANG_MAX - ANG0
        a2 = math.copysign(ANG0 + faixa * math.tanh((abs(a) - ANG0) / faixa), a)
    e = env_em(z, a2)
    if r <= e:
        dentro_env.append((z, math.degrees(a), r, e))
        if k >= 0.5:
            oculto[i] = True
    # injetivo: dentro do envelope vai para [e - 1,5 cm, e] proporcional (nunca junta dois vértices)
    r2 = e + (r - e) * S_ABRE if r > e else e - (FOLGA_CAIMENTO - 0.015) * (1.0 - max(0.0, r) / max(e, 1e-6))
    # abas da frente (davam a volta além de ANG0): em vez de achatar na lateral, empilham PARA FORA (dobras da borda)
    r2 += LADO_EXTRA * max(0.0, (abs(a) - ANG0) / (math.pi - ANG0))
    queda = min(1.0, max(0.0, ((TOPO_Z - 0.04) - z) / 0.9))
    r2 += A_DOBRA * queda * (0.5 + 0.5 * math.sin(N_DOBRAS * a2))
    a_f = a + (a2 - a) * k
    r_f = r + (r2 - r) * k
    co[i] = (r_f * math.sin(a_f), EIXO_Y + r_f * math.cos(a_f), z)
    mudou += 1
if dentro_env:
    de = np.array(dentro_env)
    R['dentro_envelope'] = {'n': len(de), 'z_hist': np.histogram(de[:, 0], bins=[0, .4, .6, .8, 1., 1.2, 1.5])[0].tolist(),
        'ang_abs_hist': np.histogram(np.abs(de[:, 1]), bins=[0, 30, 60, 90, 120, 180])[0].tolist(),
        'prof_cm_p50_p90': [round(float(np.percentile(de[:, 3] - de[:, 2], q)) * 100, 1) for q in (50, 90)]}
R['forma'] = {'vertices': mudou, 'abertura': S_ABRE, 'dobras': N_DOBRAS, 'amplitude_cm': A_DOBRA * 100,
              'lateral_max_graus': 86, 'folga_caimento_cm': FOLGA_CAIMENTO * 100}
def grade_em(g, z, a):
    fz = min(max((z - ZS[0]) / 0.02, 0.0), len(ZS) - 1.001)
    fa = min(max((a - ANG[0]) / (ANG[1] - ANG[0]), 0.0), len(ANG) - 1.001)
    iz, ia = int(fz), int(fa)
    tz, ta = fz - iz, fa - ia
    return ((g[iz, ia] * (1 - ta) + g[iz, ia + 1] * ta) * (1 - tz) + (g[iz + 1, ia] * (1 - ta) + g[iz + 1, ia + 1] * ta) * tz)


def radial(r, r_pele, folga, manter):
    """Injetiva em r (dois vértices no mesmo raio nunca se juntam -> sem triângulo degenerado): fora da folga mantém
    'manter' da distância; dentro do corpo/folga vai para [folga/2, folga] proporcional à profundidade."""
    alvo = r_pele + folga
    if r >= alvo:
        return alvo + (r - alvo) * manter
    return r_pele + folga * (0.2 + 0.8 * max(0.0, r) / max(alvo, 1e-6))


# gola (acima de TOPO_Z, transição de 6 cm): encosta na pele pelo RAIO (mesmo ângulo e altura), guardando 25 % da folga
movidos, maior = 0, 0.0
for i in range(len(co)):
    x, y, z = co[i]
    k = min(1.0, max(0.0, (z - (TOPO_Z - 0.06)) / 0.06)) * 0.9
    if k <= 0:
        continue
    dx, dy = x, y - EIXO_Y
    r, a = math.hypot(dx, dy), math.atan2(dx, dy)
    rp = grade_em(rc, z, a)
    if rp <= 0:
        continue
    r2 = r + (radial(r, rp, FOLGA, 0.35) - r) * k
    maior = max(maior, abs(r2 - r))
    co[i] = (r2 * math.sin(a), EIXO_Y + r2 * math.cos(a), z)
    movidos += 1
R['gola'] = {'vertices': movidos, 'maior_mov_cm': round(maior * 100, 1)}
# o que ainda estiver dentro do corpo (ou a menos de FOLGA_EMPURRA/2) sai pelo raio (injetivo)
dentro = 0
for i in range(len(co)):
    x, y, z = co[i]
    dx, dy = x, y - EIXO_Y
    r, a = math.hypot(dx, dy), math.atan2(dx, dy)
    rp = grade_em(rc, z, a)
    if rp > 0 and r < rp + FOLGA_EMPURRA * 0.5:
        r2 = radial(r, rp, FOLGA_EMPURRA * 0.5, 1.0)
        co[i] = (r2 * math.sin(a), EIXO_Y + r2 * math.cos(a), z)
        dentro += 1
R['empurrados_para_fora'] = dentro
# triângulo quase colinear: a Unreal (ClothingAssetFactory.cpp) recusa o tecido se |(B-A)x(C-A)|^2 <= 1e-8 (cm).
# Margem 10x: |cross| < 1e-3 cm^2 -> o vértice do maior ângulo anda 0,3 mm perpendicular à aresta oposta (e as pontas
# de aresta < 0,1 mm se afastam 0,15 mm). Repete até zerar (máx. 10 passos). Mexe só nesses vértices.
t3r = np.array([p.vertices[:3] for p in manto.data.polygons])
cima = np.array([0.0, 0.0, 1.0])
mexidos = set()
for passo in range(10):
    P0, P1, P2 = co[t3r[:, 0]], co[t3r[:, 1]], co[t3r[:, 2]]
    cr = np.linalg.norm(np.cross((P1 - P0) * 100, (P2 - P0) * 100), axis=1)
    ruins = np.nonzero(cr < 1e-3)[0]
    if len(ruins) == 0:
        break
    for ti in ruins:
        t = t3r[ti]
        pts = co[t]
        lados = [np.linalg.norm(pts[(u + 2) % 3] - pts[(u + 1) % 3]) for u in range(3)]   # lado oposto a u
        u = int(np.argmax(lados))
        a_, b_ = pts[(u + 1) % 3], pts[(u + 2) % 3]
        base = b_ - a_
        nb = np.linalg.norm(base)
        if nb < 1e-4:                  # aresta minúscula: afasta as pontas
            dirb = base / nb if nb > 1e-9 else np.array([1.0, 0.0, 0.0])
            co[t[(u + 1) % 3]] -= dirb * 1.5e-4
            co[t[(u + 2) % 3]] += dirb * 1.5e-4
            mexidos.update((int(t[(u + 1) % 3]), int(t[(u + 2) % 3])))
            continue
        d = np.cross(base, cima)
        if np.linalg.norm(d) < 1e-9:
            d = np.cross(base, np.array([1.0, 0.0, 0.0]))
        d /= np.linalg.norm(d)
        lado = 1.0 if np.dot(co[t[u]] - a_, d) >= 0 else -1.0
        co[t[u]] += d * 3e-4 * lado
        mexidos.add(int(t[u]))
R['quase_colineares'] = {'vertices_mexidos': len(mexidos), 'passos': passo + 1}
# triângulos degenerados (aresta < 0,2 mm): a Unreal recusa criar o tecido se houver vértices coincidentes
tri = [p.vertices[:] for p in manto.data.polygons]


def degenerados(c):
    n = 0
    for t in tri:
        for u in range(len(t)):
            if np.linalg.norm(c[t[u]] - c[t[(u + 1) % len(t)]]) < 2e-4:
                n += 1
                break
    return n


R['degenerados'] = {'antes': degenerados(co0), 'depois': degenerados(co)}
ar = np.array([[t[u], t[(u + 1) % len(t)]] for t in tri for u in range(len(t))])
lc = np.linalg.norm(co[ar[:, 0]] - co[ar[:, 1]], axis=1)
l0 = np.linalg.norm(co0[ar[:, 0]] - co0[ar[:, 1]], axis=1)
R['arestas_mm'] = {'min_antes': round(float(l0.min() * 1000), 4), 'min_depois': round(float(lc.min() * 1000), 4),
                   'menor_que_0_01mm': [int((l0 < 1e-5).sum()), int((lc < 1e-5).sum())],
                   'menor_que_0_1mm': [int((l0 < 1e-4).sum()), int((lc < 1e-4).sum())]}
t3 = np.array([t[:3] for t in tri])
def area_min(c):
    cr = np.cross((c[t3[:, 1]] - c[t3[:, 0]]) * 100, (c[t3[:, 2]] - c[t3[:, 0]]) * 100)
    n = np.linalg.norm(cr, axis=1)
    return int((n < 1e-4).sum()), int((n < 1e-3).sum())
R['tri_area_quase_zero_cm'] = {'antes': area_min(co0), 'depois': area_min(co)}
bpy.data.meshes.remove(c_me)
co1 = co
R['mov_medio_cm'] = round(float(np.linalg.norm(co1 - co0, axis=1).mean() * 100), 1)
R['mov_max_cm'] = round(float(np.linalg.norm(co1 - co0, axis=1).max() * 100), 1)
# ---- grava as posições na malha original (espaço local) ----
inv = mw.inverted()
me = manto.data
for i, v in enumerate(me.vertices):
    v.co = inv @ Vector(co1[i])
# ---- 3. normais ----
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update()
eixo_y = 0.012
fora = 0
for v in bm.verts:
    p = mw @ v.co
    n = (mw.to_3x3() @ v.normal)
    if n.x * p.x + n.y * (p.y - eixo_y) > 0:
        fora += 1
if fora < len(bm.verts) / 2:                 # orientação da folha inteira para fora
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.normal_update()
    fora = len(bm.verts) - fora
bm.to_mesh(me)
bm.free()
me.update()
R['normais_para_fora_%'] = round(fora * 100.0 / len(me.vertices), 1)
# ---- 4. pesos ----
for g in list(manto.vertex_groups):
    manto.vertex_groups.remove(g)
gn = manto.vertex_groups.new(name='neck_01')
g5 = manto.vertex_groups.new(name='spine_05')
gcl = manto.vertex_groups.new(name='clavicle_l')
gcr = manto.vertex_groups.new(name='clavicle_r')
ossos = {b.name: arm.matrix_world @ b.head_local for b in arm.data.bones}
pesc = ossos['neck_01']
for i, v in enumerate(me.vertices):
    p = mw @ v.co
    topo = min(1.0, max(0.0, (p.z - (TOPO_Z - 0.10)) / 0.10))     # 0 abaixo, 1 na gola
    ombro = min(1.0, max(0.0, (abs(p.x) - 0.10) / 0.10)) * topo     # gola sobre os ombros segue a clavícula
    w_n = topo * (1.0 - ombro) * 0.6
    w_c = ombro * 0.6
    w_5 = 1.0 - w_n - w_c
    g5.add([i], w_5, 'REPLACE')
    if w_n > 0.01:
        gn.add([i], w_n, 'REPLACE')
    if w_c > 0.01:
        (gcl if p.x > 0 else gcr).add([i], w_c, 'REPLACE')
R['pesos'] = {'ossos': ['neck_01', 'spine_05', 'clavicle_l', 'clavicle_r']}
co2 = np.array([(mw @ v.co)[:] for v in me.vertices])
R['caixa_m'] = [co2.min(0).round(3).tolist(), co2.max(0).round(3).tolist()]
R['frente_do_corpo_vertices'] = int((co2[:, 1] < -0.12).sum())
R['tris_depois'] = sum(len(p.vertices) - 2 for p in me.polygons)
# máscara: cor de vértice R (1 = visível, 0 = oculto); o MI do manto _fix usa M_EZ_ArmaduraMeshy_MantoMascara (Masked)
for at in list(me.color_attributes):
    me.color_attributes.remove(at)
cor = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='POINT')
vals = np.tile(np.array([1.0, 0.55, 0.15, 1.0], np.float32), (len(me.vertices), 1))   # visível: R=1 (laranja na foto)
vals[oculto] = (0.0, 0.55, 1.0, 1.0)                                   # oculto: R=0 (azul na foto)
cor.data.foreach_set('color', vals.ravel())
R['ocultos'] = {'vertices': int(oculto.sum()), 'pct': round(100.0 * oculto.sum() / len(me.vertices), 1)}
assert R['tris_depois'] == R['tris'], 'número de triângulos mudou'
# ---- fotos e exportação ----
R['foto'] = fotos('depois')
os.makedirs(SAI, exist_ok=True)
for f in os.listdir(ORIG):
    if f.endswith('.png'):
        shutil.copy2(ORIG + f, SAI + f.replace('Manto_do_Abismo_Rachado', 'Manto_do_Abismo_Rachado_fix'))
for o in cena.objects:
    o.select_set(False)
arm.select_set(True)
manto.select_set(True)
manto.name = 'SKM_Kael_Manto_do_Abismo_Rachado_fix'
saida = SAI + 'SKM_Kael_Manto_do_Abismo_Rachado_fix.fbx'
bpy.ops.export_scene.fbx(filepath=saida, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         bake_anim=False, path_mode='AUTO', embed_textures=False, mesh_smooth_type='FACE',
                         use_armature_deform_only=False, colors_type='LINEAR')
R['fbx'] = saida
R['segundos'] = round(time.time() - t0, 1)
json.dump(R, open(SAI + 'relatorio.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('DRAPEAR ' + json.dumps(R, ensure_ascii=False))
