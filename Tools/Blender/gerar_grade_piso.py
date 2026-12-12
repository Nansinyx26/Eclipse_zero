"""Grade de piso para o Nanite Tessellation (o relevo vem do mapa de altura; a grade só dá a base subdividida):
    "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P Tools/Blender/gerar_grade_piso.py -- <saida.glb> [lado_m] [quadros]
Plano lado×lado (padrão 8 m) com quadros×quadros (padrão 64, 12,5 cm), UV 0..1, normal para cima, origem no centro."""
import sys

import bmesh
import bpy

a = sys.argv[sys.argv.index('--') + 1:]
saida = a[0]
lado = float(a[1]) if len(a) > 1 else 8.0
n = int(a[2]) if len(a) > 2 else 64
bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=lado / 2, calc_uvs=True)
me = bpy.data.meshes.new('SM_Piso_Grade')
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.new('SM_Piso_Grade', me)
bpy.context.scene.collection.objects.link(ob)
bpy.ops.export_scene.gltf(filepath=saida, export_format='GLB', use_selection=False, export_yup=True)
print('GRADE ok', len(me.vertices), 'vertices', lado, 'm')
