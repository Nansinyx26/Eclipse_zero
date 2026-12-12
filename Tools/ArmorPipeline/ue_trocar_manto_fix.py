"""Troca o manto do Kael v2 pela cópia _fix (ou volta ao original). Roda no editor, PIE parado:
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_trocar_manto_fix.py usar|voltar
- Backup (1ª vez) de DA_Hero_Kael_V2.uasset em Saved/Backups/manto_fix_2026-12-06/ (nunca sobrescreve).
- 'usar': copia os parâmetros escalares/vetoriais do MI do manto original para MI_Kael_Manto_do_Abismo_Rachado_fix
  (mesmo visual; texturas continuam as cópias _fix, idênticas) e liga Two Sided no MI _fix (pedido do usuário);
  troca a peça Manto_do_Abismo_Rachado por Manto_do_Abismo_Rachado_fix em ArmorPieces da ficha.
- 'voltar': devolve a peça original na ficha (os assets _fix ficam, sem uso).
O manto original, o MI original e as outras peças não são tocados. Imprime EZ_MANTO_FIX {json}.
"""
import json
import os
import shutil
import sys

import unreal

modo = sys.argv[1] if len(sys.argv) > 1 else 'usar'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
B = '/Game/EclipseZero/Characters/Heroes/Kael/Armaduras/'
ORIG, FIX = 'Manto_do_Abismo_Rachado', 'Manto_do_Abismo_Rachado_fix'
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
r = {'modo': modo}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_MANTO_FIX ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit
bak = RAIZ + 'Saved/Backups/manto_fix_2026-12-06/'
os.makedirs(bak, exist_ok=True)
arq = RAIZ + 'Content/EclipseZero/Data/Heroes/DA_Hero_Kael_V2.uasset'
if not os.path.exists(bak + 'DA_Hero_Kael_V2.uasset'):
    shutil.copy2(arq, bak + 'DA_Hero_Kael_V2.uasset')
    r['backup'] = bak + 'DA_Hero_Kael_V2.uasset'
else:
    r['backup'] = 'já existia (mantido)'
m_orig = EAL.load_asset(B + ORIG + '/SKM_Kael_' + ORIG)
m_fix = EAL.load_asset(B + FIX + '/SKM_Kael_' + FIX)
if modo == 'usar':
    mi_o = EAL.load_asset(B + ORIG + '/MI_Kael_' + ORIG)
    mi_f = EAL.load_asset(B + FIX + '/MI_Kael_' + FIX)
    copiados = {}
    for p in mi_o.get_editor_property('scalar_parameter_values'):
        n = str(p.get_editor_property('parameter_info').get_editor_property('name'))
        v = p.get_editor_property('parameter_value')
        MEL.set_material_instance_scalar_parameter_value(mi_f, n, v)
        copiados[n] = round(v, 3)
    for p in mi_o.get_editor_property('vector_parameter_values'):
        n = str(p.get_editor_property('parameter_info').get_editor_property('name'))
        v = p.get_editor_property('parameter_value')
        MEL.set_material_instance_vector_parameter_value(mi_f, n, v)
        copiados[n] = [round(v.r, 3), round(v.g, 3), round(v.b, 3)]
    ov = mi_f.get_editor_property('base_property_overrides')
    ov.set_editor_property('override_two_sided', True)
    ov.set_editor_property('two_sided', True)
    mi_f.set_editor_property('base_property_overrides', ov)
    MEL.update_material_instance(mi_f)
    EAL.save_loaded_asset(mi_f, False)
    r['parametros_copiados'] = copiados
    r['two_sided'] = True
ficha = EAL.load_asset(FICHA)
pecas = list(ficha.get_editor_property('armor_pieces'))
de, para = (m_orig, m_fix) if modo == 'usar' else (m_fix, m_orig)
trocas = 0
for i, p in enumerate(pecas):
    if p == de:
        pecas[i] = para
        trocas += 1
ficha.set_editor_property('armor_pieces', pecas)
EAL.save_loaded_asset(ficha, False)
r['trocas'] = trocas
r['pecas'] = [p.get_name() if p else None for p in ficha.get_editor_property('armor_pieces')]
r['usa_tecido_fix'] = unreal.EZClothLibrary.is_section_using_cloth(m_fix, 0, 0)
print('EZ_MANTO_FIX ' + json.dumps(r, ensure_ascii=False))
