"""Funções comuns do encaixe das peças Meshy no corpo do Kael v2 (Blender 5.2).
Usado por vestir_previa.py (fotos) e vestir_exportar.py (pesos + FBX). Só transformações: nenhum triângulo removido.
Config: Tools/ArmorPipeline/encaixe_kael.json. Por peça: rot (graus XYZ em volta do centro), auto_pe (ponta do pé
para -Y), z = [baixo, cima] em metros (escala uniforme pela altura), sx/sy (multiplicadores), xy (centro), espelhar.
"""
import math

import bpy
from mathutils import Euler, Matrix, Vector

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'


def caixa(obs):
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def direcao_pe(obs):
    """Direção da ponta do pé (XY) = centro da sola - centro do cano."""
    vs = [o.matrix_world @ o.data.vertices[i].co for o in obs for i in range(0, len(o.data.vertices), 25)]
    zmin = min(v.z for v in vs)
    zmax = max(v.z for v in vs)
    sola = [v for v in vs if v.z < zmin + 0.15 * (zmax - zmin)]
    cano = [v for v in vs if v.z > zmin + 0.7 * (zmax - zmin)]
    cs = sum(sola, Vector()) / len(sola)
    cc = sum(cano, Vector()) / len(cano)
    # eixo longo da sola (PCA no plano XY); o sentido é o que se afasta do cano (o cano fica sobre o calcanhar).
    # Só o centro da sola em relação ao cano deixava a ponta ~20° torta.
    import numpy as np
    xy = np.array([[v.x - cs.x, v.y - cs.y] for v in sola])
    w, V = np.linalg.eigh(np.cov(xy.T))
    eixo = Vector((float(V[0, -1]), float(V[1, -1]), 0)).normalized()
    if eixo.dot(Vector((cs.x - cc.x, cs.y - cc.y, 0))) < 0:
        eixo = -eixo
    return eixo


def importar_corpo(fbx=None):
    bpy.ops.import_scene.fbx(filepath=RAIZ + (fbx or 'Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx'),
                             automatic_bone_orientation=False, ignore_leaf_bones=False)
    arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
    corpo = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
    return arm, corpo


def importar_peca(nome, p=None):
    """GLB da peça: p['arquivo'] (caminho a partir da raiz do projeto) ou SourceArt/Armor/Raw/<nome>.glb.
    p['metade'] = 'x+' ou 'x-': o GLB traz o PAR (luvas, botas lado a lado); fica só a metade pedida (a outra sai por
    espelho, 'espelhar')."""
    p = p or {}
    antes = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=RAIZ + p.get('arquivo', 'SourceArt/Armor/Raw/' + nome + '.glb'))
    novos = [o for o in bpy.context.scene.objects if o not in antes]
    for o in novos:
        if o.type != 'MESH':
            o.hide_render = True
    malhas = [o for o in novos if o.type == 'MESH']
    if p.get('metade'):
        cortar_metade(malhas, p['metade'])
    return malhas, novos


def cortar_metade(malhas, lado):
    """Remove as faces do outro item do par: centro da face (mundo) do lado oposto ao vão entre os dois itens. O vão é
    o X com menos vértices perto do meio da caixa (os dois itens do Meshy nem sempre ficam simétricos)."""
    import bmesh
    import numpy as np
    mn, mx = caixa(malhas)
    xs = np.concatenate([np.array([(o.matrix_world @ o.data.vertices[i].co).x
                                   for i in range(0, len(o.data.vertices), 7)]) for o in malhas])
    hist, bordas = np.histogram(xs, bins=60, range=(mn.x, mx.x))
    meio = slice(15, 45)                           # procura o vão no terço central
    k = 15 + int(np.argmin(hist[meio]))
    corte = float((bordas[k] + bordas[k + 1]) / 2)
    for o in malhas:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        mw = o.matrix_world
        fora = [f for f in bm.faces if ((mw @ f.calc_center_median()).x < corte) == (lado == 'x+')]
        bmesh.ops.delete(bm, geom=fora, context='FACES')
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
    return corte


DEDOS = ('index', 'middle', 'ring', 'pinky')
FILHO_PRINCIPAL = {'upperarm': 'lowerarm', 'lowerarm': 'hand', 'hand': 'middle_01', 'thigh': 'calf', 'calf': 'foot',
                   'clavicle': 'upperarm'}


