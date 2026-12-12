"""Veste UMA peça Meshy no corpo do Kael v2 e exporta FBX com o esqueleto do MetaHuman (Blender 5.2):
    blender -b -P Tools/ArmorPipeline/vestir_exportar.py -- Tools/ArmorPipeline/encaixe_kael.json "<peça>" [folga_mm]
1. Encaixe igual ao da prévia (encaixe_comum.py); peça com 'espelhar' vira uma malha só com os dois lados.
2. Solda só vértices duplicados exatos (distância 1e-6 m; o Meshy entrega triângulos soltos). Se o número de
   triângulos mudar, a solda é desfeita: 100% dos triângulos originais ficam.
3. Colisão: vértice da peça dentro do corpo (ou a menos de folga_mm, padrão 4) é empurrado para fora pela normal da
   superfície mais próxima do corpo. Não remove nada; só move.
4. Pesos: Data Transfer dos grupos de vértices do corpo (POLYINTERP_NEAREST), no máximo 8 ossos por vértice, normalizado.
5. Texturas salvas em PNG ao lado do FBX; FBX com raiz 'Armature' (a Unreal descarta esse nó; ver BUGS_E_SOLUCOES).
Saída: Data/ArmorPipeline/Kael/<slug>/SKM_Kael_<slug>.fbx. Imprime VESTIR_EXPORTAR {json}.
"""
import json
import os
import re
import sys
import time
import unicodedata

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import encaixe_comum as ec  # noqa: E402

t0 = time.time()
args = sys.argv[sys.argv.index('--') + 1:]
cfg = json.load(open(args[0] if os.path.isabs(args[0]) else ec.RAIZ + args[0], encoding='utf-8'))
nome = args[1]
folga = (float(args[2]) if len(args) > 2 else 4.0) / 1000.0
p = cfg['pecas'][nome]
slug = re.sub(r'[^A-Za-z0-9]+', '_', unicodedata.normalize('NFKD', nome).encode('ascii', 'ignore').decode()).strip('_')
slug = p.get('slug', slug)
PASTA = cfg.get('saida', 'Data/ArmorPipeline/Kael/')   # outros heróis: Data/ArmorPipeline/<Herói>/
PREF = cfg.get('prefixo', 'Kael')                      # SKM_<PREF>_<slug>.fbx, T_<PREF>_<slug>_<papel>.png
SAI = ec.RAIZ + PASTA + slug + '/'
os.makedirs(SAI, exist_ok=True)
R = {'peca': nome, 'slug': slug}

bpy.ops.wm.read_factory_settings(use_empty=True)
arm, corpo = ec.importar_corpo(cfg.get('corpo'))
if p.get('pose'):                   # pose de vestir (ex.: mão e dedos retos para a luva); desfeita no fim
    R['pose'] = len(ec.aplicar_pose(arm, p['pose']))
malhas, novos = ec.importar_peca(nome, p)
R['tris_original'] = sum(len(o.data.polygons) for o in malhas)
R.update(ec.encaixar(malhas, p, arm))
if p.get('alargar_pe'):
    ec.alargar_pe(malhas, p['alargar_pe'])
if p.get('alinhar_pernas'):         # calça de perna reta no corpo em pose A
    R['alinhar_pernas'] = ec.alinhar_pernas(malhas, corpo, p['alinhar_pernas'])
if p.get('espelhar'):
    copias = ec.espelhar(malhas)
    malhas = malhas + copias
# transformação aplicada nos vértices; peças espelhadas têm as normais viradas de volta
for o in malhas:
    mw = o.matrix_world.copy()
    o.parent = None                 # solta o pai (o GLB pode ter nó com escala, ex. 0,06) preservando a posição
    o.data.transform(mw)
    if mw.determinant() < 0:
        o.data.flip_normals()
    o.matrix_world = Matrix.Identity(4)
for o in novos:
    if o not in malhas and o.type != 'MESH':
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in malhas:
    o.select_set(True)
bpy.context.view_layer.objects.active = malhas[0]
if len(malhas) > 1:
    bpy.ops.object.join()
