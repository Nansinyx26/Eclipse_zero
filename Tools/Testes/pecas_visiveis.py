"""Mostra/esconde no PIE as peças da Metrópole (tag EZ_Pecas_Metropole), para medir o custo delas:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/pecas_visiveis.py <sim|nao>
Só muda o mundo do PIE (o mapa salvo não muda). Imprime PECAS_VISIVEIS {json}."""
import json
import sys

import unreal

ver = (sys.argv[1] if len(sys.argv) > 1 else 'sim') == 'sim'
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
n = 0
for a in unreal.GameplayStatics.get_all_actors_with_tag(w, 'EZ_Pecas_Metropole'):
    a.set_actor_hidden_in_game(not ver)
    n += 1
print('PECAS_VISIVEIS ' + json.dumps({'visiveis': ver, 'atores': n}))
