"""Pesos RÍGIDOS para as peças de metal do Kael v2 (Blender 5.2). Não move nenhum vértice: só troca os pesos.
    blender -b -P Tools/ArmorPipeline/repesar_rigido.py -- <slug> [slug ...]
Entrada/saída: Data/ArmorPipeline/Kael/<slug>/SKM_Kael_<slug>.fbx (o FBX vestido por vestir_exportar.py).
Backup do FBX e do relatorio.json antes: Saved/ArmorPipeline/backup_pesos/<slug>/ (só na 1ª vez; nunca sobrescreve).
Configuração: Tools/ArmorPipeline/pesos_rigidos_kael.json.

Por que: os pesos copiados da pele do MetaHuman incluem ossos auxiliares/corretivos (twist, twistCor, _out/_fwd/_bck,
pec, scap, knee...) que o ABP_Body_PostProcess move para inchar a pele; a peça segue o corpo por leader pose e a placa
dobrava como borracha (auditoria: 95–100 % dos vértices misturados, até 11 ossos).
Como:
 1. cada osso vira o seu PRINCIPAL (ancestral mais próximo na lista PRINCIPAIS; metacarpo -> hand, dedo do pé -> ball);
    depois 'redirecionar' da peça (ex. peitoral: upperarm -> clavicle, para não seguir o braço);
 2. osso dominante de cada vértice = maior soma de pesos já agrupados;
 3. faixa: grade 3D de faixa/2, histograma do osso dominante, média num cubo de ±2 células; o vértice recebe as
    frações (até 4 ossos, < 2 % descartado). Dentro de cada região = 100 % um osso (rígido); só na fronteira há mistura.
Imprime REPESAR {json} por peça e grava Saved/ArmorPipeline/backup_pesos/<slug>/repesar.json.
"""
import json
import os
import shutil
import sys
import time

import bpy
import numpy as np

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
CFG = json.load(open(RAIZ + 'Tools/ArmorPipeline/pesos_rigidos_kael.json', encoding='utf-8'))
DEDOS = ('thumb', 'index', 'middle', 'ring', 'pinky')
PRINCIPAIS = {'root', 'pelvis', 'spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05', 'neck_01', 'neck_02', 'head'}
for lado in ('l', 'r'):
    PRINCIPAIS |= {'%s_%s' % (b, lado) for b in ('clavicle', 'upperarm', 'lowerarm', 'hand', 'thigh', 'calf', 'foot', 'ball')}
    PRINCIPAIS |= {'%s_%02d_%s' % (d, i, lado) for d in DEDOS for i in (1, 2, 3)}
SEM_LADO = {'root', 'pelvis', 'spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05', 'neck_01', 'neck_02', 'head'}


def lado_de(nome):
    return nome[-1] if nome[-2:] in ('_l', '_r') else ''


def base_de(nome):
    return nome[:-2] if lado_de(nome) else nome


