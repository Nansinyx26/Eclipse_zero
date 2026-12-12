"""Teste de COLISÃO das escadas e plataformas da demo de peças (PIE na L_Demo_Pisos): solta o herói de 1 m acima de
cada ponto e, depois que assenta, mede a altura dos pés:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/colisao_escada.py soltar <x_cm> <y_cm> <z_cm>
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/colisao_escada.py medir
Imprime COLISAO {json} com a altura dos pés (cm) = base da cápsula."""
import json
import sys

import unreal

a = sys.argv[1:]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
cap = h.get_component_by_class(unreal.CapsuleComponent)
mov = h.get_component_by_class(unreal.CharacterMovementComponent)
meia = cap.get_scaled_capsule_half_height()
r = {}
if a[0] == 'soltar':
    x, y, z = float(a[1]), float(a[2]), float(a[3])
    mov.set_movement_mode(unreal.MovementMode.MOVE_FALLING)
    h.set_actor_location(unreal.Vector(x, y, z + 100 + meia), False, True)
    r['soltou_em'] = [x, y, z + 100]
else:
    p = h.get_actor_location()
    r = {'pes_cm': round(p.z - meia, 1), 'xy_cm': [round(p.x), round(p.y)], 'modo': str(mov.get_editor_property('movement_mode')).split('.')[-1].split(':')[0]}
print('COLISAO ' + json.dumps(r))