def _filho(nome):
    """Junta seguinte de um osso (para a direção): FILHO_PRINCIPAL ou dedo_0N -> dedo_0N+1."""
    base, lado = nome.rsplit('_', 1)
    if base in FILHO_PRINCIPAL:
        return FILHO_PRINCIPAL[base] + '_' + lado
    for f in DEDOS + ('thumb',):
        for n in ('01', '02'):
            if base == '%s_%s' % (f, n):
                return '%s_%02d_%s' % (f, int(n) + 1, lado)
    return None


def direcao_osso(arm, nome):
    """Direção do osso (espaço da armadura, pose atual) pela junta seguinte; as caudas do FBX da Unreal não
    apontam ao longo do osso. Ponta de dedo (_03): continua a direção do _02."""
    pb = arm.pose.bones
    f = _filho(nome)
    if f and f in pb:
        return (pb[f].head - pb[nome].head).normalized()
    if nome.split('_')[-2] == '03':
        ant = nome.replace('_03_', '_02_')
        return (pb[nome].head - pb[ant].head).normalized()
    return (pb[nome].tail - pb[nome].head).normalized()


def ponto_osso(arm, spec):
    """'osso' = junta (cabeça); 'osso:ponta' = junta + comprimento do osso na direção dele (ponta do dedo usa o
    comprimento do _02). Na pose atual, coordenadas do mundo."""
    nome, _, ponta = spec.partition(':')
    pb = arm.pose.bones
    h = pb[nome].head
    if ponta:
        f = _filho(nome)
        if f and f in pb:
            h = pb[f].head
        else:
            ant = nome.replace('_03_', '_02_')
            h = h + direcao_osso(arm, nome) * (pb[nome].head - pb[ant].head).length * 0.9
    return arm.matrix_world @ h


def lista_endireitar(lado, mao=True, dedos=True):
    """Pares [filho, pai] para endireitar a mão no antebraço e os dedos na mão (pose de vestir da luva)."""
    pares = [['hand_' + lado, 'lowerarm_' + lado]] if mao else []
    if dedos:
        for f in DEDOS:
            pares += [['%s_01_%s' % (f, lado), 'hand_' + lado], ['%s_02_%s' % (f, lado), '%s_01_%s' % (f, lado)],
                      ['%s_03_%s' % (f, lado), '%s_02_%s' % (f, lado)]]
    return pares


def aplicar_pose(arm, pose):
    """Pose de vestir: pose['endireitar'] = [[filho, pai], ...] gira o filho para a direção do pai (em ordem);
    pose['maos'] = ['l', 'r'] acrescenta mão e dedos endireitados. Devolve a lista aplicada."""
    # 'alinhar': [[osso, [dx, dy, dz]]] gira o osso para a direção dada (mundo) — ex. braços abaixados até a linha das
    # mangas da camisa; os filhos acompanham (endireitar depois deixa o braço reto)
    for nome, dirm in pose.get('alinhar', []):
        bpy.context.view_layer.update()
        pb = arm.pose.bones[nome]
        dc = direcao_osso(arm, nome)
        dt = (arm.matrix_world.inverted().to_3x3() @ Vector(dirm)).normalized()
        R = dc.rotation_difference(dt).to_matrix().to_4x4()
        h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    pares = list(pose.get('endireitar', []))
    for lado in pose.get('maos', []):
        pares += lista_endireitar(lado)
    for filho, pai in pares:
        bpy.context.view_layer.update()
        pb = arm.pose.bones[filho]
        dc = direcao_osso(arm, filho)
        dt = direcao_osso(arm, pai)
        R = dc.rotation_difference(dt).to_matrix().to_4x4()
        h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
    return pares


