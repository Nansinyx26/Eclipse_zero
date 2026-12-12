"""Turntables das peças (Fase 0, só leitura; Blender 5.2 lê Draco e WebP):
    blender -b -P Tools/ArmorPipeline/turntable.py -- [arquivo.glb ...]
Para cada SourceArt/Armor/Raw/*.glb: importa, renderiza frente / direita / costas / topo em câmera ortográfica
(Workbench com textura e cavidade) e grava Saved/ArmorPipeline/turntables/<peça>.png (4 vistas lado a lado).
Convenção: glTF +Z (frente do modelo) vira -Y no Blender; a vista "frente" olha de -Y para +Y."""
import glob
import math
import os
import sys

import bpy
from mathutils import Vector

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
SAI = RAIZ + 'Saved/ArmorPipeline/turntables/'
os.makedirs(SAI, exist_ok=True)
pedidos = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arquivos = [RAIZ + 'SourceArt/Armor/Raw/' + p for p in pedidos] if pedidos else sorted(glob.glob(RAIZ + 'SourceArt/Armor/Raw/*.glb'))
VISTAS = {'frente': (0, -1, 0), 'direita': (1, 0, 0), 'costas': (0, 1, 0), 'topo': (0, 0, 1)}

for arq in arquivos:
    nome = os.path.splitext(os.path.basename(arq))[0]
    if 'Fantasy Armor (1)' in nome:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=arq)
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centro = (mn + mx) / 2
    raio = max((mx - mn)) * 0.62
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'TEXTURE'
    sc.display.shading.show_cavity = True
    sc.display.shading.show_shadows = False
    sc.render.resolution_x = sc.render.resolution_y = 560
    sc.world = bpy.data.worlds.new('w')
    sc.world.color = (0.18, 0.18, 0.2)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = raio * 2.0
    cam.data.clip_start = raio * 0.05
    cam.data.clip_end = raio * 20
    sc.camera = cam
    caminhos = []
    for v, d in VISTAS.items():
        d = Vector(d)
        cam.location = centro + d * raio * 4
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y' if v == 'topo' else 'Z').to_euler()
        sc.render.filepath = SAI + nome + '_' + v + '.png'
        bpy.ops.render.render(write_still=True)
        caminhos.append(sc.render.filepath)
    tam = [round(x, 3) for x in (mx - mn)]
    print('TURNTABLE', nome, 'tam', tam, 'obj', len(obs), 'tri', sum(len(o.data.polygons) for o in obs))
