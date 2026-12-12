"""Cores do chão do M_Terreno_Floresta (o lerp musgo × solo do povoar_regiao.py) mais VERDES para a grama parecer
contínua (as frestas entre os tufos viram grama baixa, não terra). Editor, PIE parado:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/cor_terreno.py [original]
Original: musgo (0.055, 0.09, 0.03), solo (0.11, 0.08, 0.045). Novo: musgo (0.065, 0.118, 0.035), solo (0.092, 0.088, 0.045).
Imprime COR_TERRENO {json}."""
import json
import sys

import unreal

MEL = unreal.MaterialEditingLibrary
m = unreal.EditorAssetLibrary.load_asset('/Game/EclipseZero/Materials/M_Terreno_Floresta')
orig = 'original' in sys.argv[1:]
MUSGO_O, SOLO_O = (0.055, 0.09, 0.03), (0.11, 0.08, 0.045)
MUSGO_N, SOLO_N = (0.065, 0.118, 0.035), (0.092, 0.088, 0.045)
r = {'mudados': []}
for e in MEL.get_material_expressions(m):
    if type(e).__name__ != 'MaterialExpressionConstant3Vector':
        continue
    c = e.get_editor_property('constant')
    v = (round(c.r, 3), round(c.g, 3), round(c.b, 3))
    for velho, novo, nome in ((MUSGO_N if orig else MUSGO_O, MUSGO_O if orig else MUSGO_N, 'musgo'),
                              (SOLO_N if orig else SOLO_O, SOLO_O if orig else SOLO_N, 'solo')):
        if all(abs(a - b) < 0.002 for a, b in zip(v, velho)):
            e.set_editor_property('constant', unreal.LinearColor(novo[0], novo[1], novo[2], 1.0))
            r['mudados'].append(nome)
MEL.recompile_material(m)
unreal.EditorAssetLibrary.save_loaded_asset(m, False)
print('COR_TERRENO ' + json.dumps(r))
