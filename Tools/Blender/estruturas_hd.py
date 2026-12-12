"""Versão HD de uma estrutura do jogo web para o Unreal: a FONTE original inteira (sem redução), no mesmo espaço
da versão reduzida já importada (Content/EclipseZero/Buildings/Estruturas/<id>/SM_<id>).
Repete o importar() de tools/blender/topologia/retopologia.py do jogo web (junta as malhas, aplica as
transformações, base em z = 0 e centro em X/Y) e PULA a redução: todos os triângulos e as texturas da fonte.
Grava um GLB sem Draco e com texturas JPEG/PNG (o Unreal não lê Draco nem WebP); a fonte não muda.
    blender -b --factory-startup --python Tools/Blender/estruturas_hd.py -- <fonte.glb> <saida.glb>
Imprime HD_ESTRUTURA {json} (triângulos, dimensões, imagens).
"""
import json
import sys

import bpy
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index('--') + 1:]
FONTE, SAIDA = a[0], a[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=FONTE)
malhas = [o for o in bpy.data.objects if o.type == 'MESH']
for o in list(bpy.data.objects):
    if o.type != 'MESH':
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in malhas:
    o.select_set(True)
bpy.context.view_layer.objects.active = malhas[0]
if len(malhas) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.parent = None
ob.name = 'Estrutura'
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
xs = [v.co for v in ob.data.vertices]
mn = Vector((min(v.x for v in xs), min(v.y for v in xs), min(v.z for v in xs)))
mx = Vector((max(v.x for v in xs), max(v.y for v in xs), max(v.z for v in xs)))
ob.data.transform(Matrix.Translation(Vector((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z))))
ob.data.update()
imgs = [(im.name, list(im.size), im.file_format) for im in bpy.data.images if im.size[0]]
webp = any(f == 'WEBP' for _, _, f in imgs)
ob.data.calc_loop_triangles()
bpy.ops.export_scene.gltf(filepath=SAIDA, export_format='GLB', use_selection=True, export_apply=True,
                          export_yup=True, export_normals=True, export_texcoords=True, export_materials='EXPORT',
                          export_image_format='JPEG' if webp else 'AUTO', export_jpeg_quality=95,
                          export_draco_mesh_compression_enable=False)
print('HD_ESTRUTURA ' + json.dumps({'fonte': FONTE, 'saida': SAIDA, 'malhas': len(malhas),
                                    'tri': len(ob.data.loop_triangles), 'dims': [round(x, 3) for x in ob.dimensions],
                                    'imagens': imgs, 'webp_para_jpeg': webp}, ensure_ascii=False), flush=True)
