"""Estado de idle/arma do herói no PIE: python -I ... estado_idle.py [golpe <id>]
Estados: 0 exploração, 1 variação exploração, 2 combate, 3 variação combate, 4 guardando, 5 movimento/ação.
Imprime IDLE {json} (inclui o inimigo vivo mais perto)."""
import json, sys, unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
if sys.argv[1:2] == ['golpe']:
    c = h.get_combat()
    c.input_heavy_pressed() if (sys.argv[2:3] == ['pesado']) else c.input_light()
    if sys.argv[2:3] == ['pesado']:
        c.input_heavy_released()
p = h.get_actor_location()
ds = [round((e.get_actor_location() - p).length() / 100, 1) for e in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.EZEnemyCharacter)]
print('IDLE ' + json.dumps({'t': round(unreal.GameplayStatics.get_time_seconds(w), 1), 'estado': h.get_idle_state(),
      'anim': h.get_current_anim_name(), 'arma_na_mao': h.is_weapon_drawn(), 'inimigo_mais_perto_m': min(ds) if ds else None}))