def repesar(slug):
    t0 = time.time()
    cfg = CFG[slug]
    pasta = RAIZ + 'Data/ArmorPipeline/Kael/%s/' % slug
    fbx = pasta + 'SKM_Kael_%s.fbx' % slug
    bak = RAIZ + 'Saved/ArmorPipeline/backup_pesos/%s/' % slug
    os.makedirs(bak, exist_ok=True)
    for arq in ('SKM_Kael_%s.fbx' % slug, 'relatorio.json'):
        if os.path.exists(pasta + arq) and not os.path.exists(bak + arq):
            shutil.copy2(pasta + arq, bak + arq)
    R = {'slug': slug, 'backup': bak}

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=bak + 'SKM_Kael_%s.fbx' % slug, automatic_bone_orientation=False,
                             ignore_leaf_bones=False)
    arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
    ob = next(o for o in bpy.context.scene.objects if o.type == 'MESH')
    me = ob.data
    N = len(me.vertices)
    R['vertices'] = N
    R['tris'] = sum(len(p.vertices) - 2 for p in me.polygons)

    # 1. osso principal de cada osso do esqueleto (+ redirecionamento da peça)
    pai = {b.name: (b.parent.name if b.parent else None) for b in arm.data.bones}

    def principal(nome):
        n = nome
        while n and n not in PRINCIPAIS:
            n = pai.get(n)
        return n or 'root'
    redir = cfg.get('redirecionar', {})

    def final(nome, x):
        p = principal(nome)
        for _ in range(3):                          # redirecionamentos em cadeia (ex. thigh -> calf)
            alvo = redir.get(base_de(p))
            if not alvo:
                break
            if alvo in SEM_LADO:
                p = alvo
            else:
                p = '%s_%s' % (alvo, lado_de(p) or ('l' if x > 0 else 'r'))
        return p

    # posições no mundo (m): o FBX vem com a armadura em escala 0,01
    co = np.empty(N * 3, dtype=np.float64)
    me.vertices.foreach_get('co', co)
    co = co.reshape(N, 3)
    mw = np.array(ob.matrix_world)
    w = co @ mw[:3, :3].T + mw[:3, 3]

    # 2. osso dominante por vértice
    nomes_g = {g.index: g.name for g in ob.vertex_groups}
    cache = {}
    rotulos = {}
    dom = np.zeros(N, dtype=np.int32)
    antes_infl = np.zeros(N, dtype=np.int16)
    for i, v in enumerate(me.vertices):
        soma = {}
        x = w[i, 0]
        for g in v.groups:
            if g.weight <= 0.0:
                continue
            chave = (g.group, x > 0)
            p = cache.get(chave)
            if p is None:
                p = cache[chave] = final(nomes_g[g.group], x)
            soma[p] = soma.get(p, 0.0) + g.weight
        antes_infl[i] = len(v.groups)
        if not soma:
            p = final('root', x)
        else:
            p = max(soma, key=soma.get)
        if p not in rotulos:
            rotulos[p] = len(rotulos)
        dom[i] = rotulos[p]
    nomes_rot = sorted(rotulos, key=rotulos.get)
    K = len(nomes_rot)
    R['ossos'] = {n: int((dom == rotulos[n]).sum()) for n in nomes_rot}
    R['infl_antes_media'] = round(float(antes_infl.mean()), 2)

    # 3. faixa de transição: histograma do osso dominante numa grade e média num cubo de ±2 células
    h = cfg.get('faixa_cm', 2.5) / 100.0 / 2.0
    mn = w.min(0) - 3 * h
    gi = np.floor((w - mn) / h).astype(np.int64)
    shp = tuple(gi.max(0) + 4)
    cel = np.ravel_multi_index(gi.T, shp)
    hist = np.zeros((int(np.prod(shp)), K), dtype=np.float32)
    np.add.at(hist, (cel, dom), 1.0)
    hist = hist.reshape(shp + (K,))
    for eixo in range(3):                          # média móvel de 5 células (±2) por eixo, por soma acumulada
        c = np.cumsum(hist, axis=eixo, dtype=np.float32)
        z = np.zeros_like(np.take(c, [0], axis=eixo))
        c = np.concatenate([z, c], axis=eixo)
        n = shp[eixo]
        lo = np.clip(np.arange(n) - 2, 0, n)
        hi = np.clip(np.arange(n) + 3, 0, n)
        hist = np.take(c, hi, axis=eixo) - np.take(c, lo, axis=eixo)
    hist = hist.reshape(-1, K)
    pesos = np.zeros((N, K), dtype=np.float32)
    for a in range(0, N, 200000):
        b = min(N, a + 200000)
        hv = hist[cel[a:b]]
        hv = hv / np.maximum(hv.sum(1, keepdims=True), 1e-9)
        pesos[a:b] = hv
    # até 4 ossos, sem migalhas
    if K > 4:
        corte = -np.sort(-pesos, axis=1)[:, 3:4]
        pesos[pesos < corte] = 0.0
    pesos[pesos < 0.02] = 0.0
    pesos[np.arange(N), dom] += (pesos.sum(1) == 0)          # nunca sem peso: fica com o dominante
    pesos /= pesos.sum(1, keepdims=True)
    q = np.round(pesos * 255).astype(np.int32)               # quantizado (o UE guarda 8/16 bits de qualquer jeito)
    infl = (q > 0).sum(1)
    R['rigidos_pct'] = round(100.0 * float((infl == 1).mean()), 1)
    R['infl_depois_media'] = round(float(infl.mean()), 2)
    R['infl_depois_max'] = int(infl.max())

    # 4. grupos novos (só os principais usados), geometria intocada
    ob.vertex_groups.clear()
    for k, nome in enumerate(nomes_rot):
        g = ob.vertex_groups.new(name=nome)
        col = q[:, k]
        for nivel in np.unique(col[col > 0]):
            idx = np.nonzero(col == nivel)[0]
            g.add(idx.tolist(), float(nivel) / 255.0, 'REPLACE')
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    co2 = np.empty(N * 3)
    me.vertices.foreach_get('co', co2)
    R['vertices_movidos'] = int((np.abs(co2.reshape(N, 3) - co) > 1e-9).any(1).sum())

    # 5. FBX (mesmas opções do vestir_exportar.py)
    arm.name = 'Armature'
    arm.data.name = 'Armature'
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    ob.select_set(True)
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                             bake_anim=False, path_mode='AUTO', embed_textures=False, mesh_smooth_type='FACE',
                             use_armature_deform_only=False)
    R['fbx'] = fbx
    R['fbx_mb'] = round(os.path.getsize(fbx) / 1e6, 1)
    R['segundos'] = round(time.time() - t0, 1)
    json.dump(R, open(bak + 'repesar.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('REPESAR ' + json.dumps(R, ensure_ascii=False))


for s in sys.argv[sys.argv.index('--') + 1:]:
    repesar(s)
