"""Importa uma armadura vestida no MetaHuman (FBX de Tools/Blender/vestir_metahuman.py) com o esqueleto do corpo:
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_importar_armadura.py <arquivo.fbx> <pasta destino> <corpo SkeletalMesh> [ficha]
Ex.: Data/MetaHuman/Kael/SKM_Kael_Armadura_n1.fbx /Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/Armaduras
     /Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron/Body/SKM_MHC_Kael_Veyron_BodyMesh
     /Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH  (opcional: grava a armadura na ficha, campo ArmorMesh)
Imprime MH_ARMADURA {json}.
"""
import json
import os
import sys

import unreal

arquivo, destino, corpo = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
ficha = sys.argv[4] if len(sys.argv) > 4 else None
EAL = unreal.EditorAssetLibrary
esqueleto = EAL.load_asset(corpo).skeleton
r = {'arquivo': arquivo, 'esqueleto': esqueleto.get_path_name()}

ui = unreal.FbxImportUI()
ui.import_mesh = True
ui.import_as_skeletal = True
ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH
ui.skeleton = esqueleto
ui.import_animations = False
ui.create_physics_asset = False
ui.import_materials = True
ui.import_textures = True
ui.skeletal_mesh_import_data.set_editor_property('import_morph_targets', False)
ui.skeletal_mesh_import_data.set_editor_property('update_skeleton_reference_pose', False)
ui.skeletal_mesh_import_data.set_editor_property('use_t0_as_ref_pose', False)
t = unreal.AssetImportTask()
t.filename = arquivo
t.destination_path = destino
t.automated = True
t.replace_existing = True
t.save = True
t.options = ui
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
importados = list(t.get_editor_property('imported_object_paths'))
r['importados'] = importados[:12]
malha = None
for p in importados:
    o = EAL.load_asset(p)
    if isinstance(o, unreal.SkeletalMesh):
        malha = o
if malha:
    r['malha'] = malha.get_path_name()
    r['esqueleto_malha'] = malha.skeleton.get_path_name() if malha.skeleton else None
    r['mesmo_esqueleto'] = malha.skeleton == esqueleto
    b = malha.get_bounds()
    r['caixa_cm'] = [round(b.box_extent.x * 2), round(b.box_extent.y * 2), round(b.box_extent.z * 2)]
    r['materiais'] = len(malha.materials)
    if ficha and r['mesmo_esqueleto']:
        d = EAL.load_asset(ficha)
        d.set_editor_property('armor_mesh', malha)
        EAL.save_loaded_asset(d, False)
        r['ficha'] = ficha
print('MH_ARMADURA ' + json.dumps(r, ensure_ascii=False))
