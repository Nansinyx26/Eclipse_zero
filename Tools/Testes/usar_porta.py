"""Usa uma porta (AEZDoor) pelo rótulo no PIE: leva o herói ao destino como o jogo faz (TravelNow).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/usar_porta.py <rotulo_da_porta> [ir_ate]
'ir_ate' primeiro põe o herói ao lado da porta. Imprime PORTA {json}."""
import json, sys, unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
rot = sys.argv[1]
d = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.EZDoor) if a.get_actor_label() == rot), None)
r = {'porta': rot, 'achou': bool(d)}
if d:
    if 'ir_ate' in sys.argv[2:]:
        p = d.get_actor_location()
        h.set_actor_location(unreal.Vector(p.x + 250, p.y, p.z + 120), False, True)
        r['foi_ate'] = [round(p.x / 100), round(p.y / 100), round(p.z / 100)]
    else:
        d.travel_now(h)
        t = h.get_actor_location()
        r['destino_m'] = [round(t.x / 100), round(t.y / 100), round(t.z / 100)]
print('PORTA ' + json.dumps(r))
