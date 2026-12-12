"""Luvas do Kael v2 (mão MetaHuman + luva) no jogo. Roda no editor, PIE parado, DEPOIS de importar as duas peças:
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_importar_peca.py Armored_Gauntlet_fix
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_importar_peca.py Luvas_MetaHuman
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_luvas_mh.py usar|voltar
(FBX de Tools/ArmorPipeline/luva_mh.py.)
- Backup (1ª vez) de DA_Hero_Kael_V2.uasset em Saved/Backups/luvas_mh_2026-12-06/ (nunca sobrescreve).
- 'usar': MI_Kael_Armored_Gauntlet_fix -> pai M_EZ_ArmaduraMeshy_MantoMascara (Masked, R da cor de vértice esconde a mão
  da manopla) + parâmetros escalares/vetoriais copiados do MI original; MI_Kael_Luvas_MetaHuman recebe os mesmos
  parâmetros (mesmo brilho das veias); na ficha, Armored_Gauntlet -> Armored_Gauntlet_fix e Luvas_MetaHuman entra.
- 'voltar': ficha volta à manopla original e tira Luvas_MetaHuman (assets novos ficam, sem uso).
Manopla original, MI original e as outras peças não são tocados. Imprime EZ_LUVAS {json}.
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
ORIG, FIX, LUVAS = 'Armored_Gauntlet', 'Armored_Gauntlet_fix', 'Luvas_MetaHuman'
MASCARA = B + 'M_EZ_ArmaduraMeshy_MantoMascara'
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
r = {'modo': modo}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_LUVAS ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit
for slug in (FIX, LUVAS):
    if not EAL.does_asset_exist(B + slug + '/SKM_Kael_' + slug):
        print('EZ_LUVAS ' + json.dumps({'erro': 'importe antes: ' + slug}))
        raise SystemExit
bak = RAIZ + 'Saved/Backups/luvas_mh_2026-12-06/'
os.makedirs(bak, exist_ok=True)
arq = RAIZ + 'Content/EclipseZero/Data/Heroes/DA_Hero_Kael_V2.uasset'
if not os.path.exists(bak + 'DA_Hero_Kael_V2.uasset'):
    shutil.copy2(arq, bak + 'DA_Hero_Kael_V2.uasset')
    r['backup'] = bak + 'DA_Hero_Kael_V2.uasset'
else:
    r['backup'] = 'já existia (mantido)'
m_orig = EAL.load_asset(B + ORIG + '/SKM_Kael_' + ORIG)
m_fix = EAL.load_asset(B + FIX + '/SKM_Kael_' + FIX)
m_luvas = EAL.load_asset(B + LUVAS + '/SKM_Kael_' + LUVAS)


def copiar_param(de, para):
    c = {}
    for p in de.get_editor_property('scalar_parameter_values'):
        n = str(p.get_editor_property('parameter_info').get_editor_property('name'))
        MEL.set_material_instance_scalar_parameter_value(para, n, p.get_editor_property('parameter_value'))
        c[n] = round(p.get_editor_property('parameter_value'), 3)
    for p in de.get_editor_property('vector_parameter_values'):
        n = str(p.get_editor_property('parameter_info').get_editor_property('name'))
        v = p.get_editor_property('parameter_value')
        MEL.set_material_instance_vector_parameter_value(para, n, v)
        c[n] = [round(v.r, 3), round(v.g, 3), round(v.b, 3)]
    MEL.update_material_instance(para)
    EAL.save_loaded_asset(para, False)
    return c


if modo == 'usar':
    if not EAL.does_asset_exist(MASCARA):
        print('EZ_LUVAS ' + json.dumps({'erro': 'falta ' + MASCARA + ' (rode ue_manto_mascara.py)'}))
        raise SystemExit
    mi_o = EAL.load_asset(B + ORIG + '/MI_Kael_' + ORIG)
    mi_f = EAL.load_asset(B + FIX + '/MI_Kael_' + FIX)
    mi_l = EAL.load_asset(B + LUVAS + '/MI_Kael_' + LUVAS)
    MEL.set_material_instance_parent(mi_f, EAL.load_asset(MASCARA))
    r['manopla_fix'] = {'pai': 'M_EZ_ArmaduraMeshy_MantoMascara', 'parametros': copiar_param(mi_o, mi_f)}
    r['luvas'] = {'pai': mi_l.get_editor_property('parent').get_name(), 'parametros': copiar_param(mi_o, mi_l)}
ficha = EAL.load_asset(FICHA)
pecas = [p for p in ficha.get_editor_property('armor_pieces')]
r['antes'] = [p.get_name() if p else None for p in pecas]
if modo == 'usar':
    pecas = [m_fix if p == m_orig else p for p in pecas]
    if m_luvas not in pecas:
        pecas.insert(pecas.index(m_fix) + 1 if m_fix in pecas else len(pecas), m_luvas)
else:
    pecas = [m_orig if p == m_fix else p for p in pecas if p != m_luvas]
ficha.set_editor_property('armor_pieces', pecas)
EAL.save_loaded_asset(ficha, False)
r['depois'] = [p.get_name() if p else None for p in ficha.get_editor_property('armor_pieces')]
print('EZ_LUVAS ' + json.dumps(r, ensure_ascii=False))
