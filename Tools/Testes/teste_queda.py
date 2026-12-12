"""Testa a proteção contra cair do mapa (UEZFallGuardComponent do herói) no PIE.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_queda.py estado
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_queda.py teleporte <x_cm> <y_cm> <z_cm>
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_queda.py sob_chao        (põe 30 m abaixo do terreno)
'teleporte' move o herói SEM ajuda (como um save/porta faria); a proteção deve segurar até o chão carregar e pousar.
Imprime QUEDA {json}.
"""
import json
import sys

import unreal

a = sys.argv[1:]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
g = h.get_component_by_class(unreal.EZFallGuardComponent)
mov = h.get_component_by_class(unreal.CharacterMovementComponent)
r = {}
if a and a[0] == 'teleporte':
    h.set_actor_location(unreal.Vector(float(a[1]), float(a[2]), float(a[3])), False, True)
    r['acao'] = 'teleporte'
elif a and a[0] == 'sob_chao':
    p = h.get_actor_location()
    hit = unreal.SystemLibrary.line_trace_single(w, p + unreal.Vector(0, 0, 5000), p - unreal.Vector(0, 0, 50000),
                                                  unreal.TraceTypeQuery.ECC_VISIBILITY, False, [h],
                                                  unreal.DrawDebugTrace.NONE, True).to_tuple()
    z = hit[4].z if hit[0] else p.z
    h.set_actor_location(unreal.Vector(p.x + 300, p.y, z - 3000), False, True)
    mov.set_movement_mode(unreal.MovementMode.MOVE_FALLING)
    r['acao'] = 'sob_chao'
p = h.get_actor_location()
s = g.get_last_safe_location()
r.update({'pos_m': [round(p.x / 100, 1), round(p.y / 100, 1), round(p.z / 100, 1)],
          'modo': str(mov.movement_mode).split('.')[-1],
          'segurando': g.is_holding(), 'resgates': g.get_rescue_count(),
          'seguro_m': [round(s.x / 100, 1), round(s.y / 100, 1), round(s.z / 100, 1)]})
print('QUEDA ' + json.dumps(r))
