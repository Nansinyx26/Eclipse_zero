"""Prévia do conjunto de armadura Meshy vestido no corpo do Kael v2 (Blender 5.2; originais só lidos):
    blender -b -P Tools/ArmorPipeline/vestir_previa.py -- Tools/ArmorPipeline/encaixe_kael.json [só_peça ...]
Encaixe (escala/rotação/posição, sem remover triângulos) em encaixe_comum.py. Corpo: Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx.
Saída: Saved/ArmorPipeline/vestir/{frente,tres_quartos,lado,costas}.png. Imprime VESTIR {json}.
"""
import json
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import encaixe_comum as ec  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
cfg = json.load(open(args[0] if os.path.isabs(args[0]) else ec.RAIZ + args[0], encoding='utf-8'))
SAI = ec.RAIZ + cfg.get('previa', 'Saved/ArmorPipeline/vestir/')
os.makedirs(SAI, exist_ok=True)
so = set(args[1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
arm, corpo = ec.importar_corpo(cfg.get('corpo'))
pele = bpy.data.materials.new('pele')
pele.diffuse_color = (0.78, 0.58, 0.48, 1)
corpo.data.materials.clear()
corpo.data.materials.append(pele)

res = {'pecas': {}}
for nome, p in cfg['pecas'].items():
    if so and nome not in so:
        continue
    if p.get('pose'):               # mostra o encaixe na pose de vestir (o corpo também fica nessa pose)
        ec.aplicar_pose(arm, p['pose'])
    malhas, _ = ec.importar_peca(nome, p)
    if cfg.get('previa_reduzir'):   # só na prévia: pouca memória livre com o editor aberto (a exportação usa 100 %)
        import bmesh
        for o in malhas:
            bm = bmesh.new()            # o Meshy entrega triângulos soltos: sem soldar, a redução vira poeira
            bm.from_mesh(o.data)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
            bm.to_mesh(o.data)
            bm.free()
            dm = o.modifiers.new('reduzir', 'DECIMATE')
            dm.ratio = cfg['previa_reduzir']
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=dm.name)
    info = ec.encaixar(malhas, p, arm)
    if p.get('alargar_pe'):
        ec.alargar_pe(malhas, p['alargar_pe'])
    if p.get('alinhar_pernas'):     # calça de perna reta no corpo em pose A
        info['alinhar_pernas'] = ec.alinhar_pernas(malhas, corpo, p['alinhar_pernas'])
    if p.get('espelhar'):
        ec.espelhar(malhas)
    info['tris'] = sum(len(o.data.polygons) for o in malhas) * (2 if p.get('espelhar') else 1)
    res['pecas'][nome] = info

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'TEXTURE'
sc.render.resolution_x, sc.render.resolution_y = 800, 1100
sc.world = bpy.data.worlds.new('w')
sc.world.color = (0.12, 0.12, 0.14)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'
enq = cfg.get('camera', {})                 # enquadramento opcional: {'centro': [x, y, z], 'escala': m, 'prefixo': 'x_'}
cx, cy, cz = enq.get('centro', [0, 0, 0.95])
cam.data.ortho_scale = enq.get('escala', 2.05)
pref = enq.get('prefixo', '')
cam.data.clip_start, cam.data.clip_end = 0.01, 30
sc.camera = cam
res['arquivos'] = []
for vista, ang in (('frente', 0), ('tres_quartos', 35), ('lado', 90), ('costas', 180)):
    a = math.radians(ang)
    cam.location = (cx + 5 * math.sin(a), cy - 5 * math.cos(a), cz)
    cam.rotation_euler = (math.radians(90), 0, a)
    sc.render.filepath = SAI + pref + vista + '.png'
    bpy.ops.render.render(write_still=True)
    res['arquivos'].append(sc.render.filepath)
print('VESTIR ' + json.dumps(res))
