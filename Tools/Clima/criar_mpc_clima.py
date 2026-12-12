"""Cria /Game/EclipseZero/Clima/MPC_Weather (parâmetros do clima lidos pelos materiais; UEZWeatherSubsystem escreve).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Clima/criar_mpc_clima.py
Imprime MPC_CLIMA {json}."""
import json, unreal
EAL = unreal.EditorAssetLibrary
P = '/Game/EclipseZero/Clima/MPC_Weather'
NOMES = ['RainIntensity', 'Wetness', 'PuddleAmount', 'SnowAmount', 'WindIntensity', 'DustIntensity', 'FogIntensity', 'CloudCoverage']
if EAL.does_asset_exist(P):
    m = EAL.load_asset(P)
else:
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('MPC_Weather', '/Game/EclipseZero/Clima', unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
existentes = [str(p.get_editor_property('parameter_name')) for p in m.get_editor_property('scalar_parameters')]
lista = list(m.get_editor_property('scalar_parameters'))
for n in NOMES:
    if n not in existentes:
        p = unreal.CollectionScalarParameter()
        p.set_editor_property('parameter_name', n)
        p.set_editor_property('default_value', 1.0 if n == 'WindIntensity' else 0.0)
        lista.append(p)
m.set_editor_property('scalar_parameters', lista)
EAL.save_loaded_asset(m, False)
print('MPC_CLIMA ' + json.dumps({'asset': P, 'parametros': [str(p.get_editor_property('parameter_name')) for p in m.get_editor_property('scalar_parameters')]}))