def desfazer_skin(obj, arm):
    """Leva a malha (mundo, já com pesos dos ossos) da pose atual da armadura para a pose de repouso:
    v_repouso = (soma w_i * M_i)^-1 v_posado, com M_i = matriz de skinning do osso i (mundo). Sem pose: nada muda."""
    import numpy as np
    me = obj.data
    nomes = {g.index: g.name for g in obj.vertex_groups}
    mw = arm.matrix_world
    mwi = mw.inverted()
    mats = {}
    for i, n in nomes.items():
        if n in arm.pose.bones:
            pb = arm.pose.bones[n]
            mats[i] = np.array(mw @ pb.matrix @ arm.data.bones[n].matrix_local.inverted() @ mwi)
    N = len(me.vertices)
    co = np.empty(N * 3)
    me.vertices.foreach_get('co', co)
    co = np.c_[co.reshape(N, 3), np.ones(N)]
    M = np.zeros((N, 4, 4))
    soma = np.zeros(N)
    for v in me.vertices:
        for g in v.groups:
            m = mats.get(g.group)
            if m is not None and g.weight > 0:
                M[v.index] += g.weight * m
                soma[v.index] += g.weight
    sem = soma <= 1e-6
    M[sem] = np.eye(4)
    M[~sem] /= soma[~sem][:, None, None]
    rep = np.einsum('nij,nj->ni', np.linalg.inv(M), co)[:, :3]
    me.vertices.foreach_set('co', rep.ravel())
    me.update()
    return {'vertices': N, 'sem_osso': int(sem.sum()), 'maior_desloc_m': round(float(np.linalg.norm(rep - co[:, :3], axis=1).max()), 3)}


def encaixar_segmento(malhas, p, arm, info):
    """Peça de membro (braço, mão): o eixo longo da peça (PCA, depois de 'rot') vai do osso de baixo ao de cima.
    p['seg'] = [osso_cima, osso_baixo] (ex.: ['lowerarm_l', 'middle_03_l:ponta']); 'estender' = [m além do topo,
    m além da base]; 'rolo' = giro (graus) em volta do eixo do membro; 'esc' multiplica o comprimento;
    sx/sy = largura/profundidade relativas; 'desloc' = [dx, dy, dz] em metros no mundo."""
    A = ponto_osso(arm, p['seg'][0])
    B = ponto_osso(arm, p['seg'][1])
    ext = p.get('estender', [0.0, 0.0])
    d = (A - B).normalized()
    topo = A + d * ext[0]
    base = B - d * ext[1]
    import numpy as np
    pts = np.array([list(o.matrix_world @ o.data.vertices[i].co) for o in malhas for i in range(0, len(o.data.vertices), 50)])
    cen = pts.mean(0)
    w, V = np.linalg.eigh(np.cov((pts - cen).T))
    eixo = Vector(V[:, -1])                       # eixo longo real da peça (o GLB pode vir inclinado)
    if eixo.z < 0:
        eixo = -eixo                              # aponta para o topo da peça (na luva do GLB a mão fica embaixo e o cano em cima)
    proj = (pts - cen) @ np.array(eixo)
    bc = Vector(cen) + eixo * float(proj.min())
    esc = (topo - base).length / float(proj.max() - proj.min()) * p.get('esc', 1.0)
    paraZ = eixo.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()   # eixo da peça -> Z (sx/sy/rolo em volta dele)
    alinha = Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
    info['eixo_peca'] = [round(v, 3) for v in eixo]
    rolo = Matrix.Rotation(math.radians(p.get('rolo', 0.0)), 4, 'Z')
    S = Matrix.Diagonal(Vector((esc * p.get('sx', 1), esc * p.get('sy', 1), esc, 1)))
    T = Matrix.Translation(base + Vector(p.get('desloc', [0, 0, 0]))) @ alinha @ rolo @ S @ paraZ @ Matrix.Translation(-bc)
    for o in malhas:
        o.matrix_world = T @ o.matrix_world
    mn, mx = caixa(malhas)
    info['escala'] = round(esc, 4)
    info['tam'] = [round(v, 3) for v in (mx - mn)]
    info['segmento_m'] = round((topo - base).length, 3)
    return info


