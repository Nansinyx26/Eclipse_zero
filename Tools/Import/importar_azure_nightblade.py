"""Importa a espada nova do Kael (Meshy, Azure Nightblade) para /Game/EclipseZero/Weapons/Kael/azure_nightblade.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/importar_azure_nightblade.py
Origem: Data/Kael/Espada/Azure_Nightblade.glb (cópia do arquivo da área de trabalho; o original não é tocado).
Não substitui a espada antiga (kael_espada_oficial continua no projeto). Imprime NIGHTBLADE {json}.
"""
import json
import unreal

ORIGEM = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Kael/Espada/Azure_Nightblade.glb'
DESTINO = '/Game/EclipseZero/Weapons/Kael/azure_nightblade'
EAL = unreal.EditorAssetLibrary
t = unreal.AssetImportTask()
t.set_editor_property('filename', ORIGEM)
t.set_editor_property('destination_path', DESTINO)
t.set_editor_property('automated', True)
t.set_editor_property('replace_existing', True)
t.set_editor_property('save', True)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
caminhos = list(t.get_editor_property('imported_object_paths') or [])
r = {'importados': caminhos}
for p in caminhos:
    a = EAL.load_asset(p)
    if isinstance(a, unreal.StaticMesh):
        b = a.get_bounding_box()
        r['malha'] = p
        r['bbox_min'] = [round(b.min.x, 1), round(b.min.y, 1), round(b.min.z, 1)]
        r['bbox_max'] = [round(b.max.x, 1), round(b.max.y, 1), round(b.max.z, 1)]
        r['triangulos'] = a.get_num_triangles(0)
        r['materiais'] = [s.get_editor_property('material_interface').get_name() for s in a.get_editor_property('static_materials') if s.get_editor_property('material_interface')]
print('NIGHTBLADE ' + json.dumps(r, ensure_ascii=False))
