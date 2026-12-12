"""Exporta as miniaturas oficiais dos grooms do MetaHuman Creator Core Data para comparar estilos (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_miniaturas.py <tipo> <pasta saída> <groom> ...
Ex.: Hair Saved/Miniaturas Hair_S_Messy Hair_M_BobMessy  ->  Saved/Miniaturas/Hair_S_Messy.png ...
Imprime MH_MINIATURAS {json}.
"""
import json
import os
import sys

import unreal

tipo, saida, nomes = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3:]
os.makedirs(saida, exist_ok=True)
EAL = unreal.EditorAssetLibrary
pasta = '/MetaHumanCharacter/Optional/Grooms/Thumbnails/' + tipo
todas = {p.split('/')[-1].split('.')[0].lower(): p for p in EAL.list_assets(pasta, recursive=True)}
r = {'ok': [], 'faltando': []}
for n in nomes:
    p = todas.get(n.lower() + '_thumb')
    obj = EAL.load_asset(p) if p else None
    if not obj:   # com o PIE aberto a EditorAssetLibrary não lista: tenta o caminho padrão das miniaturas
        obj = unreal.load_object(None, '%s/%s_Thumb.%s_Thumb' % (pasta, n, n))
    if not obj:
        r['faltando'].append(n)
        continue
    t = unreal.AssetExportTask()
    t.object = obj
    t.filename = os.path.join(saida, n + '.png')
    t.automated = True
    t.prompt = False
    t.replace_identical = True
    if unreal.Exporter.run_asset_export_task(t):
        r['ok'].append(t.filename)
print('MH_MINIATURAS ' + json.dumps(r))