def encaixar(malhas, p, arm=None):
    """Aplica rot/auto_pe/escala/posição às malhas (matrix_world). Devolve info.
    Com 'seg' (membros) usa encaixar_segmento e precisa da armadura do corpo."""
    info = {}
    mn, mx = caixa(malhas)
    c = (mn + mx) / 2
    R = Euler([math.radians(a) for a in p.get('rot', [0, 0, 0])]).to_matrix().to_4x4()
    M = Matrix.Translation(c) @ R @ Matrix.Translation(-c)
    for o in malhas:
        o.matrix_world = M @ o.matrix_world
    if p.get('auto_pe'):
        d = direcao_pe(malhas)
        ang = math.atan2(-1, 0) - math.atan2(d.y, d.x)
        Rz = Matrix.Translation(c) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation(-c)
        for o in malhas:
            o.matrix_world = Rz @ o.matrix_world
        info['giro_pe'] = round(math.degrees(ang), 1)
    if p.get('espelho_antes'):            # a peça é do outro lado: espelha em X antes de alinhar
        Mx = Matrix.Translation(c) @ Matrix.Diagonal(Vector((-1, 1, 1, 1))) @ Matrix.Translation(-c)
        for o in malhas:
            o.matrix_world = Mx @ o.matrix_world
    if 'seg' in p:
        return encaixar_segmento(malhas, p, arm, info)
    mn, mx = caixa(malhas)
    if 'larg' in p:                       # escala pela largura (X) e topo em p['topo'] (peitoral com ombreiras)
        esc = p['larg'] / (mx.x - mn.x)
        zb = p['topo'] - esc * (mx.z - mn.z)
    else:
        zb, zc = p['z']
        esc = (zc - zb) / (mx.z - mn.z)
    x, y = p.get('xy', [0, 0])
    base = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    S = (Matrix.Translation(Vector((x, y, zb))) @ Matrix.Diagonal(Vector((esc * p.get('sx', 1), esc * p.get('sy', 1), esc, 1)))
         @ Matrix.Translation(-base))
    for o in malhas:
        o.matrix_world = S @ o.matrix_world
    mn, mx = caixa(malhas)
    info['escala'] = round(esc, 4)
    info['tam'] = [round(v, 3) for v in (mx - mn)]
    return info


def alargar_pe(malhas, cfg):
    """Alarga só a parte do pé de uma bota já encaixada (mundo): abaixo de cfg['ate_z'] (m) a largura (X) é multiplicada
    por cfg['fator_x'] e o comprimento (Y, para a frente) por cfg['fator_y'], em volta do centro do pé; entre 'ate_z' e
    'fade_z' volta suavemente a 1. O pé do corpo musculoso é mais largo que o bico da bota do Meshy. Só move vértices."""
    import numpy as np
    for o in malhas:
        me = o.data
        n = len(me.vertices)
        co = np.empty(n * 3)
        me.vertices.foreach_get('co', co)
        co = np.c_[co.reshape(n, 3), np.ones(n)]
        mw = np.array(o.matrix_world)
        w = co @ mw.T
        z0, z1 = cfg.get('ate_z', 0.12), cfg.get('fade_z', 0.2)
        pe = w[:, 2] < z0
        cx = float(w[pe, 0].mean())
        cy = float(w[pe, 1].mean())
        t = np.clip((z1 - w[:, 2]) / (z1 - z0), 0, 1)
        t = t * t * (3 - 2 * t)
        fx = 1 + (cfg.get('fator_x', 1.15) - 1) * t
        fy = 1 + (cfg.get('fator_y', 1.05) - 1) * t
        w[:, 0] = cx + (w[:, 0] - cx) * fx
        w[:, 1] = cy + (w[:, 1] - cy) * fy
        loc = w @ np.linalg.inv(mw).T
        me.vertices.foreach_set('co', loc[:, :3].ravel())
        me.update()


