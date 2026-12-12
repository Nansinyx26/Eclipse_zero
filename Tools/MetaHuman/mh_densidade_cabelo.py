"""Cabelo mais cheio num groom montado (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_densidade_cabelo.py <groom> <espessura_cm> <raiz> <ponta>
Engrossa os fios (HairWidth) e a raiz (HairRootScale), o que cobre o couro cabeludo aparente na risca/topo sem trocar o
corte. Kael (Hair_M_BobMessy): 0,0083 → 0,0115 cm, raiz 1,0 → 1,6. Remontar o MetaHuman desfaz: rodar de novo.
Imprime MH_DENSIDADE {json}.
"""
import json
import sys

import unreal

caminho, largura, raiz, ponta = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
EAL = unreal.EditorAssetLibrary
g = EAL.load_asset(caminho)
rs = list(g.get_editor_property('hair_groups_rendering'))
antes = []
for r in rs:
    gs = r.get_editor_property('geometry_settings')
    antes.append([round(gs.get_editor_property('hair_width'), 4), gs.get_editor_property('hair_root_scale')])
    gs.set_editor_property('hair_width_override', True)
    gs.set_editor_property('hair_width', largura)
    gs.set_editor_property('hair_root_scale', raiz)
    gs.set_editor_property('hair_tip_scale', ponta)
    r.set_editor_property('geometry_settings', gs)
g.set_editor_property('hair_groups_rendering', rs)
EAL.save_loaded_asset(g, False)
depois = [[round(r.get_editor_property('geometry_settings').get_editor_property('hair_width'), 4),
           r.get_editor_property('geometry_settings').get_editor_property('hair_root_scale')]
          for r in g.get_editor_property('hair_groups_rendering')]
print('MH_DENSIDADE ' + json.dumps({'groom': caminho, 'antes': antes, 'depois': depois}))
