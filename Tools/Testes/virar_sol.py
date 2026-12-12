"""Vira o herói do PIE de frente para o sol (fotos de frente sem contraluz; para costas, passe 180).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/virar_sol.py [graus_a_mais]
Imprime VIRAR_SOL {json}.
"""
import json
import sys

import unreal

extra = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
luzes = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.DirectionalLight)
# o sol é a luz direcional mais intensa (a lua também é direcional)
sol = max(luzes, key=lambda l: l.get_component_by_class(unreal.DirectionalLightComponent).get_editor_property('intensity'))
yaw = sol.get_actor_rotation().yaw + 180.0 + extra     # a luz aponta do sol para a cena: o herói olha o contrário
h.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=yaw), True)
unreal.GameplayStatics.get_player_controller(w, 0).set_control_rotation(unreal.Rotator(roll=0, pitch=-10, yaw=yaw))
print('VIRAR_SOL ' + json.dumps({'yaw': round(yaw, 1), 'sol_pitch': round(sol.get_actor_rotation().pitch, 1)}))
