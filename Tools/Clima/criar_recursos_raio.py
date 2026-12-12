"""Recursos do RAIO e do TROVÃO (DOCUMENTACAO_SISTEMA_CLIMATICO_E_CEU.md, F2), editor com PIE parado:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Clima/criar_recursos_raio.py
- Sons: Data/Audio/Clima/trovao_{original,perto,distante}.wav (derivados por ffmpeg do thunder.mp3 do jogo
  original, assets/sfx/gerados; o original não é tocado) -> /Game/EclipseZero/Audio/Clima/SW_Trovao_*.
- Material /Game/EclipseZero/Clima/M_EZ_Raio: unlit, opaco, emissivo = Cor × Brilho (parâmetros), sem sombra,
  usado nos segmentos do raio (AEZLightningBolt).
Idempotente (reimporta por cima, recria o material só se não existe). Imprime RECURSOS_RAIO {json}."""
import json

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
DIR_SOM = '/Game/EclipseZero/Audio/Clima'
MAT = '/Game/EclipseZero/Clima/M_EZ_Raio'
r = {'sons': {}, 'erros': []}

tarefas = []
for n, dest in (('trovao_original', 'SW_Trovao_Original'), ('trovao_perto', 'SW_Trovao_Perto'), ('trovao_distante', 'SW_Trovao_Distante')):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', RAIZ + 'Data/Audio/Clima/%s.wav' % n)
    t.set_editor_property('destination_path', DIR_SOM)
    t.set_editor_property('destination_name', dest)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', True)
    tarefas.append(t)
AT.import_asset_tasks(tarefas)
for n in ('SW_Trovao_Original', 'SW_Trovao_Perto', 'SW_Trovao_Distante'):
    s = EAL.load_asset(DIR_SOM + '/' + n)
    if isinstance(s, unreal.SoundWave):
        r['sons'][n] = round(s.get_editor_property('duration'), 2)
    else:
        r['erros'].append('som não importado: ' + n)

if not EAL.does_asset_exist(MAT):
    m = AT.create_asset('M_EZ_Raio', '/Game/EclipseZero/Clima', unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    cor = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 0)
    cor.set_editor_property('parameter_name', 'Cor')
    cor.set_editor_property('default_value', unreal.LinearColor(0.78, 0.84, 1.0, 1.0))
    bri = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 200)
    bri.set_editor_property('parameter_name', 'Brilho')
    bri.set_editor_property('default_value', 60.0)
    mult = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 100)
    MEL.connect_material_expressions(cor, '', mult, 'A')
    MEL.connect_material_expressions(bri, '', mult, 'B')
    MEL.connect_material_property(mult, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    r['material_criado'] = True
r['material'] = EAL.does_asset_exist(MAT)
print('RECURSOS_RAIO ' + json.dumps(r, ensure_ascii=False))
