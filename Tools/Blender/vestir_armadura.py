"""Veste as peças reduzidas da armadura (Tools/Blender/reduzir_pecas.py) no corpo riggado do Kael (sem alterar os
originais):
    "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P Tools/Blender/vestir_armadura.py -- <corpo_rig.glb> <pasta_reduzida> <saida.glb> <pasta_fotos>
1. Lê as juntas do esqueleto (pelvis, spine_03, neck_01, upperarm, lowerarm, hand, thigh, calf, foot).
2. Encaixa cada peça pela região do corpo (escala uniforme, a forma da peça não é deformada):
   colete: ombro a ombro na largura, topo no pescoço; casaco: largura dos ombros, gola no pescoço;
   calça: altura da cintura ao chão; manoplas: comprimento do antebraço+mão, giradas no eixo do antebraço (pose A).
3. Shrinkwrap "por fora" com folga de 6 mm: nenhum vértice da roupa fica dentro do corpo.
4. Pesos copiados do corpo (Data Transfer, face mais próxima) e modificador Armature: a roupa segue os ossos.
5. Exporta corpo + roupas num GLB e fotografa de frente, lado e costas (Workbench com textura).
Imprime VESTIR {json}."""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index('--') + 1:]
corpo_glb, pasta, saida, fotos = [os.path.abspath(x) for x in a[:4]]
os.makedirs(fotos, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=corpo_glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
corpo = next(o for o in bpy.data.objects if o.type == 'MESH')
rel = {'pecas': {}}


def junta(nome, cauda=False):
    b = arm.data.bones.get(nome)
    return arm.matrix_world @ (b.tail_local if cauda else b.head_local) if b else None


J = {n: junta(n) for n in ['pelvis', 'spine_03', 'neck_01', 'head', 'upperarm_l', 'upperarm_r', 'lowerarm_l',
                           'lowerarm_r', 'hand_l', 'hand_r', 'thigh_l', 'calf_l', 'foot_l', 'ball_l']}
J['mao_ponta_l'] = junta('hand_l', True)
J['mao_ponta_r'] = junta('hand_r', True)
chao = min((corpo.matrix_world @ v.co).z for v in corpo.data.vertices)
rel['juntas'] = {k: [round(c, 3) for c in v] for k, v in J.items() if v}
rel['chao'] = round(chao, 3)


def caixa(o):
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def importar(nome):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(pasta, nome + '.glb'))
    objs = [o for o in bpy.data.objects if o not in antes and o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.parent = None
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.name = 'EZ_' + nome
    return o


def escalar_para(o, fator, ancora_peca, ancora_corpo):
    o.matrix_world = Matrix.Translation(ancora_corpo) @ Matrix.Scale(fator, 4) @ Matrix.Translation(-ancora_peca)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def alinhar_mangas(o, rel):
    """As mangas do casaco do Meshy vêm mais abertas (≈40°) que os braços do Kael (pose A ≈60°): gira cada manga em
    torno do ombro, no plano frontal, até o ângulo do braço, e ajusta o comprimento até o punho. A rotação entra aos
    poucos a partir da costura do ombro (sem rasgar)."""
    info = {}
    for lado, s in (('l', 1), ('r', -1)):
        ombro = J['upperarm_' + lado]
        punho = J['hand_' + lado]
        cintura = J['pelvis'].z + 0.1
        vs = [v for v in o.data.vertices if s * v.co.x > abs(ombro.x) * 0.9 and v.co.z > cintura]
        if len(vs) < 50:
            continue
        ext = sorted(vs, key=lambda v: s * v.co.x)[-max(20, len(vs) // 30):]          # o punho da manga
        cuff = sum((v.co for v in ext), Vector()) / len(ext)
        a_peca = math.atan2(cuff.z - ombro.z, s * (cuff.x - ombro.x))
        a_braco = math.atan2(punho.z - ombro.z, s * (punho.x - ombro.x))
        d_ang = a_braco - a_peca
        esc = (punho - ombro).length / max(0.05, (cuff - ombro).length)
        for v in vs:
            rx = s * (v.co.x - ombro.x)
            peso = min(1.0, max(0.0, (rx + 0.04) / 0.12))     # 0 na costura, 1 a 8 cm para fora
            dx, dz = rx, v.co.z - ombro.z
            ang = d_ang * peso
            nx = dx * math.cos(ang) - dz * math.sin(ang)
            nz = dx * math.sin(ang) + dz * math.cos(ang)
            k = 1.0 + (esc - 1.0) * peso
            v.co.x = ombro.x + s * nx * k
            v.co.z = ombro.z + nz * k
        info[lado] = {'giro_graus': round(math.degrees(d_ang), 1), 'comprimento': round(esc, 3), 'vertices': len(vs)}
    rel['mangas'] = info


def tirar_maos_do_corpo():
    """A luva cobre a mão inteira: a mão original do corpo (dedos em outra posição) atravessava a luva. Remove as faces
    do corpo cujos vértices são, na maioria, do osso hand_l/hand_r."""
    import bmesh
    idx = {g.index: g.name for g in corpo.vertex_groups}
    maos = {i for i, n in idx.items() if n in ('hand_l', 'hand_r')}
    def mao(v):
        tot = sum(g.weight for g in v.groups)
        return tot > 0 and sum(g.weight for g in v.groups if g.group in maos) / tot > 0.5
    marcados = {v.index for v in corpo.data.vertices if mao(v)}
    # a luva é de meio-dedo (pontas abertas): guarda uma ponta de dedo real do corpo (pele e unha da textura original)
    # de cada mão como modelo; ela é copiada para dentro de cada anel da luva depois (pontas_dos_dedos)
    mw = corpo.matrix_world
    modelo = set()
    for lado in ('l', 'r'):
        gi = corpo.vertex_groups.get('hand_' + lado).index
        H, T = J['hand_' + lado], J['mao_ponta_' + lado]
        a = (T - H).normalized()
        lado_vs = [v for v in corpo.data.vertices if v.index in marcados and any(g.group == gi and g.weight > 0.3 for g in v.groups)]
        if not lado_vs:
            continue
        ponta = max(lado_vs, key=lambda v: ((mw @ v.co) - H).dot(a))
        pp = mw @ ponta.co
        sel = [v.index for v in lado_vs if ((mw @ v.co) - pp).length < 0.024]
        vg = corpo.vertex_groups.get('EZ_ponta_' + lado) or corpo.vertex_groups.new(name='EZ_ponta_' + lado)
        vg.add(sel, 1.0, 'REPLACE')
        modelo |= set(sel)
        rel['ponta_modelo_' + lado] = len(sel)
    bm = bmesh.new()
    bm.from_mesh(corpo.data)
    bm.verts.ensure_lookup_table()
    faces = [f for f in bm.faces if sum(1 for v in f.verts if v.index in marcados) >= 2
             and not all(v.index in modelo for v in f.verts)]
    bmesh.ops.delete(bm, geom=faces, context='FACES')
    bm.to_mesh(corpo.data)
    bm.free()
    rel['maos_removidas_faces'] = len(faces)


DEDOS = ['thumb', 'index', 'middle', 'ring', 'pinky']
ANEIS = {}
COPIAR_PONTAS = False      # copiar a ponta do dedo do corpo: o modelo do Meshy tem dedos fundidos e escuros (garras)


def tampar_dedos(o, lado):
    """Fecha o anel aberto na ponta de cada dedo da luva (meio-dedo) com uma ponta arredondada no material da própria
    luva: buraco preenchido, UV copiada da borda, centro empurrado 45 % do raio para fora. Peso: falange 03."""
    import bmesh
    if lado not in ANEIS:
        return
    mw, inv = o.matrix_world, o.matrix_world.inverted()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uv = bm.loops.layers.uv.active
    dl = bm.verts.layers.deform.verify()
    feitas = 0
    for nome, C, d, r in ANEIS[lado]:
        borda = [e for e in bm.edges if e.is_boundary and all(((mw @ v.co) - C).length < max(0.012, r * 1.8) for v in e.verts)]
        if len(borda) < 3:
            continue
        novas = bmesh.ops.holes_fill(bm, edges=borda, sides=0)['faces']
        for f in novas:
            for lp in f.loops:                      # UV: a do mesmo vértice numa face vizinha
                viz = [l for l in lp.vert.link_loops if l.face is not f]
                if uv and viz:
                    lp[uv].uv = viz[0][uv].uv
        p = bmesh.ops.poke(bm, faces=novas)
        g3 = o.vertex_groups.get('%s_03_%s' % (nome, lado))
        for v in p['verts']:
            v.co = inv @ ((mw @ v.co) + d * r * 0.45)
            if g3:
                v[dl].clear()
                v[dl][g3.index] = 1.0
        feitas += 1
    bm.to_mesh(o.data)
    bm.free()
    rel['tampas_' + lado] = feitas


def pontas_dos_dedos(lado):
    """Copia a ponta de dedo real do corpo (grupo EZ_ponta_<lado>) para dentro de cada anel da luva: eixo na direção
    da última falange, diâmetro 90 % do anel, entrando 4 mm no anel; peso 1 na falange 03 do dedo. Depois apaga o
    modelo."""
    import bmesh
    if lado not in ANEIS or not corpo.vertex_groups.get('EZ_ponta_' + lado):
        rel['pontas_' + lado] = 'sem modelo ou sem anéis'
        return
    gi = corpo.vertex_groups['EZ_ponta_' + lado].index
    H, T = J['hand_' + lado], J['mao_ponta_' + lado]
    a = (T - H).normalized()
    mw, inv = corpo.matrix_world, corpo.matrix_world.inverted()
    bm = bmesh.new()
    bm.from_mesh(corpo.data)
    dl = bm.verts.layers.deform.verify()
    mod_v = {v for v in bm.verts if gi in v[dl]}
    mod_f = [f for f in bm.faces if all(v in mod_v for v in f.verts)]
    if not mod_f:
        bm.free()
        rel['pontas_' + lado] = 'modelo sem faces'
        return
    pts = [mw @ v.co for v in mod_v]
    tmax = max((p - H).dot(a) for p in pts)
    base = [p for p in pts if (p - H).dot(a) < tmax - 0.016] or pts
    B = sum(base, Vector()) / len(base)                # base do modelo
    ponta = max(pts, key=lambda p: (p - H).dot(a))
    a = (ponta - B).normalized()                       # eixo da própria ponta (o dedo do corpo é curvado)
    rt = max(1e-4, sum(((p - B) - a * (p - B).dot(a)).length for p in base) / len(base))
    feitas = 0
    for nome, C, d, r in (ANEIS[lado] if COPIAR_PONTAS else []):
        bone = '%s_03_%s' % (nome, lado)
        g3 = corpo.vertex_groups.get(bone) or corpo.vertex_groups.new(name=bone)
        dup = bmesh.ops.duplicate(bm, geom=mod_f)
        novos = [e for e in dup['geom'] if isinstance(e, bmesh.types.BMVert)]
        R = a.rotation_difference(d).to_matrix()
        s = r * 0.9 / rt
        for v in novos:
            p = mw @ v.co
            ax = (p - B).dot(a)
            rad = (p - B) - a * ax
            v.co = inv @ (C - d * 0.004 + R @ (rad * s + a * ax))
            v[dl].clear()
            v[dl][g3.index] = 1.0
        feitas += 1
    bmesh.ops.delete(bm, geom=list(mod_v), context='VERTS')
    bm.to_mesh(corpo.data)
    bm.free()
    corpo.vertex_groups.remove(corpo.vertex_groups['EZ_ponta_' + lado])
    rel['pontas_' + lado] = feitas


def kmeans(pts, k, iters=25):
    import random
    random.seed(7)
    cs = [pts[int(i * (len(pts) - 1) / (k - 1))] for i in range(k)]
    for _ in range(iters):
        grupos = [[] for _ in range(k)]
        for p in pts:
            grupos[min(range(k), key=lambda i: (p - cs[i]).length_squared)].append(p)
        cs = [sum(g, Vector((0, 0))) / len(g) if g else cs[i] for i, g in enumerate(grupos)]
    return cs


def esqueleto_mao(o, lado):
    """Cria 5 dedos × 3 falanges (nomes do manequim UE5: thumb_01_l … pinky_03_l) a partir dos dedos da própria luva
    e pesa os dedos da luva neles (o resto da luva: mão e antebraço)."""
    s = 1 if lado == 'l' else -1
    H, T = J['hand_' + lado], J['mao_ponta_' + lado]
    a = (T - H).normalized()
    comp = (T - H).length
    # base do plano perpendicular ao eixo: largura da mão ≈ frente-trás (Y) na pose A; n = a × w
    w0 = Vector((0, 1, 0))
    w = (w0 - a * a.dot(w0)).normalized()
    n = a.cross(w)
    mw = o.matrix_world
    pts = []
    for v in o.data.vertices:
        p = mw @ v.co
        t = (p - H).dot(a)
        if t > 0.42 * comp:                       # dos nós dos dedos para a ponta
            d = p - H
            pts.append((v.index, t, Vector((d.dot(w), d.dot(n)))))
    if len(pts) < 200:
        rel['dedos_' + lado] = 'poucos vértices na região dos dedos'
        return
    cs = kmeans([q for _, _, q in pts], 5)
    grupos = {i: [] for i in range(5)}
    for vi, t, q in pts:
        grupos[min(range(5), key=lambda i: (q - cs[i]).length_squared)].append((vi, t, q))
    # polegar: o grupo mais deslocado na direção da palma (n) em relação aos outros; os 4 restantes pela largura
    med_n = sum(c.y for c in cs) / 5
    pol = max(range(5), key=lambda i: abs(cs[i].y - med_n))
    resto = sorted([i for i in range(5) if i != pol], key=lambda i: cs[i].x * (-1 if cs[pol].x > 0 else 1))
    ordem = [pol] + resto[::-1] if False else [pol] + sorted(resto, key=lambda i: abs(cs[i].x - cs[pol].x))
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    inv = arm.matrix_world.inverted()
    info = {}
    for nome, gi in zip(DEDOS, ordem):
        g = grupos[gi]
        if len(g) < 30:
            continue
        t0, t1 = min(t for _, t, _ in g), max(t for _, t, _ in g)
        if nome == 'thumb':                        # o polegar nasce mais perto do punho
            t0 = max(0.15 * comp, t0 - 0.25 * comp)
        cortes = [t0, t0 + (t1 - t0) * 0.45, t0 + (t1 - t0) * 0.75, t1]
        def ponto(t):
            perto = [q for _, tt, q in g if abs(tt - t) < (t1 - t0) * 0.12] or [cs[gi]]
            c = sum(perto, Vector((0, 0))) / len(perto)
            return H + a * t + w * c.x + n * c.y
        # anel da ponta (luva de meio-dedo): centro, direção da última falange e raio
        d3 = (ponto(cortes[3]) - ponto(cortes[2])).normalized()
        anel = [mw @ o.data.vertices[vi].co for vi, t, _ in g if (t - t0) / max(1e-5, t1 - t0) > 0.9]
        if anel:
            C = sum(anel, Vector()) / len(anel)
            raio = sum(((p - C) - d3 * (p - C).dot(d3)).length for p in anel) / len(anel)
            ANEIS.setdefault(lado, []).append((nome, C, d3, raio))
        pai = eb['hand_' + lado]
        for k in range(3):
            b = eb.new('%s_0%d_%s' % (nome, k + 1, lado))
            b.head = inv @ ponto(cortes[k])
            b.tail = inv @ ponto(cortes[k + 1])
            b.parent = pai
            b.use_connect = k > 0
            pai = b
        info[nome] = {'vertices': len(g), 'comp_cm': round((t1 - t0) * 100, 1)}
    bpy.ops.object.mode_set(mode='OBJECT')
    # pesos: cada vértice do dedo na falange da sua altura (mistura com a mão perto do nó)
    for nome, gi in zip(DEDOS, ordem):
        if nome not in info:
            continue
        g = grupos[gi]
        t0, t1 = min(t for _, t, _ in g), max(t for _, t, _ in g)
        if nome == 'thumb':
            t0 = max(0.15 * comp, t0 - 0.25 * comp)
        vgs = [o.vertex_groups.get('%s_0%d_%s' % (nome, k + 1, lado)) or o.vertex_groups.new(name='%s_0%d_%s' % (nome, k + 1, lado))
               for k in range(3)]
        mao = o.vertex_groups.get('hand_' + lado) or o.vertex_groups.new(name='hand_' + lado)
        for vi, t, _ in g:
            u = (t - t0) / max(1e-5, t1 - t0)
            k = 0 if u < 0.45 else (1 if u < 0.75 else 2)
            for gr in o.vertex_groups:            # limpa pesos antigos do vértice
                try:
                    gr.remove([vi])
                except RuntimeError:
                    pass
            if k == 0 and u < 0.12:
                f = u / 0.12
                vgs[0].add([vi], f, 'REPLACE')
                mao.add([vi], 1 - f, 'REPLACE')
            else:
                vgs[k].add([vi], 1.0, 'REPLACE')
    rel['dedos_' + lado] = info


def mao_e_antebraco(o, lado):
    """Sem a mão do corpo, a Data Transfer daria peso de antebraço à palma da luva: daqui até o nó dos dedos é mão."""
    H, T = J['hand_' + lado], J['mao_ponta_' + lado]
    a = (T - H).normalized()
    mw = o.matrix_world
    mao = o.vertex_groups.get('hand_' + lado) or o.vertex_groups.new(name='hand_' + lado)
    ante = o.vertex_groups.get('lowerarm_' + lado) or o.vertex_groups.new(name='lowerarm_' + lado)
    for v in o.data.vertices:
        t = ((mw @ v.co) - H).dot(a)
        if t < -0.03:
            continue
        for gr in o.vertex_groups:
            try:
                gr.remove([v.index])
            except RuntimeError:
                pass
        f = min(1.0, (t + 0.03) / 0.06)
        mao.add([v.index], f, 'REPLACE')
        if f < 1.0:
            ante.add([v.index], 1.0 - f, 'REPLACE')


tirar_maos_do_corpo()
ombros = (J['upperarm_l'] - J['upperarm_r']).length
centro_x = (J['upperarm_l'].x + J['upperarm_r'].x) / 2
centro_y = (J['spine_03'].y)
for arquivo in sorted(os.listdir(pasta)):
    if not arquivo.endswith('.glb'):
        continue
    nome = arquivo[:-4]
    o = importar(nome)
    mn, mx = caixa(o)
    larg, alt = mx.x - mn.x, mx.z - mn.z
    topo = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mx.z))
    base = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    k = nome.lower()
    if 'vest' in k:                 # colete: largura = ombros × 1,15, topo na base do pescoço
        f = ombros * 1.15 / larg
        escalar_para(o, f, topo, Vector((centro_x, centro_y, J['neck_01'].z + 0.02)))
    elif 'coat' in k:               # casaco: pela altura (gola na base da cabeça, barra no meio da canela)
        alvo_topo = J['head'].z + 0.04
        alvo_barra = (J['calf_l'].z + J['foot_l'].z) / 2
        f = (alvo_topo - alvo_barra) / alt
        escalar_para(o, f, topo, Vector((centro_x, centro_y + 0.01, alvo_topo)))
        alinhar_mangas(o, rel)
    elif 'pants' in k:              # calça: da cintura (pelve + 8 cm) ao chão
        f = (J['pelvis'].z + 0.08 - chao) / alt
        escalar_para(o, f, base, Vector((centro_x, centro_y, chao)))
    elif 'gauntlet' in k:           # manopla: comprimento do antebraço+mão, no eixo do antebraço
        lado = 'l' if 'left' in k else 'r'
        ini, fim = J['lowerarm_' + lado], J['mao_ponta_' + lado] or J['hand_' + lado]
        eixo = (fim - ini)
        f = eixo.length * 0.82 / alt
        o.matrix_world = Matrix.Translation(-(topo + base) / 2)
        bpy.ops.object.transform_apply(location=True)
        # a peça vem com os dedos para baixo (−Z) e a proteção do antebraço para cima: −Z aponta para a ponta da mão
        rot = Vector((0, 0, -1)).rotation_difference(eixo.normalized()).to_matrix().to_4x4()
        o.matrix_world = Matrix.Translation((ini + fim) / 2 + eixo.normalized() * 0.02) @ rot @ Matrix.Scale(f, 4)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    else:
        rel['pecas'][nome] = 'sem regra de encaixe'
        continue
    # por fora do corpo, com folga. Luvas não: sem a mão do corpo, os dedos da luva ficavam "dentro" do toco do
    # antebraço e eram puxados até ele (faixas esticadas).
    if 'gauntlet' not in k:
        sw = o.modifiers.new('fora_do_corpo', 'SHRINKWRAP')
        sw.target = corpo
        sw.wrap_method = 'NEAREST_SURFACEPOINT'
        sw.wrap_mode = 'OUTSIDE'
        sw.offset = 0.006
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=sw.name)
    # pesos do corpo
    for g in corpo.vertex_groups:
        if g.name not in o.vertex_groups:
            o.vertex_groups.new(name=g.name)
    dt = o.modifiers.new('pesos', 'DATA_TRANSFER')
    dt.object = corpo
    dt.use_vert_data = True
    dt.data_types_verts = {'VGROUP_WEIGHTS'}
    dt.vert_mapping = 'POLYINTERP_NEAREST'
    dt.layers_vgroup_select_src = 'ALL'
    dt.layers_vgroup_select_dst = 'NAME'
    bpy.ops.object.modifier_apply(modifier=dt.name)
    if 'gauntlet' in k:            # mão da luva e esqueleto dos dedos
        lado = 'l' if 'left' in k else 'r'
        mao_e_antebraco(o, lado)
        esqueleto_mao(o, lado)
        pontas_dos_dedos(lado)     # com COPIAR_PONTAS = False só apaga a ponta-modelo do corpo
        tampar_dedos(o, lado)
        bpy.context.view_layer.objects.active = o
    o.parent = arm
    am = o.modifiers.new('esqueleto', 'ARMATURE')
    am.object = arm
    mn, mx = caixa(o)
    rel['pecas'][nome] = {'escala': round(f, 3), 'faces': len(o.data.polygons),
                          'min': [round(v, 3) for v in mn], 'max': [round(v, 3) for v in mx]}