peca = bpy.context.view_layer.objects.active
peca.name = 'SKM_%s_%s' % (PREF, slug)
me = peca.data
R['tris_antes_solda'] = len(me.polygons)
R['vertices_antes_solda'] = len(me.vertices)

# ---- 2. solda de duplicados exatos ----
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
if len(bm.faces) == R['tris_antes_solda']:
    bm.to_mesh(me)
    R['solda'] = 'ok'
else:
    R['solda'] = 'desfeita (%d faces depois)' % len(bm.faces)
bm.free()
me.update()
R['vertices'] = len(me.vertices)
R['tris'] = len(me.polygons)

# ---- 3. colisão com o corpo (suave) ----
# Empurrar vértice a vértice achata o relevo (placas coladas no músculo). Aqui o empurrão necessário vira um campo
# numa grade 3D (2 cm), desfocado (gaussiana ~5 cm) e aplicado de forma contínua (trilinear): a placa inteira se
# afasta junto. Depois, um ajuste fino por vértice resolve o pouco que sobrar.
import numpy as np  # noqa: E402

# Colisores: o corpo + camadas já exportadas por baixo desta peça (p['camadas_abaixo'] = slugs, ex. a camisa), presas ao
# mesmo esqueleto e na mesma pose de vestir. A peça sai da camada em que estiver mais funda.
camadas = []
for cslug in p.get('camadas_abaixo', []):
    antes_c = set(bpy.context.scene.objects)
    bpy.ops.import_scene.fbx(filepath=ec.RAIZ + PASTA + '%s/SKM_%s_%s.fbx' % (cslug, PREF, cslug),
                             automatic_bone_orientation=False, ignore_leaf_bones=False)
    for o in [o for o in bpy.context.scene.objects if o not in antes_c]:
        if o.type == 'MESH':
            mwc = o.matrix_world.copy()
            o.parent = arm
            o.matrix_world = mwc
            for m in o.modifiers:
                if m.type == 'ARMATURE':
                    m.object = arm
            camadas.append(o)
        elif o.type == 'ARMATURE':
            bpy.data.objects.remove(o, do_unlink=True)
R['camadas_abaixo'] = [o.name for o in camadas]
dg = bpy.context.evaluated_depsgraph_get()
colisores = []
for alvo in [corpo] + camadas:
    mwa = alvo.matrix_world.copy()
    colisores.append((BVHTree.FromObject(alvo.evaluated_get(dg), dg), mwa, mwa.inverted(), mwa.to_scale()[0],
                      mwa.to_3x3().inverted().transposed()))


def precisa(co):
    """Vetor de empurrão de cada vértice (0 se está fora de todos os colisores com folga)."""
    out = np.zeros_like(co)
    for i in range(len(co)):
        v = Vector(co[i])
        pior = None
        for bvh, mwa, inva, esca, nma in colisores:   # o corpo do FBX vem em cm (escala 0,01): limite em unidades locais
            hit = bvh.find_nearest(inva @ v, 0.08 / esca)
            if hit[0] is None:
                continue
            n = (nma @ hit[1]).normalized()
            d = (v - (mwa @ hit[0])).dot(n)
            if pior is None or d < pior[0]:
                pior = (d, n)
        if pior and pior[0] < folga:
            out[i] = pior[1] * (folga - pior[0])
    return out


