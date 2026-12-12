"""Pré-processamento da espada e do coldre (Blender 5.2, sem interface):
    blender -b -P Tools/SwordHolster/preprocessar.py -- <espada|coldre>
Entrada: SourceArt/SwordHolster/Raw/{frostmourne,sword_harness}.glb (cópias dos originais; Draco + WebP: o
importador glTF do Blender lê os dois, o da Unreal não).
- Junta as malhas, aplica a transformação do nó raiz (escala ~0,06) e solda vértices duplicados (merge by distance
  1e-5 relativo ao tamanho; não muda a forma). Remove só faces de área zero. SEM decimar.
- Normais: sombreamento suave com arestas vivas acima de ANGULO_VIVO (as normais saem da própria geometria).
- Texturas WebP 4096 -> PNG 4096 (sem rebake) em Data/SwordHolster/<peça>/, nomeadas pelo papel no material
  (cor = Base Color; orm = metallicRoughness do glTF: R=AO, G=rugosidade, B=metal, já no layout ORM da Unreal).
  ATENÇÃO: o Image.save() do Blender grava os bytes WebP empacotados mesmo com file_format PNG. Depois deste script,
  rodar Tools/SwordHolster/converter_texturas.py (PIL, sem perdas) para virar PNG de verdade.
- Salva Data/SwordHolster/<peça>_limpo.blend (as etapas seguintes partem dele) e prévias em Docs/Evidencias/Kael_Espada.
Imprime PREPROC {json}.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
PECAS = {'espada': 'frostmourne', 'coldre': 'sword_harness', 'coldre2': 'coldre_de_espada'}   # coldre2: modelo novo do usuário (2026-12-11)
ANGULO_VIVO = 40.0
peca = sys.argv[sys.argv.index('--') + 1]
SAI = RAIZ + 'Data/SwordHolster/'
TEX = SAI + peca + '/'
EVID = RAIZ + 'Docs/Evidencias/Kael_Espada/'
os.makedirs(TEX, exist_ok=True)
os.makedirs(EVID, exist_ok=True)
r = {'peca': peca}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=RAIZ + 'SourceArt/SwordHolster/Raw/' + PECAS[peca] + '.glb')
malhas = [o for o in bpy.context.scene.objects if o.type == 'MESH']
r['objetos_glb'] = [(o.name, o.parent.name if o.parent else None) for o in bpy.context.scene.objects]
r['escala_mundo'] = [round(v, 5) for v in malhas[0].matrix_world.to_scale()]
r['vertices_orig'] = sum(len(o.data.vertices) for o in malhas)
r['tris_orig'] = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in malhas)

# soltar dos pais mantendo a posição no mundo e aplicar a transformação na malha
for o in malhas:
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw
for o in [o for o in bpy.context.scene.objects if o.type != 'MESH']:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in malhas:
    o.select_set(True)
bpy.context.view_layer.objects.active = malhas[0]
if len(malhas) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
ob.name = ob.data.name = 'SM_' + peca

me = ob.data
dims = ob.dimensions.copy()
tam = max(dims)
dist = 1e-5 * tam / 2.0
bm = bmesh.new()
bm.from_mesh(me)
v0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
r['solda_dist'] = dist
r['vertices_soldados'] = v0 - len(bm.verts)
zero = [f for f in bm.faces if f.calc_area() <= 1e-14 * tam * tam]
r['faces_area_zero'] = len(zero)
if zero:
    bmesh.ops.delete(bm, geom=zero, context='FACES_ONLY')
soltos = [v for v in bm.verts if not v.link_faces]
if soltos:
    bmesh.ops.delete(bm, geom=soltos, context='VERTS')
bm.to_mesh(me)
bm.free()
me.shade_smooth()
me.set_sharp_from_angle(angle=math.radians(ANGULO_VIVO))
r['vertices'] = len(me.vertices)
r['tris'] = sum(len(p.vertices) - 2 for p in me.polygons)
r['uv_camadas'] = [u.name for u in me.uv_layers]
mn = Vector([min(v.co[i] for v in me.vertices) for i in range(3)])
mx = Vector([max(v.co[i] for v in me.vertices) for i in range(3)])
r['caixa_min'] = [round(c, 4) for c in mn]
r['caixa_max'] = [round(c, 4) for c in mx]

# texturas pelo papel no material
r['texturas'] = {}
for mat in me.materials:
    if not mat or not mat.use_nodes:
        continue
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    papeis = {}

    def origem(sock, papel):
        for l in sock.links:
            n = l.from_node
            while n.type != 'TEX_IMAGE' and n.inputs:
                ent = [s for s in n.inputs if s.is_linked]
                if not ent:
                    break
                n = ent[0].links[0].from_node
            if n.type == 'TEX_IMAGE' and n.image:
                papeis[n.image.name] = (papel, n)
    if bsdf:
        origem(bsdf.inputs['Base Color'], 'cor')
        origem(bsdf.inputs['Roughness'], 'orm')
        origem(bsdf.inputs['Metallic'], 'orm')
        if bsdf.inputs['Normal'].is_linked:
            origem(bsdf.inputs['Normal'], 'normal')
    for nome_img, (papel, no) in papeis.items():
        img = no.image
        arq = TEX + 'T_%s_%s.png' % (peca, papel)
        img.filepath_raw = arq
        img.file_format = 'PNG'
        img.save()
        img.source = 'FILE'
        img.filepath = arq
        if img.packed_file:
            img.unpack(method='REMOVE')
        img.reload()
        r['texturas'][papel] = {'arquivo': arq, 'tam': list(img.size), 'kb': round(os.path.getsize(arq) / 1024)}
    r['material'] = mat.name

bpy.ops.wm.save_as_mainfile(filepath=SAI + peca + '_limpo.blend')

# prévias (Workbench com textura): frente (-Y), lado (+X) e costas
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'TEXTURE'
sc.render.resolution_x, sc.render.resolution_y = 900, 1200
sc.world = bpy.data.worlds.new('w')
sc.world.color = (0.12, 0.12, 0.14)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'
cam.data.ortho_scale = max(dims) * 1.1
c = (mn + mx) / 2
sc.camera = cam
r['previas'] = []
for vista, ang in (('frente', 0), ('lado', 90), ('costas', 180)):
    a = math.radians(ang)
    cam.location = (c.x + 5 * math.sin(a), c.y - 5 * math.cos(a), c.z)
    cam.rotation_euler = (math.radians(90), 0, a)
    sc.render.filepath = EVID + 'pre_%s_%s.png' % (peca, vista)
    bpy.ops.render.render(write_still=True)
    r['previas'].append(sc.render.filepath)
print('PREPROC ' + json.dumps(r, ensure_ascii=False))
