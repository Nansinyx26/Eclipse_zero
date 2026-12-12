"""Cria o material do rastro da lâmina (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/VFX/material_rastro.py
/Game/EclipseZero/VFX/M_RastroLamina: sem iluminação, translúcido, dois lados (aditivo ficava branco em chão claro). A cor vem da cor do vértice (o herói pinta
com Color/CoreColor do golpe, DT_Attacks) e o alfa do vértice esmaece com a idade. UV0.y vai da base (0) à ponta (1)
da lâmina: mais forte perto da ponta. UV0.x é a idade (0 = agora): a borda nova brilha mais.
Emissivo = cor * Intensidade (parâmetro, 3); opacidade = alfa * ponta^0,6 * (1 - idade)^1,5 * 0,85. Imprime MATERIAL_RASTRO {json}.
"""
import json

import unreal

MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
PASTA, NOME = '/Game/EclipseZero/VFX', 'M_RastroLamina'
# recria do zero (delete_all_material_expressions não apagava os nós antigos: o material acumulava nós soltos)
if EAL.does_asset_exist(PASTA + '/' + NOME):
    EAL.delete_asset(PASTA + '/' + NOME)
m = AT.create_asset(NOME, PASTA, unreal.Material, unreal.MaterialFactoryNew())
m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
m.set_editor_property('two_sided', True)
m.set_editor_property('used_with_static_lighting', False)


def no(cls, x, y):
    return MEL.create_material_expression(m, cls, x, y)


vc = no(unreal.MaterialExpressionVertexColor, -900, 0)
uv = no(unreal.MaterialExpressionTextureCoordinate, -900, 300)
# ponta: UV.y ^ 0,6
mask_y = no(unreal.MaterialExpressionComponentMask, -700, 300)
mask_y.set_editor_property('r', False)
mask_y.set_editor_property('g', True)
mask_y.set_editor_property('b', False)
mask_y.set_editor_property('a', False)
MEL.connect_material_expressions(uv, '', mask_y, '')
exp_p = no(unreal.MaterialExpressionConstant, -700, 420)
exp_p.set_editor_property('r', 0.6)
pot_p = no(unreal.MaterialExpressionPower, -500, 300)
MEL.connect_material_expressions(mask_y, '', pot_p, 'Base')
MEL.connect_material_expressions(exp_p, '', pot_p, 'Exp')
# idade: (1 - UV.x) ^ 1,5
mask_x = no(unreal.MaterialExpressionComponentMask, -700, 520)
mask_x.set_editor_property('r', True)
mask_x.set_editor_property('g', False)
mask_x.set_editor_property('b', False)
mask_x.set_editor_property('a', False)
MEL.connect_material_expressions(uv, '', mask_x, '')
um_menos = no(unreal.MaterialExpressionOneMinus, -500, 520)
MEL.connect_material_expressions(mask_x, '', um_menos, '')
exp_i = no(unreal.MaterialExpressionConstant, -500, 640)
exp_i.set_editor_property('r', 1.5)
pot_i = no(unreal.MaterialExpressionPower, -300, 520)
MEL.connect_material_expressions(um_menos, '', pot_i, 'Base')
MEL.connect_material_expressions(exp_i, '', pot_i, 'Exp')
# cor e alfa do vértice: saídas próprias do nó (a saída padrão é RGB, 3 componentes: máscara de A falha)
intens = no(unreal.MaterialExpressionScalarParameter, -300, 200)
intens.set_editor_property('parameter_name', 'Intensidade')
intens.set_editor_property('default_value', 3.0)
# emissivo = cor * Intensidade; opacidade = alfa * ponta * idade * 0,85 (translúcido: o azul aparece mesmo em chão claro)
em = no(unreal.MaterialExpressionMultiply, 0, 0)
MEL.connect_material_expressions(vc, '', em, 'A')
MEL.connect_material_expressions(intens, '', em, 'B')
MEL.connect_material_property(em, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
m2 = no(unreal.MaterialExpressionMultiply, -150, 300)
MEL.connect_material_expressions(pot_p, '', m2, 'A')
MEL.connect_material_expressions(pot_i, '', m2, 'B')
op1 = no(unreal.MaterialExpressionMultiply, 0, 300)
MEL.connect_material_expressions(vc, 'A', op1, 'A')
MEL.connect_material_expressions(m2, '', op1, 'B')
k = no(unreal.MaterialExpressionConstant, 0, 420)
k.set_editor_property('r', 0.85)
op = no(unreal.MaterialExpressionMultiply, 150, 300)
MEL.connect_material_expressions(op1, '', op, 'A')
MEL.connect_material_expressions(k, '', op, 'B')
MEL.connect_material_property(op, '', unreal.MaterialProperty.MP_OPACITY)
MEL.recompile_material(m)
EAL.save_loaded_asset(m, False)
print('MATERIAL_RASTRO ' + json.dumps({'material': m.get_path_name(), 'nos': MEL.get_num_material_expressions(m)}))
