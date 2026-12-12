"""Luvas do Kael v2 = mão do MetaHuman + material de luva (Blender 5.2), 2026-12-06:
    blender -b --factory-startup -P Tools/ArmorPipeline/luva_mh.py -- previa|exportar
Pedido (brief P1 + escolha do usuário "Mão MetaHuman + luva"): a manopla Meshy tem os dedos com pesos bagunçados
(indicador/polegar presos ao osso da mão, só a ponta dobra) e a palma com triângulos esticados do ajuste de colisão.
Entradas (NÃO são alteradas): Data/ArmorPipeline/Kael/Armored_Gauntlet/SKM_Kael_Armored_Gauntlet.fbx e
Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx.
1. Manopla _fix (Data/ArmorPipeline/Kael/Armored_Gauntlet_fix/): mesma malha (100 % dos triângulos), com máscara em cor de
   vértice R (1 = visível, 0 = oculto). A prévia mostrou que a mão da manopla NÃO coincide com a mão do MetaHuman (dedos
   ~4 cm maiores e girados): a placa do dorso flutuaria sobre a luva. Por isso fica só o bracelete do antebraço; tudo
   depois do pulso (eixo cotovelo -> pulso do corpo, CORTE / CORTE_MAO) é oculto. Material mascarado
   (M_EZ_ArmaduraMeshy_MantoMascara, clip 0,5) usa o R.
2. Luvas (Data/ArmorPipeline/Kael/Luvas_MetaHuman/): a mão do corpo MetaHuman (dedos separados, pesos originais do
   MetaHuman) recortada até PUNHO m acima do pulso (fica sob o bracelete), engrossada ESPESSURA m (couro), UV nova e
   texturas assadas no Cycles: couro escuro + veias azuis (o mestre M_EZ_ArmaduraMeshy brilha onde a cor é azul),
   metal/rugosidade (G = rugosidade, B = metal) e normal (DirectX, verde invertido) com grão de couro e veias em sulco.
Fotos: Docs/Evidencias/Kael_Luvas/. Imprime LUVA {json}.
"""
import json
import math
import os
import re
import shutil
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Quaternion, Vector

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
ORIG = RAIZ + 'Data/ArmorPipeline/Kael/Armored_Gauntlet/'
SAI_M = RAIZ + 'Data/ArmorPipeline/Kael/Armored_Gauntlet_fix/'
SAI_L = RAIZ + 'Data/ArmorPipeline/Kael/Luvas_MetaHuman/'
FOTOS = RAIZ + 'Docs/Evidencias/Kael_Luvas/'
CORPO_FBX = RAIZ + 'Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx'
CORTE = 0.005        # m além do pulso (eixo cotovelo -> pulso): tudo da manopla depois disso fica oculto
CORTE_MAO = -0.01    # m: vértices com peso na mão/dedos já somem a partir de 1 cm antes do pulso
PUNHO = 0.06         # m de antebraço que a luva cobre acima do pulso (por baixo do bracelete)
ESPESSURA = 0.0015   # m: couro sobre a pele
TEX = 2048
modo = (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['previa'])[0]
t0 = time.time()
R = {'modo': modo}
os.makedirs(FOTOS, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene


def importar(fbx):
    antes = set(cena.objects)
    bpy.ops.import_scene.fbx(filepath=fbx, automatic_bone_orientation=False, ignore_leaf_bones=False)
    novos = [o for o in cena.objects if o not in antes]
    return [o for o in novos if o.type == 'ARMATURE'][0], [o for o in novos if o.type == 'MESH'][0]


arm, luva = importar(ORIG + 'SKM_Kael_Armored_Gauntlet.fbx')
arm_c, corpo = importar(CORPO_FBX)
R['tris'] = sum(len(p.vertices) - 2 for p in luva.data.polygons)
B = arm_c.data.bones
MAO = {s: {b.name for b in B['hand_' + s].children_recursive} | {'hand_' + s} for s in 'lr'}
DEDO = re.compile(r'^(index|middle|ring|pinky)_0[123]_[lr]$|^thumb_0[23]_[lr]$')


def osso(n):
    return np.array(arm_c.matrix_world @ B[n].head_local)


def dominante(ob):
    nomes = {g.index: g.name for g in ob.vertex_groups}
    dom = []
    for v in ob.data.vertices:
        best, bw = None, -1.0
        for g in v.groups:
            if g.weight > bw:
                best, bw = g.group, g.weight
        dom.append(nomes.get(best, '-'))
    return dom


def coords(ob):
    co = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get('co', co)
    M = np.array(ob.matrix_world)
    return co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


def quadro(s):
    """Referencial da mão: o = pulso, u = pulso -> nós dos dedos, w = indicador -> mínimo, n = normal do DORSO."""
    o = osso('hand_' + s)
    k = (osso('index_01_' + s) + osso('pinky_01_' + s)) / 2
    u = k - o
    L = np.linalg.norm(u)
    u /= L
    lat = osso('pinky_01_' + s) - osso('index_01_' + s)
    w = lat - lat.dot(u) * u
    W = np.linalg.norm(w)
    w /= W
    n = np.cross(u, w)
    n /= np.linalg.norm(n)
    palma = osso('wrist_inner_' + s) if 'wrist_inner_' + s in B else osso('thumb_02_' + s)
    if (palma - o).dot(n) > 0:     # wrist_inner fica do lado da PALMA: n aponta para o dorso
        n = -n
    f = o - osso('lowerarm_' + s)
    f /= np.linalg.norm(f)
    R.setdefault('quadro', {})[s] = {'L_cm': round(float(L) * 100, 1), 'larg_cm': round(float(W) * 100, 1),
                                     'palma_h_cm': round(float((palma - o).dot(n)) * 100, 2),
                                     'polegar_h_cm': round(float((osso('thumb_02_' + s) - o).dot(n)) * 100, 2)}
    return dict(o=o, u=u, L=L, w=w, W=W, n=n, f=f, idx=osso('index_01_' + s))


Q = {s: quadro(s) for s in 'lr'}

# ---- 1. máscara da manopla ----
dl = dominante(luva)
co = coords(luva)
lado = np.array([n[-1] if n[-2:] in ('_l', '_r') else '?' for n in dl])
na_mao = np.array([n in MAO['l'] or n in MAO['r'] for n in dl])
oculto = np.zeros(len(dl), bool)
for s, sx in (('l', 1), ('r', -1)):
    q = Q[s]
    d = (co - q['o']) @ q['f']
    oc = (co[:, 0] * sx > 0.25) & ((d > CORTE) | ((lado == s) & na_mao & (d > CORTE_MAO)))
    oculto |= oc
    R['mascara_' + s] = {'na_mao': int(((lado == s) & na_mao).sum()), 'ocultos': int(oc.sum()),
                         'ocultos_sem_peso_mao': int((oc & ~na_mao).sum())}
R['ocultos'] = {'vertices': int(oculto.sum()), 'pct': round(100.0 * oculto.sum() / len(dl), 1)}
me = luva.data
for at in list(me.color_attributes):
    me.color_attributes.remove(at)
cor = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='POINT')
vals = np.tile(np.array([1.0, 0.55, 0.15, 1.0], np.float32), (len(dl), 1))   # visível: R=1 (laranja na foto)
vals[oculto] = (0.0, 0.55, 1.0, 1.0)                                       # oculto: R=0 (azul na foto)
cor.data.foreach_set('color', vals.ravel())
me.color_attributes.active_color = cor