N = len(me.vertices)
co = np.empty(N * 3)
me.vertices.foreach_get('co', co)
co = co.reshape(N, 3)
need = precisa(co)
mag = np.linalg.norm(need, axis=1)
R['colisao'] = {'folga_mm': folga * 1000, 'dentro_antes': int((mag > 0).sum()), 'maior_antes_mm': round(float(mag.max()) * 1000, 1)}
if (mag > 0).any():
    h = 0.02
    mn = co.min(0) - 0.12
    g = ((co - mn) / h)
    gi = np.floor(g).astype(int)
    shape = tuple(gi.max(0) + 2)
    acc = np.zeros(shape + (3,))
    cnt = np.zeros(shape)
    m = mag > 0
    np.add.at(acc, tuple(gi[m].T), need[m])
    np.add.at(cnt, tuple(gi[m].T), 1)
    campo = acc / np.maximum(cnt, 1)[..., None]
    k = np.exp(-0.5 * (np.arange(-7, 8) / 2.5) ** 2)
    k /= k.sum()
    for eixo in range(3):
        campo = np.apply_along_axis(lambda x: np.convolve(x, k, mode='same'), eixo, campo)
    # o desfoque dilui o pico: reescala para o campo cobrir ~o empurrão pedido nos vértices de dentro
    f = g - gi
    def amostra(cp):
        out = np.zeros((N, 3))
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                    out += cp[gi[:, 0] + dx, gi[:, 1] + dy, gi[:, 2] + dz] * w[:, None]
        return out
    suave = amostra(campo)
    proj = (suave[m] * need[m]).sum(1) / np.maximum(mag[m] ** 2, 1e-12)
    escala = float(np.clip(1.0 / max(np.median(proj), 1e-6), 1.0, 6.0))
    co = co + suave * escala
    resto = precisa(co)                          # ajuste fino do que sobrou
    rmag = np.linalg.norm(resto, axis=1)
    co = co + resto
    me.vertices.foreach_set('co', co.ravel())
    R['colisao'].update({'escala_campo': round(escala, 2), 'maior_suave_mm': round(float(np.linalg.norm(suave * escala, axis=1).max()) * 1000, 1),
                         'ajuste_fino_vertices': int((rmag > 0).sum()), 'ajuste_fino_maior_mm': round(float(rmag.max()) * 1000, 1)})
me.update()

# ---- 4. pesos do corpo ----
peca.vertex_groups.clear()
fonte_pesos = corpo
if p.get('juntar_ossos'):
    # ex. manto: {"thigh": "pelvis", "calf": "pelvis", "upperarm": "clavicle"} — os pesos desses ossos (e dos ossos
    # de correção/torção que começam igual) passam para o destino (mesmo lado, _l/_r, quando o destino tem lado),
    # numa cópia do corpo usada só como fonte dos pesos. Assim a peça não segue pernas/braços.
    fonte_pesos = corpo.copy()
    fonte_pesos.data = corpo.data.copy()
    bpy.context.scene.collection.objects.link(fonte_pesos)
    mapa = p['juntar_ossos']
    lados = ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05', 'neck_01', 'head', 'root')
    idx = {g.name: g.index for g in fonte_pesos.vertex_groups}
    destino_de = {}
    for g in fonte_pesos.vertex_groups:
        for pref, dest in mapa.items():
            if g.name.startswith(pref + '_'):
                lado = g.name.rsplit('_', 1)[-1] if g.name[-2:] in ('_l', '_r') else ''
                alvo = dest if dest in lados or not lado else dest + '_' + lado
                if alvo not in idx:
                    idx[alvo] = fonte_pesos.vertex_groups.new(name=alvo).index
                destino_de[g.index] = idx[alvo]
    grupos = fonte_pesos.vertex_groups
    movidos_g = 0
    for v in fonte_pesos.data.vertices:
        soma = {}
        for g in v.groups:
            if g.group in destino_de and g.weight > 0:
                soma[destino_de[g.group]] = soma.get(destino_de[g.group], 0.0) + g.weight
        for g in list(v.groups):
            if g.group in destino_de:
                grupos[g.group].remove([v.index])
        for gi, w in soma.items():
            grupos[gi].add([v.index], w, 'ADD')
            movidos_g += 1
    R['juntar_ossos'] = {'grupos_redirecionados': len(destino_de), 'pesos_movidos': movidos_g}
if p.get('osso_unico'):
    # peça rígida presa a um osso só (ex. elmo no 'head'): sem Data Transfer, peso 1 em todos os vértices
    g = peca.vertex_groups.new(name=p['osso_unico'])
    g.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
else:
    dt = peca.modifiers.new('Pesos_MetaHuman', 'DATA_TRANSFER')
    dt.object = fonte_pesos
    dt.use_vert_data = True
    dt.data_types_verts = {'VGROUP_WEIGHTS'}
    dt.vert_mapping = 'POLYINTERP_NEAREST'
    dt.layers_vgroup_select_src = 'ALL'
    dt.layers_vgroup_select_dst = 'NAME'
    bpy.context.view_layer.objects.active = peca
    bpy.ops.object.datalayout_transfer(modifier=dt.name)
    bpy.ops.object.modifier_apply(modifier=dt.name)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=8)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
