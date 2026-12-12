"""Cria /Game/EclipseZero/Mundo/Vegetacao/DA_VentoDinamico (UDynamicWindData: liga as malhas instanciadas com
esqueleto ao provedor de transformação do plugin Dynamic Wind). Imprime VENTO_DA {json}."""
import json, unreal
CAM, NOME = '/Game/EclipseZero/Mundo/Vegetacao', 'DA_VentoDinamico'
EAL = unreal.EditorAssetLibrary
r = {}
if EAL.does_asset_exist('%s/%s' % (CAM, NOME)):
    r['existia'] = True
else:
    fab = unreal.DynamicWindDataFactory() if hasattr(unreal, 'DynamicWindDataFactory') else None
    a = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NOME, CAM, unreal.DynamicWindData, fab)
    r['criado'] = bool(a)
    if a:
        EAL.save_loaded_asset(a)
a = unreal.load_object(None, '%s/%s.%s' % (CAM, NOME, NOME))
r['classe'] = a.get_class().get_name() if a else None
print('VENTO_DA ' + json.dumps(r))
