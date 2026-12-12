"""Tinge os pelos de um MetaHuman montado com uma cor (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_tingir_pelos.py <pasta Grooms> <#RRGGBB> <melanina> [slots]
Ajusta, nos materiais MI_WI_* montados (strands, cards, helmet), o vetor hairDye (multiplica a cor da fibra) e a
melanina base (melanina baixa = fibra clara, a tintura aparece). slots: lista separada por vírgula entre
hair,beard,mustache,eyebrows (padrão: todos). O parâmetro hairDye é do material comum MI_Hair do MetaHuman.
Kael 2026-12-04: azul-marinho #0B1E5B. Imprime MH_TINGIR {json}.
"""
import json
import sys

import unreal

pasta, cor, melanina = sys.argv[1], sys.argv[2].lstrip('#'), float(sys.argv[3])
slots = (sys.argv[4] if len(sys.argv) > 4 else 'hair,beard,mustache,eyebrows').split(',')
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary


def linear(h):
    def c(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return unreal.LinearColor(c(int(h[0:2], 16)), c(int(h[2:4], 16)), c(int(h[4:6], 16)), 1.0)


tinta = linear(cor)
r = {'cor': '#' + cor, 'linear': [round(tinta.r, 4), round(tinta.g, 4), round(tinta.b, 4)], 'materiais': {}}
for caminho in EAL.list_assets(pasta, recursive=False):
    nome = caminho.split('/')[-1].split('.')[0]
    if not nome.startswith('MI_WI_') or not any(nome.lower().startswith('mi_wi_' + s) for s in slots):
        continue
    m = EAL.load_asset(caminho)
    if not isinstance(m, unreal.MaterialInstanceConstant):
        continue
    vetores = [str(x) for x in MEL.get_vector_parameter_names(m)]
    escalares = [str(x) for x in MEL.get_scalar_parameter_names(m)]
    feito = []
    if 'hairDye' in vetores:
        feito.append(MEL.set_material_instance_vector_parameter_value(m, 'hairDye', tinta))
    if 'hairMelanin' in escalares:
        feito.append(MEL.set_material_instance_scalar_parameter_value(m, 'hairMelanin', melanina))
    if 'hairRedness' in escalares:
        feito.append(MEL.set_material_instance_scalar_parameter_value(m, 'hairRedness', 0.0))
    MEL.update_material_instance(m)
    EAL.save_loaded_asset(m, False)
    lido = MEL.get_material_instance_vector_parameter_value(m, 'hairDye') if 'hairDye' in vetores else None
    r['materiais'][nome] = {'dye_lido': [round(lido.r, 4), round(lido.g, 4), round(lido.b, 4)] if lido else None,
                            'melanina_lida': round(MEL.get_material_instance_scalar_parameter_value(m, 'hairMelanin'), 3)
                            if 'hairMelanin' in escalares else None}
print('MH_TINGIR ' + json.dumps(r, ensure_ascii=False))
