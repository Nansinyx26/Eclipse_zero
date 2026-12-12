"""Material da armadura vestida no MetaHuman, vindo do GLB original (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_material_armadura.py <original.glb> <pasta Fonte> <SkeletalMesh>
O FBX do Blender não traz as texturas do Meshy; o GLB original (só leitura) é importado pelo Interchange numa pasta
'Fonte' para gerar o material PBR com as texturas (cor, normal, metal/rugosidade), que vai para a malha com esqueleto.
A malha estática importada junto é apagada (só o material e as texturas ficam). Imprime MH_MATERIAL {json}.
"""
import json
import sys

import unreal

glb, pasta, malha = sys.argv[1], sys.argv[2], sys.argv[3]
EAL = unreal.EditorAssetLibrary
r = {'glb': glb}
t = unreal.AssetImportTask()
t.filename = glb
t.destination_path = pasta
t.automated = True
t.replace_existing = True
t.save = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
mat, texturas = None, []
for p in EAL.list_assets(pasta, recursive=True):
    o = EAL.load_asset(p)
    if isinstance(o, unreal.MaterialInterface) and not mat:
        mat = o
    elif isinstance(o, unreal.Texture2D):
        texturas.append(o.get_name())
    elif isinstance(o, unreal.StaticMesh):
        EAL.delete_asset(p)
r['material'] = mat.get_path_name() if mat else None
r['texturas'] = texturas
sk = EAL.load_asset(malha)
if mat and sk:
    # as structs da lista são cópias: alterar com set_editor_property e regravar a lista inteira
    mats = list(sk.get_editor_property('materials'))
    for m in mats:
        m.set_editor_property('material_interface', mat)
    sk.set_editor_property('materials', mats)
    EAL.save_loaded_asset(sk, False)
    r['aplicado'] = [m.material_interface.get_name() if m.material_interface else None
                     for m in sk.get_editor_property('materials')]
ok = sk and all(m.material_interface == mat for m in sk.get_editor_property('materials'))
for p in EAL.list_assets(pasta.rsplit('/', 1)[0], recursive=False):
    # material vazio que o FBX criou: só apaga depois de confirmar que a malha usa o material novo
    # (apagar um asset referenciado anula a referência — BUGS_E_SOLUCOES)
    if ok and p.split('/')[-1].split('.')[0] == 'Material_0':
        EAL.delete_asset(p)
        r['apagado'] = 'Material_0'
print('MH_MATERIAL ' + json.dumps(r, ensure_ascii=False))
