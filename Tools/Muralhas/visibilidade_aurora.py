"""Mostra/esconde no PIE as muralhas do kit em Aurora (tag EZ_Muralha_Aurora), para medir o custo:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Muralhas/visibilidade_aurora.py sim|nao
Só muda o PIE (nada é salvo). Imprime VIS_AURORA {json}."""
import json
import sys

import unreal

ver = (sys.argv[1] if len(sys.argv) > 1 else 'sim') == 'sim'
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
n = 0
if w:
    for x in unreal.GameplayStatics.get_all_actors_with_tag(w, 'EZ_Muralha_Aurora'):
        x.set_actor_hidden_in_game(not ver)
        n += 1
print('VIS_AURORA ' + json.dumps({'visivel': ver, 'atores': n, 'pie': bool(w)}))
