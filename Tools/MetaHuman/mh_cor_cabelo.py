"""Cor dos pelos de um MetaHuman montado (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_cor_cabelo.py <pasta Grooms> <melanina> <vermelhidão> [pasta Face/Materials]
Ajusta melanina e vermelhidão nos materiais (MI_WI_*) dos grooms montados: strands, cards e helmet (LODs de longe).
Com a pasta Face/Materials, também ajusta a pele do rosto: a montagem "assa" a cor dos pelos no couro cabeludo e na
sombra da barba pelos parâmetros <Slot>Melanin / <Slot>Redness (Hair, Beard, Mustache, Eyebrows) — sem isso o couro
cabeludo fica com a cor padrão (loira). O guarda-roupa do Creator não devolve os parâmetros de instância por Python
(get_instance_parameters vazio), então a cor vai direto nos materiais gerados pela montagem.
Kael (referência 2026-11-22): castanho muito escuro -> melanina 0,92, vermelhidão 0,18.
Imprime MH_COR {json}.
"""
import json
import sys

import unreal

pasta, melanina, vermelho = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
pasta_rosto = sys.argv[4] if len(sys.argv) > 4 else None
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
r = {'materiais': {}, 'parametros': set()}
SLOTS = ('hair', 'beard', 'mustache', 'eyebrows')


def ajustar(caminho, rosto):
    nome = caminho.split('/')[-1].split('.')[0]
    mi = EAL.load_asset(caminho)
    if not isinstance(mi, unreal.MaterialInstanceConstant):
        return
    nomes = [str(n) for n in MEL.get_scalar_parameter_names(mi)]
    mudou = []
    for p in nomes:
        pl = p.lower()
        melan = pl in ('hairmelanin', 'melanin') or (rosto and pl in [s + 'melanin' for s in SLOTS])
        verm = pl in ('hairredness', 'redness') or (rosto and pl in [s + 'redness' for s in SLOTS])
        if melan:
            MEL.set_material_instance_scalar_parameter_value(mi, p, melanina)
            mudou.append(p)
        elif verm:
            MEL.set_material_instance_scalar_parameter_value(mi, p, vermelho)
            mudou.append(p)
    r['parametros'].update(n for n in nomes if 'melan' in n.lower() or 'red' in n.lower() or 'dye' in n.lower())
    if mudou:
        MEL.update_material_instance(mi)
        EAL.save_loaded_asset(mi, False)
    r['materiais'][nome] = mudou


for caminho in EAL.list_assets(pasta, recursive=False):
    if caminho.split('/')[-1].startswith('MI_WI_'):
        ajustar(caminho, False)
if pasta_rosto:
    for caminho in EAL.list_assets(pasta_rosto, recursive=False):
        if 'skin' in caminho.split('/')[-1].lower():
            ajustar(caminho, True)
r['parametros'] = sorted(r['parametros'])
print('MH_COR ' + json.dumps(r, ensure_ascii=False))
