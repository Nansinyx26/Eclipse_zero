"""Hora do mundo no PIE (EZWorldClockSubsystem: um dia = 10 min reais, como no original). Para fotos de teste.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/hora.py <hora 0-24> [parar|andar]
'parar' congela o relógio (TimeScale 0) só nesta sessão de PIE; 'andar' volta a 1. Imprime HORA {json}.
"""
import json
import sys

import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if not w:
    print('HORA ' + json.dumps({'erro': 'PIE parado'}))
    raise SystemExit
# (o Python da 5.8 não expõe GetWorldSubsystem: procura a instância cujo mundo é o do PIE)
rel = next(o for o in unreal.ObjectIterator(unreal.EZWorldClockSubsystem) if o.get_world() == w)
rel.set_hour(float(sys.argv[1]))
if len(sys.argv) > 2:
    rel.set_editor_property('time_scale', 0.0 if sys.argv[2] == 'parar' else 1.0)
print('HORA ' + json.dumps({'hora': round(rel.get_hour(), 2), 'escala': rel.get_editor_property('time_scale')}))