def alinhar_pernas(malhas, corpo, cfg):
    """Calça de perna reta num corpo em pose A (2026-12-11, calça_kael): alinha, altura por altura, o eixo de cada perna da
    peça ao eixo da perna do corpo. Eixo = mediana de X/Y dos vértices de cada lado (|x| < 25 cm: sem as mãos) em faixas de
    4 cm. Abaixo de cfg['virilha'] - 0,10 m a correção é inteira; some suavemente até cfg['virilha'] + 0,02 m. Acima disso
    (cintura) só o deslocamento em Y da cintura (cfg['cintura'] = [z0, z1]) vale para a peça inteira. Só move vértices.
    Devolve info (deslocamentos em cm por altura)."""
    import numpy as np
    zv = cfg.get('virilha', 0.86)
    z0c, z1c = cfg.get('cintura', [0.95, 1.05])

    def pts(o, passo=1):
        n = len(o.data.vertices)
        co = np.empty(n * 3)
        o.data.vertices.foreach_get('co', co)
        mw = np.array(o.matrix_world)
        return (co.reshape(n, 3) @ mw[:3, :3].T + mw[:3, 3])[::passo], mw

    dg = bpy.context.evaluated_depsgraph_get()          # corpo AVALIADO (modificador de armature), como na colisão
    ev = corpo.evaluated_get(dg)
    me_ev = ev.to_mesh()
    B = np.empty(len(me_ev.vertices) * 3)
    me_ev.vertices.foreach_get('co', B)
    mwb = np.array(ev.matrix_world)
    B = B.reshape(-1, 3)[::2] @ mwb[:3, :3].T + mwb[:3, 3]
    ev.to_mesh_clear()
    B = B[np.abs(B[:, 0]) < 0.25]
    P = np.concatenate([pts(o, 3)[0] for o in malhas])
    # cintura: só Y (a frente da calça na frente da barriga)
    mb = (B[:, 2] > z0c) & (B[:, 2] < z1c) & (np.abs(B[:, 0]) < 0.15)
    mp = (P[:, 2] > z0c) & (P[:, 2] < z1c) & (np.abs(P[:, 0]) < 0.15)
    dy0 = float(np.median(B[mb, 1]) - np.median(P[mp, 1]))
    info = {'cintura_dy_cm': round(dy0 * 100, 1), 'pernas': {}}
    P[:, 1] += dy0
    zs = np.arange(max(B[:, 2].min(), P[:, 2].min()) + 0.02, zv, 0.04)
    tab = {}
    for lado in (1, -1):
        d = []
        for z in zs:
            mb = (np.abs(B[:, 2] - z) < 0.02) & (B[:, 0] * lado > 0.01)
            mp = (np.abs(P[:, 2] - z) < 0.02) & (P[:, 0] * lado > 0.01)
            if mb.sum() < 20 or mp.sum() < 20:
                d.append((np.nan, np.nan))
                continue
            d.append((float(np.median(B[mb, 0]) - np.median(P[mp, 0])), float(np.median(B[mb, 1]) - np.median(P[mp, 1]))))
        d = np.array(d)
        for k in (0, 1):                               # preenche faixas vazias e suaviza (média móvel de 3)
            v = d[:, k]
            ok = ~np.isnan(v)
            v = np.interp(zs, zs[ok], v[ok])
            d[:, k] = np.convolve(np.r_[v[0], v, v[-1]], np.ones(3) / 3, 'valid')
        tab[lado] = d
        info['pernas']['x+' if lado > 0 else 'x-'] = [[round(float(z) * 100), round(float(a) * 100, 1), round(float(b) * 100, 1)]
                                                     for z, (a, b) in zip(zs[::3], d[::3])]
    for o in malhas:
        n = len(o.data.vertices)
        co = np.empty(n * 3)
        o.data.vertices.foreach_get('co', co)
        mw = np.array(o.matrix_world)
        w = co.reshape(n, 3) @ mw[:3, :3].T + mw[:3, 3]
        w[:, 1] += dy0
        t = np.clip((zv + 0.02 - w[:, 2]) / 0.12, 0, 1)
        t = t * t * (3 - 2 * t)
        for lado in (1, -1):
            m = w[:, 0] * lado > 0
            zz = np.clip(w[m, 2], zs[0], zs[-1])
            w[m, 0] += t[m] * np.interp(zz, zs, tab[lado][:, 0])
            w[m, 1] += t[m] * np.interp(zz, zs, tab[lado][:, 1])
        loc = (w - mw[:3, 3]) @ np.linalg.inv(mw[:3, :3]).T
        o.data.vertices.foreach_set('co', loc.ravel())
        o.data.update()
    return info


def espelhar(malhas):
    """Cópias espelhadas em X (o par do outro lado)."""
    Mx = Matrix.Diagonal(Vector((-1, 1, 1, 1)))
    copias = []
    for o in malhas:
        cp = o.copy()
        cp.data = o.data.copy()
        cp.name = o.name + '_espelho'
        bpy.context.scene.collection.objects.link(cp)
        cp.matrix_world = Mx @ o.matrix_world
        copias.append(cp)
    return copias
