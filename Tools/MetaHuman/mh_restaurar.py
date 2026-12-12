"""Restaura um MetaHuman a partir de um backup, guardando o atual como outro backup (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_restaurar.py <asset> <sufixo do backup a restaurar> <sufixo para guardar o atual>
Ex.: .../MHC_Kael_Veyron Mateo Kelvin  ->  MHC_Kael_Veyron vira _Kelvin; _Mateo volta a ser MHC_Kael_Veyron.
Imprime MH_RESTAURAR {json}.
"""
import json
import sys

import unreal

alvo, de, para = sys.argv[1], sys.argv[2], sys.argv[3]
EAL = unreal.EditorAssetLibrary
r = {}
origem = '%s_%s' % (alvo, de)
guardar = '%s_%s' % (alvo, para)
if not EAL.does_asset_exist(origem):
    r['erro'] = 'backup não existe: ' + origem
else:
    if EAL.does_asset_exist(alvo):
        if not EAL.does_asset_exist(guardar):
            r['guardado'] = guardar if EAL.duplicate_asset(alvo, guardar) else 'falhou'
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        r['apagado'] = EAL.delete_asset(alvo)
    c = EAL.duplicate_asset(origem, alvo)
    r['restaurado'] = bool(c)
    if c:
        EAL.save_loaded_asset(c, False)
        s = c.skin_settings.skin
        r['pele'] = {'textura': s.face_texture_index, 'u': round(s.u, 2), 'v': round(s.v, 2)}
print('MH_RESTAURAR ' + json.dumps(r, ensure_ascii=False))
