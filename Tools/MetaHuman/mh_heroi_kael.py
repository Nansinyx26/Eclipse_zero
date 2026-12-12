"""Ficha do Kael com a cabeça do MetaHuman (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_heroi_kael.py
/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH = DA_Hero_Kael (corpo original kael_rig com o casaco, animações,
atributos, habilidades, armas e armaduras do original) + SÓ a cabeça do MetaHuman (rosto, cabelo, sobrancelhas,
cílios de MHC_Kael_Veyron) no osso 'head' + a espada Tempestade Nula original visível (mão/costas).
O corpo inteiro do MetaHuman não é usado (pedido do usuário: só rosto e cabelo). A DA_Hero_Kael fica intacta
(backup: ?Hero=kael_classico). Imprime MH_HEROI {json}.
"""
import json

import unreal

EAL = unreal.EditorAssetLibrary
ORIGEM = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael'
DESTINO = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH'
BP = '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron/BP_MHC_Kael_Veyron'
ESPADA = '/Game/EclipseZero/Weapons/Kael/kael_espada_oficial/StaticMeshes/kael_espada_oficial'
ESCALA = 0.63   # 190 cm no GLB normalizado -> ~120 cm
# Encaixes da espada nos ossos do kael_rig (calibrados no PIE com Tools/Testes/teste_kael_mh.py calibrar)
MAO = unreal.Transform(location=[-2.13, -44.33, -4.89], rotation=unreal.Rotator(roll=-18.21, pitch=73.9, yaw=-110.85), scale=[ESCALA] * 3)
COSTAS = unreal.Transform(location=[-5.78, -21.79, -14.77], rotation=unreal.Rotator(roll=-8.07, pitch=24.78, yaw=-26.71), scale=[ESCALA] * 3)
COPIAR = ['display_name', 'title', 'role', 'lore', 'theme_color', 'max_health', 'max_energy', 'web_move_speed',
          'web_body_radius', 'ability_ids', 'armor_ids', 'weapon_ids', 'unlock_type', 'unlock_value',
          'skeletal_mesh', 'unrigged_mesh', 'unrigged_mesh_transform', 'skeletal_mesh_transform',
          'locomotion_blend_space', 'jump_anim', 'fall_anim', 'dodge_anim', 'hit_anim', 'death_anim',
          'light_attack_anims', 'heavy_attack_anim', 'charged_attack_anim']

r = {}
o = EAL.load_asset(ORIGEM)
if not EAL.does_asset_exist(DESTINO):
    EAL.duplicate_asset(ORIGEM, DESTINO)
d = EAL.load_asset(DESTINO)
for p in COPIAR:
    d.set_editor_property(p, o.get_editor_property(p))
d.set_editor_property('meta_human_blueprint', EAL.load_blueprint_class(BP))
d.set_editor_property('meta_human_head_only', True)
d.set_editor_property('meta_human_head_bone', 'head')
d.set_editor_property('armor_mesh', None)
d.set_editor_property('weapon_mesh', EAL.load_asset(ESPADA))
d.set_editor_property('weapon_hand_bone', 'hand_r')
d.set_editor_property('weapon_hand_transform', MAO)
d.set_editor_property('weapon_back_bone', 'spine_03')
d.set_editor_property('weapon_back_transform', COSTAS)
EAL.save_loaded_asset(d, False)
r['ficha'] = DESTINO
r['corpo'] = d.get_editor_property('skeletal_mesh').get_name() if d.get_editor_property('skeletal_mesh') else None
r['locomocao'] = d.get_editor_property('locomotion_blend_space').get_name() if d.get_editor_property('locomotion_blend_space') else None
r['so_cabeca'] = d.get_editor_property('meta_human_head_only')
print('MH_HEROI ' + json.dumps(r, ensure_ascii=False))
