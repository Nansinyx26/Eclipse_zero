"""PEÇAS MODULARES de calçamento com GEOMETRIA real (Docs/sistemas/PAVIMENTACAO_CIDADES.md, etapa P4), em GLB com
texturas (atlas por peça), para importar na Unreal (Interchange -> MIs reparentadas para o M_GLTF_EZ, que molha/neva):
    "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P Tools/Blender/gerar_pecas.py -- <peca> <pasta_saida> [resolucao]
Peças (metros; centro em x = 0, eixo da peça ao longo de X, z = 0 = nível da rua):
  medievais: meio_fio_pedra (2 m), canaleta_pedra (2 m), degraus_pedra (3 degraus 16 × 32 cm, 2 m de largura,
             sobem para +Y), bueiro_ferro (grade de ferro em moldura de pedra, 70 cm)
  cyberpunk: meio_fio_tec (concreto + cantoneira de aço parafusada), canaleta_grade (U de concreto com grade de aço),
             degraus_tec (concreto, friso de aço e LED no espelho), tampa_manutencao (tampa de aço Ø 80 cm em colar
             de concreto 1 m)
Cada bloco: cubo com bisel (+ subdivisão nas pedras), lascas e rugas por ruído próprio; atlas por Smart UV; bake
(Cycles) de cor (com AO), aspereza e normal (micro-relevo por bump; OpenGL, padrão glTF). Metal e LED vão como
fatores do material no glTF (metallic / emissive). Imprime PECAS {json}."""
import json
import math
import os
import random
import sys
import time

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PECA = args[0] if args else 'meio_fio_pedra'
SAIDA = args[1] if len(args) > 1 else 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Pisos/Pecas'
RES = int(args[2]) if len(args) > 2 else 2048
rng = random.Random(11)
t0 = time.time()