R['grupos'] = len(peca.vertex_groups)
if p.get('pose'):                   # volta a peça (encaixada na pose de vestir) para a pose de repouso do corpo
    R['desfazer_skin'] = ec.desfazer_skin(peca, arm)
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
R['vertices_sem_peso'] = sum(1 for v in me.vertices if not v.groups)
mw = peca.matrix_world.copy()          # preserva a posição: a armadura do FBX tem escala 0,01 e giro
peca.parent = arm
peca.matrix_world = mw
mod = peca.modifiers.new('Armature', 'ARMATURE')
mod.object = arm

# ---- 5. texturas e FBX ----
R['texturas'] = []
# papel de cada imagem pelo material (o GLB do manto vinha com nomes genéricos Image_0/1/2 e o normal virava "cor")
papel = {}
for m in bpy.data.materials:
    if not m.node_tree:
        continue
    for n in m.node_tree.nodes:
        if n.type != 'TEX_IMAGE' or not n.image:
            continue
        vistos = set()
        fila = [l.to_node for o in n.outputs for l in o.links]
        for _ in range(3):                       # segue os links da imagem por até 3 nós
            vistos |= {d.type for d in fila}
            fila = [l.to_node for d in fila for o in d.outputs for l in o.links]
        if 'NORMAL_MAP' in vistos:
            papel[n.image.name] = 'normal'
        elif vistos & {'SEPARATE_COLOR', 'SEPRGB', 'SEPARATE_RGB'}:
            papel[n.image.name] = 'metallic_roughness'
        elif 'BSDF_PRINCIPLED' in vistos:
            papel.setdefault(n.image.name, 'albedo')
imagens_peca = {n.image for m in peca.data.materials if m and m.node_tree for n in m.node_tree.nodes
                 if n.type == 'TEX_IMAGE' and n.image}
for o in camadas:                     # as camadas de colisão não vão no FBX desta peça
    bpy.data.objects.remove(o, do_unlink=True)
for im in imagens_peca:
    if im.size[0] == 0:
        continue
    nome_im = papel.get(im.name, re.sub(r'[^A-Za-z0-9]+', '_', im.name).strip('_'))
    arq = SAI + 'T_%s_%s_%s.png' % (PREF, slug, nome_im)
    im.filepath_raw = arq
    im.file_format = 'PNG'
    im.save()
    if im.packed_file:
        im.unpack(method='REMOVE')
    im.filepath = arq
    R['texturas'].append(os.path.basename(arq))
bpy.data.objects.remove(corpo, do_unlink=True)
if fonte_pesos is not corpo:
    bpy.data.objects.remove(fonte_pesos, do_unlink=True)
arm.name = 'Armature'
arm.data.name = 'Armature'
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
peca.select_set(True)
fbx = SAI + 'SKM_%s_%s.fbx' % (PREF, slug)
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         bake_anim=False, path_mode='COPY', embed_textures=False, mesh_smooth_type='FACE',
                         use_armature_deform_only=False)
R['fbx'] = fbx
cx = [peca.matrix_world @ Vector(c) for c in peca.bound_box]
R['caixa_m'] = [[round(min(p[i] for p in cx), 3) for i in range(3)], [round(max(p[i] for p in cx), 3) for i in range(3)]]
if max(abs(v) for v in R['caixa_m'][0] + R['caixa_m'][1]) > 2.5:
    R['ERRO'] = 'peça fora do corpo (caixa > 2,5 m): transformação errada'
R['fbx_mb'] = round(os.path.getsize(fbx) / 1e6, 1)
R['segundos'] = round(time.time() - t0, 1)
json.dump(R, open(SAI + 'relatorio.json', 'w'), indent=1, ensure_ascii=False)
print('VESTIR_EXPORTAR ' + json.dumps(R, ensure_ascii=False))
