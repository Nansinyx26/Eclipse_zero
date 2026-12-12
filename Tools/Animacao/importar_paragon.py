"""Importa animações do pacote Fab "Paragon animations retargeted to Manny" (FBX, esqueleto do manequim UE5) e
redireciona para o Kael (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/importar_paragon.py <Heroi> <subcaminho> [...]
Ex.: KwangManny Attack/PrimaryAttack_A_Slow Hitreact_Fwd
Origem (só leitura): C:/ProgramData/Epic/EpicGamesLauncher/VaultCache/FabLibrary/Paragon_animations_retargeted_to_Manny-*/.
1) FBX -> /Game/EclipseZero/Animations/Paragon/<Heroi>/Manny/ no esqueleto /Game/Characters/Mannequins/Meshes/SK_Mannequin
   (importador FBX clássico: Interchange.FeatureFlags.Import.FBX desligado só durante a importação).
2) IK Retargeter RTG_Mannequin_Kael -> /Game/EclipseZero/Animations/Paragon/<Heroi>/Kael/<nome>_Kael.
Imprime PARAGON {json}.
"""
import glob
import json
import os
import sys

import unreal

BASE = glob.glob('C:/ProgramData/Epic/EpicGamesLauncher/VaultCache/FabLibrary/Paragon_animations_retargeted_to_Manny-*/fbx/'
                 'paragonanimationsretarge_extracted/ParagonAnimationsRetargetedToManny')[0]
heroi = sys.argv[1]
itens = sys.argv[2:]
DEST = '/Game/EclipseZero/Animations/Paragon/%s' % heroi
EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
esq = EAL.load_asset('/Game/Characters/Mannequins/Meshes/SK_Mannequin')
manny = EAL.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple')
d = EAL.load_asset('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH')
kael = d.get_editor_property('skeletal_mesh')
kael = kael.load_synchronous() if hasattr(kael, 'load_synchronous') else kael
rtg = EAL.load_asset('/Game/EclipseZero/Animations/Retarget/RTG_Mannequin_Kael')
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
r = {'importadas': [], 'redirecionadas': [], 'erros': []}

unreal.SystemLibrary.execute_console_command(mundo, 'Interchange.FeatureFlags.Import.FBX 0')
tarefas = []
for it in itens:
    arq = None
    for ext in ('.FBX', '.fbx'):
        if os.path.exists('%s/%s/%s%s' % (BASE, heroi, it, ext)):
            arq = '%s/%s/%s%s' % (BASE, heroi, it, ext)
    if not arq:
        r['erros'].append('sem arquivo: ' + it)
        continue
    sub = os.path.dirname(it)
    t = unreal.AssetImportTask()
    t.filename = arq
    t.destination_path = DEST + '/Manny' + ('/' + sub if sub else '')
    t.automated = True
    t.replace_existing = True
    t.save = True
    op = unreal.FbxImportUI()
    op.set_editor_property('import_mesh', False)
    op.set_editor_property('import_animations', True)
    op.set_editor_property('import_as_skeletal', True)
    op.set_editor_property('skeleton', esq)
    op.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_ANIMATION)
    ad = op.get_editor_property('anim_sequence_import_data')
    ad.set_editor_property('import_bone_tracks', True)
    ad.set_editor_property('remove_redundant_keys', False)
    op.set_editor_property('anim_sequence_import_data', ad)
    t.options = op
    tarefas.append((it, t))
AT.import_asset_tasks([t for _, t in tarefas])
unreal.SystemLibrary.execute_console_command(mundo, 'Interchange.FeatureFlags.Import.FBX 1')

origem = []
for it, t in tarefas:
    nome = os.path.basename(it)
    caminho = '%s/%s' % (t.destination_path, nome)
    a = EAL.load_asset(caminho)
    if isinstance(a, unreal.AnimSequence):
        r['importadas'].append([it, round(a.get_play_length(), 3)])
        origem.append(unreal.AssetData(caminho) if hasattr(unreal, 'AssetData') and False else unreal.EditorAssetLibrary.find_asset_data(caminho))
    else:
        r['erros'].append('não importou: %s (%s)' % (it, type(a).__name__ if a else None))
if origem:
    # Assinatura da 5.8: ..., suffix, target_path, use_source_path, include_referenced_assets, overwrite_existing_files
    novos = unreal.IKRetargetBatchOperation.duplicate_and_retarget(origem, manny, kael, rtg, '', '', '', '_Kael',
                                                                  DEST + '/Kael', False, False, True)
    r['redirecionadas'] = [str(n.get_editor_property('package_name')) for n in novos]
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('PARAGON ' + json.dumps(r, ensure_ascii=False))