def log(m):
    print('[pecas %.1fs] %s' % (time.time() - t0, m), flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene
cena.render.engine = 'CYCLES'
try:
    pref = bpy.context.preferences.addons['cycles'].preferences
    for tipo in ('OPTIX', 'CUDA'):
        try:
            pref.compute_device_type = tipo
            pref.get_devices()
            if [d for d in pref.devices if d.type == tipo]:
                for d in pref.devices:
                    d.use = d.type == tipo
                cena.cycles.device = 'GPU'
                break
        except Exception:
            continue
except Exception:
    pass
cena.world = bpy.data.worlds.new('Mundo')
cena.world.light_settings.distance = 0.04
col = cena.collection

# ----------------------------------------------------------------------------------------------- materiais
# nome: (cor base, variação, aspereza, metálico, emissão (cor, força) ou None, bump)
MATERIAIS = {
    'pedra': ((0.30, 0.29, 0.27), 0.35, 0.82, 0.0, None, 0.35),
    'ferro': ((0.06, 0.055, 0.05), 0.4, 0.6, 1.0, None, 0.2),
    'escuro': ((0.012, 0.012, 0.012), 0.1, 0.9, 0.0, None, 0.0),
    'concreto': ((0.31, 0.31, 0.30), 0.18, 0.85, 0.0, None, 0.25),
    'aco': ((0.50, 0.50, 0.52), 0.15, 0.35, 1.0, None, 0.1),
    'led': ((0.03, 0.03, 0.035), 0.0, 0.3, 0.0, ((0.1, 0.85, 1.0), 8.0), 0.0),
}
ORDEM = list(MATERIAIS)


def material_bake(nome):
    cor, var, asp, metal, emis, bump = MATERIAIS[nome]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 6.0
    nz.inputs['Detail'].default_value = 8.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    fino = nt.nodes.new('ShaderNodeTexNoise')
    fino.inputs['Scale'].default_value = 140.0
    fino.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], fino.inputs['Vector'])
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = 0.03
    # cor = base × (1 ± var·ruído) × pintas × (fresta mais escura)
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = 1 - var
    mr.inputs['To Max'].default_value = 1 + var
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    fr = nt.nodes.new('ShaderNodeMapRange')
    fr.inputs['From Min'].default_value = 0.35
    fr.inputs['From Max'].default_value = 0.65
    fr.inputs['To Min'].default_value = 0.88
    fr.inputs['To Max'].default_value = 1.1
    nt.links.new(fino.outputs['Fac'], fr.inputs['Value'])
    ar = nt.nodes.new('ShaderNodeMapRange')
    ar.inputs['To Min'].default_value = 0.5
    ar.inputs['To Max'].default_value = 1.0
    nt.links.new(ao.outputs['AO'], ar.inputs['Value'])
    k1 = nt.nodes.new('ShaderNodeMath')
    k1.operation = 'MULTIPLY'
    nt.links.new(mr.outputs['Result'], k1.inputs[0])
    nt.links.new(fr.outputs['Result'], k1.inputs[1])
    k2 = nt.nodes.new('ShaderNodeMath')
    k2.operation = 'MULTIPLY'
    nt.links.new(k1.outputs[0], k2.inputs[0])
    nt.links.new(ar.outputs['Result'], k2.inputs[1])
    base = nt.nodes.new('ShaderNodeRGB')
    base.outputs[0].default_value = (cor[0], cor[1], cor[2], 1)
    if nome == 'ferro':
        # ferrugem em manchas
        fe = nt.nodes.new('ShaderNodeMix')
        fe.data_type = 'RGBA'
        fe.inputs['A'].default_value = (cor[0], cor[1], cor[2], 1)
        fe.inputs['B'].default_value = (0.16, 0.07, 0.035, 1)
        lim = nt.nodes.new('ShaderNodeMapRange')
        lim.inputs['From Min'].default_value = 0.5
        lim.inputs['From Max'].default_value = 0.62
        nt.links.new(nz.outputs['Fac'], lim.inputs['Value'])
        nt.links.new(lim.outputs['Result'], fe.inputs['Factor'])
        fonte_cor = fe.outputs['Result']
    else:
        fonte_cor = base.outputs[0]
    mc = nt.nodes.new('ShaderNodeMix')
    mc.data_type = 'RGBA'
    mc.blend_type = 'MULTIPLY'
    mc.inputs['Factor'].default_value = 1.0
    nt.links.new(fonte_cor, mc.inputs['A'])
    nt.links.new(k2.outputs[0], mc.inputs['B'])
    nt.links.new(mc.outputs['Result'], bs.inputs['Base Color'])
    ra = nt.nodes.new('ShaderNodeMapRange')
    ra.inputs['To Min'].default_value = max(0.05, asp - 0.12)
    ra.inputs['To Max'].default_value = min(1.0, asp + 0.1)
    nt.links.new(nz.outputs['Fac'], ra.inputs['Value'])
    nt.links.new(ra.outputs['Result'], bs.inputs['Roughness'])
    if bump > 0:
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.002
        nt.links.new(fino.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])
    return m


# ------------------------------------------------------------------------------------------------ geometria
GEO = {'V': [], 'F': [], 'M': []}


def bloco(cx, cy, z0, w, d, h, mat, bisel=0.012, sub=2, irreg=0.0, rugas=0.0015, lascas=0.003, yaw=0.0, semente=None,
          cilindro=False, segs=32):
    """Bloco (ou cilindro) de z0 a z0+h centrado em (cx, cy); bisel + subdivisão; lascas/rugas por ruído próprio."""
    r = random.Random(semente if semente is not None else rng.randint(0, 10 ** 9))
    bm = bmesh.new()
    if cilindro:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=0.5, radius2=0.5, depth=1.0)
    else:
        bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * w + r.uniform(-1, 1) * irreg * w
        v.co.y = v.co.y * d + r.uniform(-1, 1) * irreg * d
        v.co.z = (v.co.z + 0.5) * h
    me = bpy.data.meshes.new('tmp')
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('tmp', me)
    col.objects.link(ob)
    if bisel > 0:
        bv = ob.modifiers.new('bisel', 'BEVEL')
        bv.width = min(bisel, 0.45 * min(w, d, h))
        bv.segments = 3 if sub else 2
        if cilindro:
            bv.limit_method = 'ANGLE'
    if sub:
        ss = ob.modifiers.new('sub', 'SUBSURF')
        ss.levels = sub
        ss.render_levels = sub
    dg = bpy.context.evaluated_depsgraph_get()
    final = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    off = Vector((r.uniform(-500, 500), r.uniform(-500, 500), r.uniform(-500, 500)))
    rot = Matrix.Rotation(math.radians(yaw), 4, 'Z')
    base = len(GEO['V'])
    for v in final.vertices:
        p, n = v.co, v.normal
        k = noise.noise(p * 14.0 + off) * rugas + noise.noise(p * 33.0 + off) * lascas * ((1.0 - abs(n.z)) * 0.6 + 0.4)
        q = rot @ (p + n * k)
        GEO['V'].append((q.x + cx, q.y + cy, q.z + z0))
    for pl in final.polygons:
        GEO['F'].append(tuple(base + i for i in pl.vertices))
        GEO['M'].append(ORDEM.index(mat))
    bpy.data.meshes.remove(final)


