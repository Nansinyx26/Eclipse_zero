"""Fases 12/13 · DT_Weapons (WEAPON_DEFS) e mapa do menu principal (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/importar_armas_menu.py
Comprimento e empunhadura de tools/importar_arma.py (ARMAS: len em unidades do jogo, cabo 0–1).
O Exoesqueleto fica fora (é armadura: Fase 12).
"""
import json

import unreal

EAL = unreal.EditorAssetLibrary
FERR = unreal.AssetToolsHelpers.get_asset_tools()
EXP = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/WebExport'
U = 100.0 / 34.0
# glb → (pasta do herói, len, cabo) de tools/importar_arma.py
ARMAS = {
    'kael_espada_oficial.glb': ('Kael', 64, 0.1), 'lyra_arco.glb': ('Lyra', 46, 0.5),
    'drakos_machado.glb': ('Drakos', 60, 0.2), 'drakos_martelo.glb': ('Drakos', 60, 0.2),
    'orion_laminas_v2.glb': ('Orion', 34, 0.25), 'orion_secundaria.glb': ('Orion', 19, 0.1),
    'sera_bastao.glb': ('Sera', 62, 0.45), 'sera_drone.glb': ('Sera', 17, 0.5),
}
rel = {'erros': []}

with open(EXP + '/WEAPON_DEFS.json', encoding='utf-8') as f:
    armas = json.load(f)['valor']

linhas = []
for wid, w in armas.items():
    if w.get('kind') == 'armor':
        continue
    st = w.get('stats') or {}
    glb = (w.get('glb') or '').split('/')[-1]
    pasta, comp, cabo = ARMAS.get(glb, (None, 0, 0))
    malha = ''
    if pasta:
        stem = glb[:-4]
        malha = '/Game/EclipseZero/Weapons/%s/%s/StaticMeshes/%s.%s' % (pasta, stem, stem, stem)
    linhas.append({
        'Name': wid, 'DisplayName': w.get('name') or wid, 'Owner': w.get('owner') or 'all', 'Kind': w.get('kind') or '',
        'Description': w.get('desc') or '', 'Damage': float(st.get('dmg') or st.get('dps') or 0),
        'Range': float(st.get('range') or st.get('radius') or 0) * U, 'Speed': float(st.get('speed') or 1),
        'Crit': float(st.get('crit') or 0), 'bGadget': bool(w.get('gadget')), 'bImplemented': bool(w.get('implemented', True)),
        'CombatStyle': 'orion_pistol' if (w.get('owner') == 'orion' and w.get('kind') == 'pistol') else '',
        'Mesh': malha, 'LengthCm': comp * U, 'GripFraction': cabo,
    })

caminho = '/Game/EclipseZero/Data/Items/DT_Weapons'
if EAL.does_asset_exist(caminho):
    dt = EAL.load_asset(caminho)
else:
    fab = unreal.DataTableFactory()
    fab.set_editor_property('struct', unreal.EZWeaponDef.static_struct())
    dt = FERR.create_asset('DT_Weapons', '/Game/EclipseZero/Data/Items', unreal.DataTable, fab)
rel['ok'] = bool(unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(dt, json.dumps(linhas, ensure_ascii=False)))
EAL.save_loaded_asset(dt, False)
rel['armas'] = [str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(dt)]

# Mapa do menu principal (modo de jogo AEZMenuGameMode)
MENU = '/Game/EclipseZero/Maps/L_MenuPrincipal'
mundo = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
if EAL.does_asset_exist(MENU):
    EAL.delete_asset(MENU)
mundo.get_world_settings().set_editor_property('default_game_mode', unreal.EZMenuGameMode)
rel['menu_salvo'] = bool(unreal.EditorLoadingAndSavingUtils.save_map(mundo, MENU))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/EclipseZero/Maps/L_Prototipo_Movimento')
print('RELATORIO_ARMAS_MENU ' + json.dumps(rel, ensure_ascii=False))
