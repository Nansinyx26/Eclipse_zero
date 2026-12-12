"""Troca a base (preset) de um MetaHuman guardando o anterior como backup (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_trocar_base.py <caminho do asset> <Preset> <sufixo do backup>
Ex.: /Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron Kelvin Mateo
  -> copia o atual para MHC_Kael_Veyron_Mateo (backup) e recria MHC_Kael_Veyron como cópia do preset Kelvin
     (/MetaHumanCharacter/Optional/Presets/Kelvin). Depois: corpo/pele/olhos (MCP), guarda-roupa, preparar e montar.
Imprime MH_BASE {json}.
"""
import json
import sys

import unreal

alvo, preset, sufixo = sys.argv[1], sys.argv[2], sys.argv[3]
EAL = unreal.EditorAssetLibrary
r = {'alvo': alvo, 'preset': preset}
backup = '%s_%s' % (alvo, sufixo)
if EAL.does_asset_exist(alvo):
    if not EAL.does_asset_exist(backup):
        r['backup'] = backup if EAL.duplicate_asset(alvo, backup) else 'falhou'
    else:
        r['backup'] = backup + ' (já existia)'
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    r['apagado'] = EAL.delete_asset(alvo)
c = EAL.duplicate_asset('/MetaHumanCharacter/Optional/Presets/' + preset, alvo)
r['criado'] = bool(c)
if c:
    EAL.save_loaded_asset(c, False)
print('MH_BASE ' + json.dumps(r, ensure_ascii=False))