def fileira(x0, x1, comp, juntas, faz):
    """Divide [x0, x1] em pedaços de comprimento sorteado (normalizados) e chama faz(cx, comprimento)."""
    L = x1 - x0
    cs = []
    while sum(cs) < L:
        cs.append(rng.uniform(*comp))
    k = L / sum(cs)
    x = x0
    for c in cs:
        c *= k
        faz(x + c / 2, c - juntas)
        x += c


def meio_fio_pedra():
    fileira(-1.0, 1.0, (0.5, 0.9), 0.008, lambda cx, c: bloco(cx, 0.0, -0.12, c, 0.16, 0.25, 'pedra', bisel=0.016,
                                                              irreg=0.012, rugas=0.002, lascas=0.004))


def canaleta_pedra():
    for y in (-0.165, 0.165):
        fileira(-1.0, 1.0, (0.35, 0.6), 0.008, lambda cx, c, y=y: bloco(cx, y, -0.15, c, 0.09, 0.15, 'pedra', bisel=0.012,
                                                                        irreg=0.01, lascas=0.004))
    fileira(-1.0, 1.0, (0.4, 0.6), 0.008, lambda cx, c: bloco(cx, 0.0, -0.17, c, 0.235, 0.10, 'pedra', bisel=0.01,
                                                              irreg=0.008, lascas=0.003))


def degraus_pedra():
    for k in range(3):
        y0 = k * 0.32
        topo = 0.16 * (k + 1)
        prof = 0.96 - y0
        fileira(-1.0, 1.0, (0.55, 1.0), 0.008, lambda cx, c, y0=y0, topo=topo, prof=prof:
                bloco(cx, y0 + prof / 2, 0.0, c, prof - 0.004, topo, 'pedra', bisel=0.022, irreg=0.006, lascas=0.006))


def bueiro_ferro():
    S, f = 0.70, 0.12
    for (cx, cy, w, d) in ((0, (S - f) / 2, S, f), (0, -(S - f) / 2, S, f), ((S - f) / 2, 0, f, S - 2 * f - 0.008),
                           (-(S - f) / 2, 0, f, S - 2 * f - 0.008)):
        bloco(cx, cy, -0.18, w - 0.006, d - 0.006, 0.18, 'pedra', bisel=0.012, irreg=0.008, lascas=0.004)
    vao = S - 2 * f
    n = 9
    for i in range(n):
        bloco(-vao / 2 + (i + 0.5) * vao / n, 0.0, -0.05, 0.02, vao, 0.04, 'ferro', bisel=0.003, sub=0, rugas=0.0006, lascas=0.0)
    for y in (-vao / 4, vao / 4):
        bloco(0.0, y, -0.055, vao, 0.018, 0.035, 'ferro', bisel=0.003, sub=0, rugas=0.0006, lascas=0.0)
    bloco(0.0, 0.0, -0.3, vao, vao, 0.02, 'escuro', bisel=0.0, sub=0, rugas=0.0, lascas=0.0)


def meio_fio_tec():
    bloco(0.0, 0.0, -0.12, 2.0 - 0.006, 0.18, 0.27, 'concreto', bisel=0.006, sub=0, rugas=0.0008, lascas=0.0015)
    # cantoneira de aço na quina de fora (topo + face) e parafusos a cada 50 cm
    bloco(0.0, 0.07, 0.15, 2.0 - 0.01, 0.045, 0.006, 'aco', bisel=0.002, sub=0, rugas=0.0002, lascas=0.0)
    bloco(0.0, 0.093, 0.09, 2.0 - 0.01, 0.006, 0.066, 'aco', bisel=0.002, sub=0, rugas=0.0002, lascas=0.0)
    for i in range(4):
        bloco(-0.75 + i * 0.5, 0.07, 0.156, 0.016, 0.016, 0.005, 'aco', bisel=0.004, sub=1, rugas=0.0, lascas=0.0, cilindro=True)