# ---- 2. luvas: mão do MetaHuman ----
dc = dominante(corpo)
cc = coords(corpo)
inclui = np.array([n in MAO['l'] or n in MAO['r'] for n in dc])
for s, sx in (('l', 1), ('r', -1)):
    q = Q[s]
    m = (cc[:, 0] * sx > 0.25)
    d = (cc - q['o']) @ q['f']
    perto = np.linalg.norm(cc - q['o'], axis=1) < 0.25
    inclui |= m & perto & (d > -PUNHO)
luvas = corpo.copy()
luvas.data = corpo.data.copy()
luvas.name = 'SKM_Kael_Luvas_MetaHuman'
cena.collection.objects.link(luvas)
bm = bmesh.new()
bm.from_mesh(luvas.data)
bm.verts.ensure_lookup_table()
fora = [f for f in bm.faces if not all(inclui[v.index] for v in f.verts)]
bmesh.ops.delete(bm, geom=fora, context='FACES')
soltos = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=soltos, context='VERTS')
bm.normal_update()
esc = luvas.matrix_world.to_scale()[0]
for v in bm.verts:
    v.co += v.normal * (ESPESSURA / esc)
bm.to_mesh(luvas.data)
bm.free()
lm = luvas.data
R['luvas'] = {'vertices': len(lm.vertices), 'tris': sum(len(p.vertices) - 2 for p in lm.polygons)}
cl = coords(luvas)
R['luvas']['caixa_m'] = [cl.min(0).round(3).tolist(), cl.max(0).round(3).tolist()]

