"""Exporta o corpo montado de um MetaHuman em FBX para o Blender vestir as armaduras originais (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_exportar_corpo.py <SkeletalMesh> <arquivo.fbx>
Ex.: /Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron/Body/SKM_MHC_Kael_Veyron_BodyMesh
     Data/MetaHuman/Kael/SKM_Kael_Body.fbx  (Data/ é intermediário do projeto, fora de Content).
Imprime MH_EXPORTAR {json}.
"""
import json
import os
import sys

import unreal

malha, arquivo = sys.argv[1], os.path.abspath(sys.argv[2])
os.makedirs(os.path.dirname(arquivo), exist_ok=True)
obj = unreal.EditorAssetLibrary.load_asset(malha)
if obj is None:   # com o PIE rodando o asset não carrega e o exportador da engine trava (assert em UnrealExporter.cpp)
    print('MH_EXPORTAR ' + json.dumps({'ok': False, 'erro': 'asset não carregou (PIE rodando?)', 'malha': malha}))
    raise SystemExit
t = unreal.AssetExportTask()
t.object = obj
t.filename = arquivo
t.automated = True
t.prompt = False
t.replace_identical = True
op = unreal.FbxExportOption()
op.fbx_export_compatibility = unreal.FbxExportCompatibility.FBX_2020
op.export_morph_targets = False
op.level_of_detail = False
op.collision = False
t.options = op
ok = unreal.Exporter.run_asset_export_task(t)
print('MH_EXPORTAR ' + json.dumps({'ok': ok, 'arquivo': arquivo, 'bytes': os.path.getsize(arquivo) if os.path.exists(arquivo) else 0,
                                   'ossos': obj.skeleton.get_name() if obj else None}))
