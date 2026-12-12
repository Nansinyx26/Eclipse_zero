"""Mostra/esconde no PIE os atores da área de comparação (tag EZ_TesteAAA_Muralha), para medir o custo do kit:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Muralhas/visibilidade_area.py sim|nao [kit|atual|tudo]
Imprime VIS_AREA {json}."""
import json
import sys

import unreal

a = sys.argv[1:]
ver = (a[0] if a else 'sim') == 'sim'
quais = a[1] if len(a) > 1 else 'tudo'
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
n = 0
for x in unreal.GameplayStatics.get_all_actors_with_tag(w, 'EZ_TesteAAA_Muralha'):
    atual = 'Atual' in x.get_actor_label()
    if quais == 'tudo' or (quais == 'atual') == atual:
        x.set_actor_hidden_in_game(not ver)
        n += 1
print('VIS_AREA ' + json.dumps({'visivel': ver, 'quais': quais, 'atores': n}))