def canaleta_grade():
    for y in (-0.16, 0.16):
        bloco(0.0, y, -0.25, 2.0 - 0.006, 0.08, 0.25, 'concreto', bisel=0.005, sub=0, rugas=0.0008, lascas=0.0015)
    bloco(0.0, 0.0, -0.27, 2.0 - 0.006, 0.24, 0.05, 'concreto', bisel=0.004, sub=0, rugas=0.0008, lascas=0.001)
    bloco(0.0, 0.0, -0.22, 2.0 - 0.01, 0.235, 0.004, 'escuro', bisel=0.0, sub=0, rugas=0.0, lascas=0.0)
    # moldura de aço e barras da grade (a cada 3 cm), no nível da rua
    for y in (-0.115, 0.115):
        bloco(0.0, y, -0.03, 2.0 - 0.01, 0.012, 0.03, 'aco', bisel=0.002, sub=0, rugas=0.0002, lascas=0.0)
    n = int(1.98 / 0.03)
    for i in range(n):
        bloco(-0.99 + (i + 0.5) * 1.98 / n, 0.0, -0.028, 0.008, 0.222, 0.026, 'aco', bisel=0.0015, sub=0, rugas=0.0001, lascas=0.0)


def degraus_tec():
    for k in range(3):
        y0 = k * 0.30
        topo = 0.16 * (k + 1)
        prof = 0.90 - y0
        bloco(0.0, y0 + prof / 2, 0.0, 2.0 - 0.004, prof - 0.004, topo, 'concreto', bisel=0.005, sub=0, rugas=0.0007, lascas=0.0012)
        # friso de aço no bico do degrau e LED no espelho
        bloco(0.0, y0 + 0.03, topo, 2.0 - 0.04, 0.06, 0.004, 'aco', bisel=0.0015, sub=0, rugas=0.0002, lascas=0.0)
        bloco(0.0, y0 - 0.001, topo - 0.05, 1.9, 0.006, 0.012, 'led', bisel=0.002, sub=0, rugas=0.0, lascas=0.0)


def tampa_manutencao():
    # colar de concreto 1 m com furo (4 blocos em volta + cantos chanfrados pelos próprios blocos)
    S, R = 1.0, 0.41
    for (cx, cy, w, d) in ((0, (S + 2 * R) / 4, S, (S - 2 * R) / 2), (0, -(S + 2 * R) / 4, S, (S - 2 * R) / 2),
                           ((S + 2 * R) / 4, 0, (S - 2 * R) / 2, 2 * R - 0.006), (-(S + 2 * R) / 4, 0, (S - 2 * R) / 2, 2 * R - 0.006)):
        bloco(cx, cy, -0.2, w - 0.006, d - 0.006, 0.2, 'concreto', bisel=0.005, sub=0, rugas=0.0008, lascas=0.0015)
    # tampa de aço redonda: disco, anéis em relevo e nervuras radiais, 6 parafusos
    bloco(0.0, 0.0, -0.03, 0.8, 0.8, 0.03, 'aco', bisel=0.006, sub=0, rugas=0.0003, lascas=0.0, cilindro=True, segs=64)
    for raio in (0.18, 0.3):
        for a in range(24):
            ang = 2 * math.pi * a / 24
            bloco(math.cos(ang) * raio, math.sin(ang) * raio, 0.0, 0.05, 0.012, 0.004, 'aco', bisel=0.0015, sub=0,
                  rugas=0.0, lascas=0.0, yaw=math.degrees(ang) + 90)
    for a in range(8):
        ang = 2 * math.pi * a / 8
        bloco(math.cos(ang) * 0.24, math.sin(ang) * 0.24, 0.0, 0.11, 0.014, 0.004, 'aco', bisel=0.0015, sub=0, rugas=0.0,
              lascas=0.0, yaw=math.degrees(ang))
    for a in range(6):
        ang = 2 * math.pi * a / 6 + 0.26
        bloco(math.cos(ang) * 0.365, math.sin(ang) * 0.365, 0.0, 0.022, 0.022, 0.006, 'aco', bisel=0.005, sub=1, rugas=0.0,
              lascas=0.0, cilindro=True)


