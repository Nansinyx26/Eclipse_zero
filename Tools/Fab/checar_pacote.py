"""Confere (só leitura) se a pasta de um pacote está no registro de assets e se os assets carregam.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Fab/checar_pacote.py /Game/Advanced_Auto_Material
Imprime CHECAR_PACOTE {json}.
"""
import json
import sys

import unreal

pasta = sys.argv[1] if len(sys.argv) > 1 else '/Game/Advanced_Auto_Material'
EAL = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
r = {'pasta': pasta}
r['registro_carregando'] = bool(ar.is_loading_assets())
lista = EAL.list_assets(pasta, recursive=True, include_folder=False)
r['no_registro'] = len(lista)
r['exemplos'] = [str(x) for x in lista[:6]]
dados = ar.get_assets_by_path(pasta, recursive=True)
r['assetdata'] = len(dados)
r['classes'] = {}
for d in dados:
    c = str(d.asset_class_path.asset_name)
    r['classes'][c] = r['classes'].get(c, 0) + 1
teste = [str(d.package_name) for d in dados if str(d.asset_class_path.asset_name) in ('Material', 'MaterialInstanceConstant')][:3]
r['carga'] = {}
for p in teste:
    a = EAL.load_asset(p)
    r['carga'][p] = a.get_class().get_name() if a else None
print('CHECAR_PACOTE ' + json.dumps(r, ensure_ascii=True))
