"""Máscara de opacidade do manto _fix (roda no editor, PIE parado; rodar DEPOIS de ue_importar_peca.py, que volta o pai do MI):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_manto_mascara.py [usar|voltar]
- Cria (uma vez) M_EZ_ArmaduraMeshy_MantoMascara = CÓPIA de M_EZ_ArmaduraMeshy (o mestre das outras peças não muda) com
  Blend Mode Masked, Two Sided e Opacity Mask = VertexColor.R.
- 'usar': MI_Kael_Manto_do_Abismo_Rachado_fix passa a ter essa cópia como pai (parâmetros mantidos). 'voltar': pai = mestre.
Por que: drapear_manto.py pinta R=0 nas abas que no manto original atravessavam o corpo pela frente (20 % dos vértices;
na forma nova virariam faixas achatadas). Nenhum polígono é apagado. Imprime EZ_MASCARA {json}.
"""
import json
import sys

import unreal

modo = sys.argv[1] if len(sys.argv) > 1 else 'usar'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
B = '/Game/EclipseZero/Characters/Heroes/Kael/Armaduras/'
MESTRE = B + 'M_EZ_ArmaduraMeshy'
COPIA = B + 'M_EZ_ArmaduraMeshy_MantoMascara'
MI = B + 'Manto_do_Abismo_Rachado_fix/MI_Kael_Manto_do_Abismo_Rachado_fix'
r = {'modo': modo}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_MASCARA ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit
if not EAL.does_asset_exist(COPIA):
    EAL.duplicate_asset(MESTRE, COPIA)
    m = EAL.load_asset(COPIA)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('opacity_mask_clip_value', 0.5)
    vc = MEL.create_material_expression(m, unreal.MaterialExpressionVertexColor, -600, 900)
    r['ligado'] = MEL.connect_material_property(vc, 'R', unreal.MaterialProperty.MP_OPACITY_MASK)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    r['copia'] = 'criada'
else:
    r['copia'] = 'já existia'
mi = EAL.load_asset(MI)
MEL.set_material_instance_parent(mi, EAL.load_asset(COPIA if modo == 'usar' else MESTRE))
MEL.update_material_instance(mi)
EAL.save_loaded_asset(mi, False)
r['pai'] = mi.get_editor_property('parent').get_name()
r['parametros'] = {str(p.get_editor_property('parameter_info').get_editor_property('name')): round(p.get_editor_property('parameter_value'), 3)
                   for p in mi.get_editor_property('scalar_parameter_values')}
print('EZ_MASCARA ' + json.dumps(r, ensure_ascii=False))