PECAS = {'meio_fio_pedra': meio_fio_pedra, 'canaleta_pedra': canaleta_pedra, 'degraus_pedra': degraus_pedra,
         'bueiro_ferro': bueiro_ferro, 'meio_fio_tec': meio_fio_tec, 'canaleta_grade': canaleta_grade,
         'degraus_tec': degraus_tec, 'tampa_manutencao': tampa_manutencao}
PECAS[PECA]()
log('%d vértices, %d faces' % (len(GEO['V']), len(GEO['F'])))
me = bpy.data.meshes.new(PECA)
me.from_pydata(GEO['V'], [], GEO['F'])
usados = sorted(set(GEO['M']))
mats = {}
for i in usados:
    mats[i] = material_bake(ORDEM[i])
    me.materials.append(mats[i])
remap = {i: k for k, i in enumerate(usados)}
me.polygons.foreach_set('material_index', [remap[m] for m in GEO['M']])
for pl in me.polygons:
    pl.use_smooth = True
ob = bpy.data.objects.new(PECA, me)
col.objects.link(ob)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
# UV único para o bake (Smart UV)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004)
bpy.ops.object.mode_set(mode='OBJECT')
log('UV pronto')

# ------------------------------------------------------------------------------------------------------ bake
NOME = ''.join(p.capitalize() for p in PECA.split('_'))
pasta = os.path.join(SAIDA, PECA)
os.makedirs(pasta, exist_ok=True)
imgs = {}
for k, srgb in (('BC', True), ('R', False), ('N', False)):
    imgs[k] = bpy.data.images.new('T_%s_%s' % (NOME, k), RES, RES)
    imgs[k].colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
nos = {}
for m in mats.values():
    n = m.node_tree.nodes.new('ShaderNodeTexImage')
    m.node_tree.nodes.active = n
    nos[m.name] = n


def bake(tipo, img, amostras=1, **kw):
    for n in nos.values():
        n.image = imgs[img]
    cena.cycles.samples = amostras
    bpy.ops.object.bake(type=tipo, margin=8, use_clear=True, **kw)
    log('bake %s' % tipo)


bake('DIFFUSE', 'BC', amostras=24, pass_filter={'COLOR'})
bake('ROUGHNESS', 'R')
bake('NORMAL', 'N', amostras=4, normal_space='TANGENT', normal_r='POS_X', normal_g='POS_Y', normal_b='POS_Z')
for k, img in imgs.items():
    img.filepath_raw = os.path.join(pasta, img.name + '.png')
    img.file_format = 'PNG'
    img.save()

# --------------------------------------------------------------------------------------- materiais de exportação
for i, m in mats.items():
    cor, var, asp, metal, emis, bump = MATERIAIS[ORDEM[i]]
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in ('OUTPUT_MATERIAL',):
            nt.nodes.remove(n)
    bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bs.outputs['BSDF'], nt.nodes['Material Output'].inputs['Surface'])
    tbc = nt.nodes.new('ShaderNodeTexImage')
    tbc.image = imgs['BC']
    nt.links.new(tbc.outputs['Color'], bs.inputs['Base Color'])
    tr = nt.nodes.new('ShaderNodeTexImage')
    tr.image = imgs['R']
    nt.links.new(tr.outputs['Color'], bs.inputs['Roughness'])
    tn = nt.nodes.new('ShaderNodeTexImage')
    tn.image = imgs['N']
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Metallic'].default_value = metal
    if emis:
        bs.inputs['Emission Color'].default_value = (emis[0][0], emis[0][1], emis[0][2], 1)
        bs.inputs['Emission Strength'].default_value = emis[1]
    m.name = 'M_%s_%s' % (NOME, ORDEM[i])
arq = os.path.join(pasta, 'SM_%s.glb' % NOME)
bpy.ops.export_scene.gltf(filepath=arq, export_format='GLB', use_selection=False, export_yup=True)
dims = [round(max(v[i] for v in GEO['V']) - min(v[i] for v in GEO['V']), 3) for i in range(3)]
info = {'peca': PECA, 'nome': NOME, 'glb': arq, 'vertices': len(GEO['V']), 'faces': len(GEO['F']),
        'materiais': [ORDEM[i] for i in usados], 'dimensoes_m': dims, 'total_s': round(time.time() - t0, 1)}
json.dump(info, open(os.path.join(pasta, 'info.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('PECAS ' + json.dumps(info, ensure_ascii=False))