# fotos
cena = bpy.context.scene
cena.render.engine = 'BLENDER_WORKBENCH'
cena.display.shading.light = 'STUDIO'
cena.display.shading.color_type = 'TEXTURE'
cena.render.resolution_x, cena.render.resolution_y = 800, 1000
mn, mx = caixa(corpo)
centro, alt = (mn + mx) / 2, mx.z - chao
centro.z = chao + alt / 2
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cena.collection.objects.link(cam)
cena.camera = cam
cam.data.type = 'ORTHO'
cam.data.ortho_scale = alt * 1.1
for nome, d in (('frente', Vector((0, -1, 0))), ('lado', Vector((1, 0, 0))), ('costas', Vector((0, 1, 0)))):
    cam.location = centro + d * 6
    cam.rotation_euler = (centro - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cena.render.filepath = os.path.join(fotos, 'vestido_%s.png' % nome)
    bpy.ops.render.render(write_still=True)
# mão esquerda de perto: aberta e com os dedos dobrados pelos ossos novos (prova de que a luva segue o esqueleto)
if J['hand_l'] and arm.data.bones.get('index_01_l'):
    mc = (J['hand_l'] + J['mao_ponta_l']) / 2
    cam.data.ortho_scale = 0.32
    cam.location = mc + Vector((0.35, -1, 0)).normalized() * 3
    cam.rotation_euler = (mc - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cena.render.filepath = os.path.join(fotos, 'mao_l_aberta.png')
    bpy.ops.render.render(write_still=True)
    for pb in arm.pose.bones:
        if pb.name.endswith('_l') and pb.name.split('_')[0] in DEDOS:
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (math.radians(45), 0, 0)
    bpy.context.view_layer.update()
    cena.render.filepath = os.path.join(fotos, 'mao_l_dobrada.png')
    bpy.ops.render.render(write_still=True)
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
bpy.data.objects.remove(cam)
bpy.ops.export_scene.gltf(filepath=saida, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=92)
rel['saida'] = saida
print('VESTIR ' + json.dumps(rel, ensure_ascii=False))
