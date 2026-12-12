"""Calça fantasy_pants_fix (pesos das placas debaixo dos tassets, Tools/ArmorPipeline/calca_fix.py) na ficha do Kael v2.
Roda no editor, PIE parado, DEPOIS de importar a peça:
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_importar_peca.py fantasy_pants_fix
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_calca_fix.py usar|voltar|estado
- Backup (1ª vez) de DA_Hero_Kael_V2.uasset em Saved/Backups/calca_fix_2026-12-11/ (nunca sobrescreve).
- 'usar': MI_Kael_fantasy_pants_fix recebe os parâmetros escalares/vetoriais do MI original (mesmo visual); na ficha
  fantasy_pants -> fantasy_pants_fix, NA MESMA POSIÇÃO, em armor_pieces e (se existir) skin_layer_armor_pieces.
- 'voltar': ficha volta para fantasy_pants (o asset _fix fica, sem uso).
Calça original e MI original não são tocados. Imprime EZ_CALCA_FIX {json}.
"""
import json
import os
import shutil
import sys

import unreal

modo = sys.argv[1] if len(sys.argv) > 1 else 'estado'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
B = '/Game/EclipseZero/Characters/Heroes/Kael/Armaduras/'
ORIG, FIX = 'fantasy_pants', 'fantasy_pants_fix'
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
r = {'modo': modo}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_CALCA_FIX ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit
if modo != 'estado' and not EAL.does_asset_exist(B + FIX + '/SKM_Kael_' + FIX):
    print('EZ_CALCA_FIX ' + json.dumps({'erro': 'importe antes: ' + FIX}))
    raise SystemExit
ficha = EAL.load_asset(FICHA)
LISTAS = []                                   # armor_pieces e, se existir, a lista nova de peças de pele (inventário)
for prop in ('armor_pieces', 'skin_layer_armor_pieces'):
    try:
        LISTAS.append((prop, [p for p in ficha.get_editor_property(prop)]))
    except Exception:
        pass
r['antes'] = {k: [p.get_name() if p else None for p in v] for k, v in LISTAS}
if modo in ('usar', 'voltar'):
    bak = RAIZ + 'Saved/Backups/calca_fix_2026-12-11/'
    os.makedirs(bak, exist_ok=True)
    if not os.path.exists(bak + 'DA_Hero_Kael_V2.uasset'):
        shutil.copy2(RAIZ + 'Content/EclipseZero/Data/Heroes/DA_Hero_Kael_V2.uasset', bak + 'DA_Hero_Kael_V2.uasset')
        r['backup'] = bak + 'DA_Hero_Kael_V2.uasset'
    else:
        r['backup'] = 'já existia (mantido)'
    m_orig = EAL.load_asset(B + ORIG + '/SKM_Kael_' + ORIG)
    m_fix = EAL.load_asset(B + FIX + '/SKM_Kael_' + FIX)
    if modo == 'usar':
        mi_o = EAL.load_asset(B + ORIG + '/MI_Kael_' + ORIG)
        mi_f = EAL.load_asset(B + FIX + '/MI_Kael_' + FIX)
        c = {}
        for p in mi_o.get_editor_property('scalar_parameter_values'):
            n = str(p.get_editor_property('parameter_info').get_editor_property('name'))
            MEL.set_material_instance_scalar_parameter_value(mi_f, n, p.get_editor_property('parameter_value'))
            c[n] = round(p.get_editor_property('parameter_value'), 3)
        for p in mi_o.get_editor_property('vector_parameter_values'):
            n = str(p.get_editor_property('parameter_info').get_editor_property('name'))
            v = p.get_editor_property('parameter_value')
            MEL.set_material_instance_vector_parameter_value(mi_f, n, v)
            c[n] = [round(v.r, 3), round(v.g, 3), round(v.b, 3)]
        MEL.update_material_instance(mi_f)
        EAL.save_loaded_asset(mi_f, False)
        r['parametros_copiados'] = c
    de, para = (m_orig, m_fix) if modo == 'usar' else (m_fix, m_orig)
    for prop, pecas in LISTAS:                # troca NA MESMA POSIÇÃO; o resto da lista não muda
        if de in pecas:
            ficha.set_editor_property(prop, [para if p == de else p for p in pecas])
    r['salvo'] = EAL.save_asset(FICHA, only_if_is_dirty=False)
r['depois'] = {k: [p.get_name() if p else None for p in ficha.get_editor_property(k)] for k, _ in LISTAS}
print('EZ_CALCA_FIX ' + json.dumps(r, ensure_ascii=False))
