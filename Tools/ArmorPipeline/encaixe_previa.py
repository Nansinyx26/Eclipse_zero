"""Prévia de encaixe de uma peça Meshy no corpo do Kael v2 (Blender 5.2, só leitura dos originais):
    blender -b -P Tools/ArmorPipeline/encaixe_previa.py -- "<peça>" <z_baixo> <z_cima> [dy] [sx] [dx] [espelhar]
Importa Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx (corpo MetaHuman montado, frente = -Y) e
SourceArt/Armor/Raw/<peça>.glb; escala a peça de modo uniforme para ir de z_baixo a z_cima (metros, chão = 0),
centraliza no eixo do corpo (+dx, +dy) e multiplica a largura por sx (1 = uniforme). 'espelhar' espelha em X
(peças de um lado só). Nenhum triângulo é removido: só transformação.
Renderiza frente e lado (Workbench, corpo cinza translúcido) em Saved/ArmorPipeline/encaixe/<peça>_{frente,lado}.png
e grava o transform em Saved/ArmorPipeline/encaixe/<peça>.json. Imprime ENCAIXE {json}.
"""
import json
import os
import sys

import bpy
from mathutils import Matrix, Vector

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
SAI = RAIZ + 'Saved/ArmorPipeline/encaixe/'
os.makedirs(SAI, exist_ok=True)
a = sys.argv[sys.argv.index('--') + 1:]
peca, zb, zc = a[0], float(a[1]), float(a[2])
dy = float(a[3]) if len(a) > 3 else 0.0
sx = float(a[4]) if len(a) > 4 else 1.0
dx = float(a[5]) if len(a) > 5 else 0.0
espelhar = len(a) > 6 and a[6] == 'espelhar'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=RAIZ + 'Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx')
corpo = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
antes = set(bpy.context.scene.objects)
bpy.ops.import_scene.gltf(filepath=RAIZ + 'SourceArt/Armor/Raw/' + peca + '.glb')
novos = [o for o in bpy.context.scene.objects if o not in antes]
malhas = [o for o in novos if o.type == 'MESH']
raiz = Matrix.Identity(4)
pts = [o.matrix_world @ Vector(c) for o in malhas for c in o.bound_box]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
esc = (zc - zb) / (mx.z - mn.z)
centro = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
T = (Matrix.Translation(Vector((dx, dy, zb))) @ Matrix.Diagonal(Vector((esc * sx * (-1 if espelhar else 1), esc, esc, 1.0)))
     @ Matrix.Translation(-centro))
for o in malhas:
    o.matrix_world = T @ o.matrix_world
for o in novos:
    if o.type != 'MESH':
        o.hide_render = True

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'TEXTURE'
sh.show_xray = False
sc.render.resolution_x, sc.render.resolution_y = 700, 1000
sc.world = bpy.data.worlds.new('w')
sc.world.color = (0.12, 0.12, 0.14)
mat = bpy.data.materials.new('corpo')
mat.diffuse_color = (0.85, 0.6, 0.5, 1)
corpo.data.materials.clear()
corpo.data.materials.append(mat)
sh.color_type = 'TEXTURE'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 2.0
cam.data.clip_start, cam.data.clip_end = 0.01, 20
sc.camera = cam
arqs = []
for nome, loc, rot in (('frente', (0, -5, 0.95), (1.5708, 0, 0)), ('lado', (5, 0, 0.95), (1.5708, 0, 1.5708))):
    cam.location = loc
    cam.rotation_euler = rot
    sc.render.filepath = SAI + peca + '_' + nome + '.png'
    bpy.ops.render.render(write_still=True)
    arqs.append(sc.render.filepath)
pts = [o.matrix_world @ Vector(c) for o in malhas for c in o.bound_box]
r = {'peca': peca, 'escala': esc, 'sx': sx, 'dx': dx, 'dy': dy, 'zb': zb, 'zc': zc, 'espelhar': espelhar,
     'matriz': [list(l) for l in T], 'tam_final': [round(max(p[i] for p in pts) - min(p[i] for p in pts), 3) for i in range(3)],
     'tris': sum(len(o.data.polygons) for o in malhas), 'arquivos': arqs}
json.dump(r, open(SAI + peca + '.json', 'w'), indent=1)
print('ENCAIXE ' + json.dumps({k: v for k, v in r.items() if k != 'matriz'}))
