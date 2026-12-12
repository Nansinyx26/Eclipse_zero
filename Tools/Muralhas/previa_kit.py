"""Prévia do kit de muralha (Blender, Workbench com cavidade): muralha + contraforte + torre + portão lado a lado.
    blender -b -P Tools/Muralhas/previa_kit.py -- <saida.png>"""
import math
import sys

import bpy

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Muralhas/'
saida = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
pos = {'SM_Muralha_Portao': (0, 0, 0), 'SM_Muralha_Portao_Folhas': (0, 0.4, 0), 'SM_Muralha_Reta': (-9.5, 0, 0),
       'SM_Muralha_Reta2': (-17.5, 0, 0), 'SM_Muralha_Torre_Redonda': (-24.5, 0.6, 0), 'SM_Muralha_Contraforte': (-13.5, 1.2, 0)}
for nome, p in pos.items():
    arq = nome.rstrip('2')
    bpy.ops.import_scene.gltf(filepath=RAIZ + arq + '.glb')
    for ob in bpy.context.selected_objects:
        ob.location = p
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
bpy.context.scene.collection.objects.link(cam)
cam.location = (-6, 26, 6)
cam.rotation_euler = (math.radians(84), 0, math.radians(180 + 20))
cam.data.lens = 26
bpy.context.scene.camera = cam
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'MATERIAL'
sc.display.shading.show_cavity = True
sc.display.shading.cavity_type = 'BOTH'
sc.display.shading.show_shadows = True
sc.render.resolution_x, sc.render.resolution_y = 1800, 900
sc.render.filepath = saida
bpy.ops.render.render(write_still=True)
print('PREVIA', saida)
