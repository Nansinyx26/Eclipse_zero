"""Atualiza Docs/Inventario/importados.json a partir do que está de fato no projeto (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Inventario/registrar_importados.py
Para cada malha em /Game/EclipseZero, lê o arquivo de origem gravado na importação; se vier do jogo original,
registra "caminho no original → asset na Unreal". Entradas já existentes (com as pendências) são mantidas.
Depois: python Tools/Inventario/gerar_manifest.py
"""
import datetime
import json

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/'
REG = RAIZ + 'Docs/Inventario/importados.json'
ar = unreal.AssetRegistryHelpers.get_asset_registry()

with open(REG, encoding='utf-8') as f:
    reg = json.load(f)
imp = reg['importados']
novos = 0
hoje = datetime.date.today().isoformat()
for dado in ar.get_assets_by_path('/Game/EclipseZero', recursive=True):
    classe = str(dado.asset_class_path.asset_name)
    if classe not in ('StaticMesh', 'SkeletalMesh'):
        continue
    a = dado.get_asset()
    dados = a.get_editor_property('asset_import_data') if a else None
    if not dados:
        continue
    for arquivo in dados.extract_filenames():
        arquivo = arquivo.replace('\\', '/')
        if not arquivo.lower().startswith(ORIGEM.lower()):
            continue
        rel = arquivo[len(ORIGEM):]
        if rel not in imp:
            imp[rel] = {'unreal': str(dado.package_name), 'data': hoje, 'problema': ''}
            if '/npcs/meshy/' in rel or rel.startswith('assets/modelos/'):
                imp[rel]['problema'] = 'sem esqueleto: precisa de rigging'
            novos += 1
reg['importados'] = dict(sorted(imp.items()))
with open(REG, 'w', encoding='utf-8') as f:
    json.dump(reg, f, ensure_ascii=False, indent=1)
print('REGISTRO_IMPORTADOS', json.dumps({'total': len(imp), 'novos': novos}))