# ---- fotos ----
cena.render.engine = 'BLENDER_WORKBENCH'
cena.display.shading.light = 'STUDIO'
cena.render.resolution_x, cena.render.resolution_y = 800, 640
cd = bpy.data.cameras.new('cam')
cd.type = 'ORTHO'
cd.ortho_scale = 0.36
cam = bpy.data.objects.new('cam', cd)
cena.collection.objects.link(cam)
cena.camera = cam
corpo.hide_render = True


def foto(arq, s, vista):
    q = Q[s]
    alvo = Vector((q['o'] + q['u'] * q['L'] * 0.9).tolist())
    dirs = {'dorso': Vector(q['n'].tolist()), 'palma': -Vector(q['n'].tolist()),
            'lado': Vector((-q['w']).tolist())}
    dv = dirs[vista].normalized()
    cam.location = alvo + dv * 1.0
    cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler()
    cena.render.filepath = arq
    bpy.ops.render.render(write_still=True)
    return arq


def folha(partes, saida, cols):
    imgs = [bpy.data.images.load(p) for p in partes]
    w, h = imgs[0].size
    lin = (len(imgs) + cols - 1) // cols
    px = np.zeros((h * lin, w * cols, 4), np.float32)
    for i, im in enumerate(imgs):
        a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
        r_, c_ = lin - 1 - i // cols, i % cols
        px[r_ * h:(r_ + 1) * h, c_ * w:(c_ + 1) * w] = a
    j = bpy.data.images.new('folha', w * cols, h * lin)
    j.pixels[:] = px.ravel()
    j.filepath_raw = saida
    j.file_format = 'PNG'
    j.save()
    return saida


if modo == 'previa':
    cena.display.shading.color_type = 'VERTEX'
    luvas.hide_render = False
    partes = []
    for s in 'lr':
        for vista in ('dorso', 'palma', 'lado'):
            partes.append(foto(bpy.app.tempdir + 'p_%s_%s.png' % (s, vista), s, vista))
    R['foto'] = folha(partes, FOTOS + 'luva_mascara_previa.png', 3)
    R['segundos'] = round(time.time() - t0, 1)
    print('LUVA ' + json.dumps(R, ensure_ascii=False))
    raise SystemExit

# ---- 3. UV nova + texturas assadas (Cycles) ----
for o in cena.objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = luvas
luvas.select_set(True)
while lm.uv_layers:
    lm.uv_layers.remove(lm.uv_layers[0])
lm.uv_layers.new(name='UVLuva')
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004, scale_to_bounds=True)
bpy.ops.object.mode_set(mode='OBJECT')

mat = bpy.data.materials.new('MI_Kael_Luvas_MetaHuman')
mat.use_nodes = True
nt = mat.node_tree
N, Lk = nt.nodes, nt.links
N.clear()
out = N.new('ShaderNodeOutputMaterial')
geo = N.new('ShaderNodeNewGeometry')   # posição no MUNDO em metros (o objeto do corpo está em cm, escala 0,01)


def no(tipo, **kv):
    n = N.new(tipo)
    for k, v in kv.items():
        if k.startswith('i_'):
            n.inputs[k[2:].replace('_', ' ')].default_value = v
        else:
            setattr(n, k, v)
    return n


def mrange(src, a, b, c, d):
    m = no('ShaderNodeMapRange')
    Lk.new(src, m.inputs['Value'])
    m.inputs['From Min'].default_value, m.inputs['From Max'].default_value = a, b
    m.inputs['To Min'].default_value, m.inputs['To Max'].default_value = c, d
    return m.outputs['Result']


