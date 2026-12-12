"""Esconde o colo/peito do rosto do MetaHuman dentro da gola do corpo original (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_colo.py <rosto SkeletalMesh> [osso] [offset_cm] [faixa_cm] [resta]
Grava o morph 'EZ_esconder_colo' (EZMetaHumanLibrary.bake_collapse_below_bone): vértices abaixo da junta (padrão
neck_01, a base do pescoço) + offset são recolhidos para o eixo do pescoço. Nada é apagado: o rig facial (DNA e
blend shapes) fica intacto. O herói liga o morph em SetupMetaHumanHead. Remontar o MetaHuman apaga o morph: rodar de novo.
Imprime MH_COLO {json}.
"""
import json
import sys

import unreal

malha = sys.argv[1]
osso = sys.argv[2] if len(sys.argv) > 2 else 'neck_01'
offset = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
faixa = float(sys.argv[4]) if len(sys.argv) > 4 else 4.0
resta = float(sys.argv[5]) if len(sys.argv) > 5 else 0.3
m = unreal.EditorAssetLibrary.load_asset(malha)
n = unreal.EZMetaHumanLibrary.bake_collapse_below_bone(m, 'EZ_esconder_colo', osso, offset, faixa, resta)
unreal.EditorAssetLibrary.save_loaded_asset(m, False)
print('MH_COLO ' + json.dumps({'malha': malha, 'osso': osso, 'offset_cm': offset, 'faixa_cm': faixa, 'resta': resta,
                               'vertices_lod0': n, 'morphs': [t.get_name() for t in m.morph_targets][-3:]}))
