"""Elmo v2 do Kael (materializa/evapora) no jogo (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_elmo_v2.py
- Importa Data/ArmorPipeline/Kael/Animacoes/A_KaelV2_Elmo_v2.fbx (anim_capacete_v2.py: mãos sobem pela FRENTE e seguram o
  elmo enquanto ele se forma) no esqueleto do corpo -> .../Kael/Animacoes/A_KaelV2_Elmo_v2 (só se ainda não existir; a v1 fica).
- Ficha DA_Hero_Kael_V2 (backup do .uasset em Saved/Backups/elmo_materializar/ antes): HelmetAnim = v2,
  HelmetSwapFraction = 14/52 (mãos chegam ao elmo); se o C++ novo já estiver compilado: HelmetFormSeconds = 0,8
  (quadros 14 -> 38) e os efeitos HelmetFormFx/HelmetEvaporateFx (NS_Kael_Elmo_Formar/_Evaporar, se existirem).
Imprime EZ_ELMO_V2 {json}.
"""
import json
import os
import shutil
import sys

import unreal

sys.stdout.reconfigure(encoding="utf-8")
EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
K = '/Game/EclipseZero/Characters/Heroes/Kael/'
CORPO = K + 'MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/'
ANIM = K + 'Animacoes/A_KaelV2_Elmo_v2'
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
FX = '/Game/EclipseZero/VFX/Kael/'
r = {}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_ELMO_V2 ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit

if EAL.does_asset_exist(ANIM):
    r['anim_import'] = 'já existia (não reimportada)'
else:
    corpo = EAL.load_asset(CORPO + 'Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh')
    ui = unreal.FbxImportUI()
    ui.import_mesh = False
    ui.import_animations = True
    ui.import_as_skeletal = True
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_ANIMATION
    ui.skeleton = corpo.skeleton
    ui.anim_sequence_import_data.set_editor_property('import_custom_attribute', False)
    t = unreal.AssetImportTask()
    t.filename = RAIZ + 'Data/ArmorPipeline/Kael/Animacoes/A_KaelV2_Elmo_v2.fbx'
    t.destination_path = K + 'Animacoes'
    t.destination_name = 'A_KaelV2_Elmo_v2'
    t.automated = True
    t.replace_existing = False
    t.save = True
    t.options = ui
    AT.import_asset_tasks([t])
    r['anim_import'] = [str(p) for p in t.get_editor_property('imported_object_paths')]
anim = EAL.load_asset(ANIM) if EAL.does_asset_exist(ANIM) else None
if not isinstance(anim, unreal.AnimSequence):
    print('EZ_ELMO_V2 ' + json.dumps({'erro': 'animação não importada', **r}, ensure_ascii=False))
    raise SystemExit
r['anim_s'] = round(anim.get_play_length(), 3)
r['anim_esqueleto'] = anim.get_editor_property('skeleton').get_path_name()

arq = RAIZ + 'Content/' + FICHA[len('/Game/'):] + '.uasset'
bk = RAIZ + 'Saved/Backups/elmo_materializar/DA_Hero_Kael_V2.uasset'
if not os.path.exists(bk):
    shutil.copy2(arq, bk)
r['backup_ficha'] = bk
d = EAL.load_asset(FICHA)
r['antes'] = {'helmet_anim': d.get_editor_property('helmet_anim').get_path_name() if d.get_editor_property('helmet_anim') else None,
              'helmet_swap_fraction': d.get_editor_property('helmet_swap_fraction')}
d.set_editor_property('helmet_anim', anim)
d.set_editor_property('helmet_swap_fraction', round(14 / 52, 3))
try:
    d.set_editor_property('helmet_form_seconds', 0.8)
    for prop, nome in (('helmet_form_fx', 'NS_Kael_Elmo_Formar'), ('helmet_evaporate_fx', 'NS_Kael_Elmo_Evaporar')):
        if EAL.does_asset_exist(FX + nome):
            d.set_editor_property(prop, EAL.load_asset(FX + nome))
            r[prop] = nome
        else:
            r[prop] = 'efeito ainda não existe'
    r['cpp_novo'] = True
except Exception as e:
    r['cpp_novo'] = 'ainda não compilado (%s)' % str(e)[:80]
EAL.save_asset(FICHA, only_if_is_dirty=False)
r['depois'] = {'helmet_anim': d.get_editor_property('helmet_anim').get_path_name(),
               'helmet_swap_fraction': d.get_editor_property('helmet_swap_fraction')}
print('EZ_ELMO_V2 ' + json.dumps(r, ensure_ascii=False))