def math_(op, a, b, c=None):
    m = no('ShaderNodeMath', operation=op)
    for i, x in enumerate((a, b, c)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            m.inputs[i].default_value = x
        else:
            Lk.new(x, m.inputs[i])
    return m.outputs[0]


# veias: bordas de Voronoi distorcidas, só em parte das bordas (ruído baixo) -> rede de rachaduras como no manto/armadura
nd = no('ShaderNodeTexNoise', i_Scale=8.0, i_Detail=2.0)
Lk.new(geo.outputs['Position'], nd.inputs['Vector'])
sub = no('ShaderNodeVectorMath', operation='SUBTRACT')
Lk.new(nd.outputs['Color'], sub.inputs[0])
sub.inputs[1].default_value = (0.5, 0.5, 0.5)
ma = no('ShaderNodeVectorMath', operation='MULTIPLY_ADD')
Lk.new(sub.outputs[0], ma.inputs[0])
ma.inputs[1].default_value = (0.012, 0.012, 0.012)
Lk.new(geo.outputs['Position'], ma.inputs[2])
vor = no('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i_Scale=45.0)
Lk.new(ma.outputs[0], vor.inputs['Vector'])
linha = mrange(vor.outputs['Distance'], 0.015, 0.045, 1.0, 0.0)
ns = no('ShaderNodeTexNoise', i_Scale=14.0, i_Detail=1.0)
Lk.new(geo.outputs['Position'], ns.inputs['Vector'])
parte = mrange(ns.outputs['Fac'], 0.45, 0.58, 0.0, 1.0)
veia = math_('MULTIPLY', linha, parte)
ng = no('ShaderNodeTexNoise', i_Scale=380.0, i_Detail=6.0, i_Roughness=0.6)
Lk.new(geo.outputs['Position'], ng.inputs['Vector'])
rampa = no('ShaderNodeValToRGB')
el = rampa.color_ramp.elements
el[0].position, el[0].color = 0.3, (0.010, 0.011, 0.014, 1)
el[1].position, el[1].color = 0.7, (0.032, 0.034, 0.041, 1)
Lk.new(ng.outputs['Fac'], rampa.inputs['Fac'])
mx = no('ShaderNodeMix', data_type='RGBA')
sock = lambda col, nome: [s for s in col if s.name == nome and s.type == 'RGBA'][0]
Lk.new(veia, mx.inputs['Factor'])
Lk.new(rampa.outputs['Color'], sock(mx.inputs, 'A'))
sock(mx.inputs, 'B').default_value = (0.025, 0.09, 0.85, 1)
alb = sock(mx.outputs, 'Result')
em_cor = no('ShaderNodeEmission')
Lk.new(alb, em_cor.inputs['Color'])
rug = math_('MULTIPLY_ADD', veia, -0.28, math_('MULTIPLY_ADD', ng.outputs['Fac'], 0.1, 0.5))
cmb = no('ShaderNodeCombineXYZ', i_X=1.0, i_Z=0.0)
Lk.new(rug, cmb.inputs['Y'])
em_mr = no('ShaderNodeEmission')
Lk.new(cmb.outputs[0], em_mr.inputs['Color'])
altura = math_('MULTIPLY_ADD', veia, -0.6, math_('MULTIPLY', ng.outputs['Fac'], 0.35))
bump = no('ShaderNodeBump', i_Strength=0.5, i_Distance=0.0006)
Lk.new(altura, bump.inputs['Height'])
bsdf = no('ShaderNodeBsdfPrincipled')
Lk.new(alb, bsdf.inputs['Base Color'])
Lk.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
lm.materials.clear()
lm.materials.append(mat)
for p in lm.polygons:
    p.material_index = 0

cena.render.engine = 'CYCLES'
cena.cycles.device = 'CPU'
cena.render.bake.margin = 8
os.makedirs(SAI_L, exist_ok=True)
imgs = {}
for nome, espaco, tipo, saida, amostras in (('albedo', 'sRGB', 'EMIT', em_cor, 1),
                                            ('metallic_roughness', 'Non-Color', 'EMIT', em_mr, 1),
                                            ('normal', 'Non-Color', 'NORMAL', bsdf, 4)):
    im = bpy.data.images.new('T_Kael_Luvas_MetaHuman_' + nome, TEX, TEX, alpha=False)
    im.colorspace_settings.name = espaco
    tn = N.new('ShaderNodeTexImage')
    tn.image = im
    N.active = tn
    Lk.new(saida.outputs[0], out.inputs['Surface'])
    cena.cycles.samples = amostras
    tb = time.time()
    if tipo == 'NORMAL':
        bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', margin=8, use_clear=True)
        px = np.array(im.pixels[:], np.float32).reshape(-1, 4)
        px[:, 1] = 1.0 - px[:, 1]          # Unreal = DirectX (verde para baixo)
        im.pixels[:] = px.ravel()
    else:
        bpy.ops.object.bake(type='EMIT', margin=8, use_clear=True)
    im.filepath_raw = SAI_L + 'T_Kael_Luvas_MetaHuman_%s.png' % nome
    im.file_format = 'PNG'
    im.save()
    imgs[nome] = tn
    R.setdefault('bake_s', {})[nome] = round(time.time() - tb, 1)
Lk.new(bsdf.outputs[0], out.inputs['Surface'])
N.active = imgs['albedo']

# ---- 4. fotos: mão aberta e punho (manopla sem a parte oculta + luvas texturizadas) ----
cena.render.engine = 'BLENDER_WORKBENCH'
cena.display.shading.color_type = 'TEXTURE'
vis = luva.copy()
vis.data = luva.data.copy()
cena.collection.objects.link(vis)
bm = bmesh.new()
bm.from_mesh(vis.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(oculto)[0]], context='VERTS')
bm.to_mesh(vis.data)
bm.free()
for md in vis.modifiers:
    if md.type == 'ARMATURE':
        md.object = arm_c
luva.hide_render = True


def girar(nome, ang, eixo_arm):
    pbn = arm_c.pose.bones[nome]
    loc = (B[nome].matrix_local.to_3x3().inverted() @ eixo_arm).normalized()
    pbn.rotation_mode = 'QUATERNION'
    pbn.rotation_quaternion = Quaternion(loc, math.radians(ang))


partes = []
for estado in ('aberta', 'punho'):
    if estado == 'punho':
        for s in 'lr':
            eixo = (B['pinky_01_' + s].head_local - B['index_01_' + s].head_local).normalized()
            palma = B['wrist_inner_' + s].head_local

            def ponta():
                bpy.context.view_layer.update()
                return arm_c.pose.bones['index_03_' + s].tail
            girar('index_01_' + s, 60, eixo)
            d1 = (ponta() - palma).length
            girar('index_01_' + s, -60, eixo)
            d2 = (ponta() - palma).length
            sinal = 1 if d1 < d2 else -1
            for dedo in ('index', 'middle', 'ring', 'pinky'):
                for fz, ang in (('01', 70), ('02', 85), ('03', 55)):
                    girar('%s_%s_%s' % (dedo, fz, s), sinal * ang, eixo)
            for fz, ang in (('02', 25), ('03', 35)):
                girar('thumb_%s_%s' % (fz, s), sinal * ang, eixo)
        bpy.context.view_layer.update()
    for s in 'lr':
        for vista in ('dorso', 'palma', 'lado'):
            partes.append(foto(bpy.app.tempdir + 'f_%s_%s_%s.png' % (estado, s, vista), s, vista))
R['foto'] = folha(partes, FOTOS + 'luva_mh_aberta_punho.png', 3)
for pbn in arm_c.pose.bones:
    pbn.rotation_quaternion = (1, 0, 0, 0)
bpy.data.objects.remove(vis)
luva.hide_render = False

# ---- 5. exportação (cópias _fix / peça nova; originais intactos) ----
assert sum(len(p.vertices) - 2 for p in luva.data.polygons) == R['tris'], 'número de triângulos mudou'
os.makedirs(SAI_M, exist_ok=True)
for f in os.listdir(ORIG):
    if f.endswith('.png'):
        shutil.copy2(ORIG + f, SAI_M + f.replace('Armored_Gauntlet', 'Armored_Gauntlet_fix'))


def exportar(a, ob, nome, pasta):
    for o in cena.objects:
        o.select_set(False)
    a.select_set(True)
    ob.select_set(True)
    ob.name = nome
    saida = pasta + nome + '.fbx'
    bpy.ops.export_scene.fbx(filepath=saida, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                             bake_anim=False, path_mode='AUTO', embed_textures=False, mesh_smooth_type='FACE',
                             use_armature_deform_only=False, colors_type='LINEAR')
    return saida


R['fbx_manopla'] = exportar(arm, luva, 'SKM_Kael_Armored_Gauntlet_fix', SAI_M)
R['fbx_luvas'] = exportar(arm_c, luvas, 'SKM_Kael_Luvas_MetaHuman', SAI_L)
R['segundos'] = round(time.time() - t0, 1)
for pasta in (SAI_M, SAI_L):
    json.dump(R, open(pasta + 'relatorio.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LUVA ' + json.dumps(R, ensure_ascii=False))
