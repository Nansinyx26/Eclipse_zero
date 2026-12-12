"""Ficha do Kael v2 (corpo inteiro MetaHuman + armadura modular + elmo) e animação do elmo (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_ficha_kael_v2.py
- Importa Data/ArmorPipeline/Kael/Animacoes/A_KaelV2_Elmo.fbx no esqueleto do corpo -> .../Kael/Animacoes/A_KaelV2_Elmo.
- /Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2 = cópia de DA_Hero_Kael_MH (atributos, habilidades, armas) com:
  MetaHumanBlueprint = BP_MHC_Kael_Veyron_Corpo, corpo inteiro (sem 'só cabeça'), ArmorPieces (7 peças), HelmetMesh,
  HelmetAnim, animações de corpo do MetaHuman (Characters/MetaHumans/Animation, *_MH).
As fichas antigas ficam intactas (DA_Hero_Kael_MH = só cabeça; DA_Hero_Kael = clássico). No jogo: ?Hero=Kael_V2.
Imprime EZ_FICHA_V2 {json}.
"""
import json

import unreal

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
K = '/Game/EclipseZero/Characters/Heroes/Kael/'
B = K + 'Armaduras/'
CORPO = K + 'MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/'
MHA = '/Game/EclipseZero/Characters/MetaHumans/Animation/'
ORIGEM = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH'
DESTINO = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
r = {}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_FICHA_V2 ' + json.dumps({'erro': 'PIE rodando'}))
    raise SystemExit

# ---- animação do elmo ----
corpo = EAL.load_asset(CORPO + 'Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh')
ui = unreal.FbxImportUI()
ui.import_mesh = False
ui.import_animations = True
ui.import_as_skeletal = True
ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_ANIMATION
ui.skeleton = corpo.skeleton
ui.anim_sequence_import_data.set_editor_property('import_custom_attribute', False)
t = unreal.AssetImportTask()
t.filename = RAIZ + 'Data/ArmorPipeline/Kael/Animacoes/A_KaelV2_Elmo.fbx'
t.destination_path = K + 'Animacoes'
t.destination_name = 'A_KaelV2_Elmo'
t.automated = True
t.replace_existing = True
t.save = True
t.options = ui
AT.import_asset_tasks([t])
anim = None
for p in t.get_editor_property('imported_object_paths'):
    o = EAL.load_asset(p)
    if isinstance(o, unreal.AnimSequence):
        anim = o
r['anim'] = anim.get_path_name() if anim else None
r['anim_s'] = round(anim.get_play_length(), 2) if anim else None

# ---- ficha ----
if not EAL.does_asset_exist(DESTINO):
    EAL.duplicate_asset(ORIGEM, DESTINO)
d = EAL.load_asset(DESTINO)
d.set_editor_property('meta_human_blueprint', EAL.load_blueprint_class(CORPO + 'BP_MHC_Kael_Veyron_Corpo'))
d.set_editor_property('meta_human_head_only', False)
d.set_editor_property('armor_mesh', None)
d.set_editor_property('hide_body_under_armor', True)
pecas = ['Subarmadura_Tecno', 'Fantasy_Armor', 'fantasy_pants', 'Botas_Alta_Fenda', 'Armored_Gauntlet', 'Tassete_Asa_de_Corvo',
         'Manto_do_Abismo_Rachado']
d.set_editor_property('armor_pieces', [EAL.load_asset(B + s + '/SKM_Kael_' + s) for s in pecas])
d.set_editor_property('helmet_mesh', EAL.load_asset(B + 'Elmo_Corvo_Rachado/SKM_Kael_Elmo_Corvo_Rachado'))
d.set_editor_property('helmet_anim', anim)
d.set_editor_property('helmet_starts_on', False)
d.set_editor_property('helmet_swap_fraction', 0.45)


def a(n):
    return EAL.load_asset(MHA + n)


d.set_editor_property('locomotion_blend_space', a('BS_Idle_Walk_Run_MH'))
d.set_editor_property('jump_anim', a('MM_Jump_MH'))
d.set_editor_property('fall_anim', a('MM_Fall_Loop_MH'))
d.set_editor_property('dodge_anim', a('MM_Dash_MH'))
d.set_editor_property('hit_anim', a('MM_HitReact_Front_Lgt_01_MH'))
d.set_editor_property('death_anim', a('MM_Death_Front_01_MH'))
d.set_editor_property('light_attack_anims', [a('MM_Attack_01_MH'), a('MM_Attack_02_MH'), a('MM_Attack_03_MH')])
d.set_editor_property('heavy_attack_anim', a('MM_Attack_03_MH'))
d.set_editor_property('charged_attack_anim', a('MM_ChargedAttack_MH'))
EAL.save_loaded_asset(d, False)
r['ficha'] = DESTINO
r['pecas'] = len(d.get_editor_property('armor_pieces'))
r['elmo'] = d.get_editor_property('helmet_mesh').get_name() if d.get_editor_property('helmet_mesh') else None
r['corpo_inteiro'] = not d.get_editor_property('meta_human_head_only')
print('EZ_FICHA_V2 ' + json.dumps(r, ensure_ascii=False))
