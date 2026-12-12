"""Leva o herói do PIE a um ponto do mapa (cm) sem cair: a altura do chão vem do mundo do EDITOR (lá o World
Partition está todo carregado; no PIE a célula ainda não chegou) e o herói fica em modo voo até a célula carregar.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/ir_para.py <x_cm> <y_cm> [yaw] [pitch] [z=<cm do chão>]   (leva e segura)
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/ir_para.py soltar                       (volta a andar)
Imprime IR_PARA {json}.
"""
import json
import sys

import unreal

a = sys.argv[1:]
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = UES.get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
mov = h.get_component_by_class(unreal.CharacterMovementComponent)


def chao(mundo, x, y, ignorar):
    hit = unreal.SystemLibrary.line_trace_single(mundo, unreal.Vector(x, y, 300000), unreal.Vector(x, y, -300000),
                                                  unreal.TraceTypeQuery.ECC_VISIBILITY, False, ignorar,
                                                  unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return t[4].z if t and t[0] else None


if a and a[0] == 'soltar':
    p = h.get_actor_location()
    # procura o chão a partir de onde o herói está (caverna e interiores ficam abaixo do terreno)
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(p.x, p.y, p.z + 300), unreal.Vector(p.x, p.y, p.z - 20000),
                                                  unreal.TraceTypeQuery.ECC_VISIBILITY, False, [h], unreal.DrawDebugTrace.NONE, True)
    t_ = hit.to_tuple() if hit else None
    z = t_[4].z if t_ and t_[0] else None
    if z is not None:
        h.set_actor_location(unreal.Vector(p.x, p.y, z + 100), False, True)
    mov.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
    print('IR_PARA ' + json.dumps({'soltar': True, 'chao_pie_m': None if z is None else round(z / 100)}))
else:
    kz = [float(v[2:]) for v in a if v.startswith('z=')]
    a = [v for v in a if not v.startswith('z=')]
    x, y = float(a[0]), float(a[1])
    yaw = float(a[2]) if len(a) > 2 else 0.0
    pitch = float(a[3]) if len(a) > 3 else -8.0
    # z=<cm>: altura do chão dada (caverna da Metrópole, interiores); senão o chão do mundo do editor
    z = kz[0] if kz else chao(UES.get_editor_world(), x, y, [])
    mov.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
    mov.stop_movement_immediately()
    h.set_actor_location_and_rotation(unreal.Vector(x, y, (z or 0) + 110), unreal.Rotator(roll=0, pitch=0, yaw=yaw),
                                      False, True)
    unreal.GameplayStatics.get_player_controller(w, 0).set_control_rotation(unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
    print('IR_PARA ' + json.dumps({'pos_m': [round(x / 100), round(y / 100), None if z is None else round(z / 100)]}))
