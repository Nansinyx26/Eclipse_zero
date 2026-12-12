"""Liga a espada nova na ficha do Kael v2 (DA_Hero_Kael_V2), PIE parado:
    python -I Tools/UnrealRemote/ez_remote.py Tools/SwordHolster/ue_ficha_espada.py [voltar]
- WeaponMesh = SM_Kael_Sword; mão = socket Sword_Grip_R, costas = socket Sword_Back (malha do corpo), transformações
  identidade (o pivô da espada é o centro da pegada e os eixos seguem a convenção dos sockets).
- Backup do .uasset em Saved/SwordHolster/backup/ (uma vez) e dos valores antigos em Saved/SwordHolster/ficha_v2_antes.json.
- 'voltar': restaura os valores do JSON (Azure Nightblade, hand_r/spine_03 + transformações do kael_rig).
Imprime EZ_FICHA_ESPADA {json}.
"""
import json
import os
import shutil
import sys

import unreal

FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
ESPADA = '/Game/EclipseZero/Weapons/Kael/SwordHolster/SM_Kael_Sword'
EAL = unreal.EditorAssetLibrary
SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'SwordHolster/'
ANTES = SAVED + 'ficha_v2_antes.json'
CAMPOS = ('weapon_mesh', 'weapon_hand_bone', 'weapon_hand_transform', 'weapon_back_bone', 'weapon_back_transform')
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_FICHA_ESPADA ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit
da = EAL.load_asset(FICHA)


def t2d(t):
    r = t.rotation.rotator()
    return {'t': [t.translation.x, t.translation.y, t.translation.z], 'r': [r.roll, r.pitch, r.yaw], 's': [t.scale3d.x, t.scale3d.y, t.scale3d.z]}


def d2t(d):
    return unreal.Transform(unreal.Vector(*d['t']), unreal.Rotator(roll=d['r'][0], pitch=d['r'][1], yaw=d['r'][2]), unreal.Vector(*d['s']))


os.makedirs(SAVED + 'backup', exist_ok=True)
arq = unreal.Paths.convert_relative_path_to_full(unreal.SystemLibrary.get_project_content_directory()) + FICHA.replace('/Game/', '') + '.uasset'
if not os.path.exists(SAVED + 'backup/' + os.path.basename(arq)):
    shutil.copy2(arq, SAVED + 'backup/' + os.path.basename(arq))
if not os.path.exists(ANTES):
    v = {}
    for c in CAMPOS:
        x = da.get_editor_property(c)
        v[c] = t2d(x) if isinstance(x, unreal.Transform) else (x.get_path_name() if hasattr(x, 'get_path_name') else str(x))
    json.dump(v, open(ANTES, 'w', encoding='utf-8'), indent=1)
r = {}
if 'voltar' in sys.argv[1:]:
    v = json.load(open(ANTES, encoding='utf-8'))
    da.set_editor_property('weapon_mesh', EAL.load_asset(v['weapon_mesh'].split('.')[0]))
    da.set_editor_property('weapon_hand_bone', v['weapon_hand_bone'])
    da.set_editor_property('weapon_hand_transform', d2t(v['weapon_hand_transform']))
    da.set_editor_property('weapon_back_bone', v['weapon_back_bone'])
    da.set_editor_property('weapon_back_transform', d2t(v['weapon_back_transform']))
    r['voltou'] = True
else:
    da.set_editor_property('weapon_mesh', EAL.load_asset(ESPADA))
    da.set_editor_property('weapon_hand_bone', 'Sword_Grip_R')
    da.set_editor_property('weapon_hand_transform', unreal.Transform())
    da.set_editor_property('weapon_back_bone', 'Sword_Back')
    da.set_editor_property('weapon_back_transform', unreal.Transform())
EAL.save_loaded_asset(da, False)
for c in CAMPOS:
    x = da.get_editor_property(c)
    r[c] = t2d(x) if isinstance(x, unreal.Transform) else (x.get_name() if hasattr(x, 'get_name') else str(x))
print('EZ_FICHA_ESPADA ' + json.dumps(r, ensure_ascii=False))
