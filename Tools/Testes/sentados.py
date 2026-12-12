import unreal, json
m = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
out = []
for n in unreal.GameplayStatics.get_all_actors_of_class(m, unreal.EZNpcCharacter):
    if str(n.get_current_activity()) in ('sentar', 'dormir'):
        l = n.get_actor_location(); mesh = n.get_editor_property('mesh')
        ml = mesh.get_world_location(); o, e = n.get_actor_bounds(False)
        out.append({'nome': str(n.get_editor_property('npc_name')), 'at': str(n.get_current_activity()), 'anim': n.get_current_anim_name(),
                    'pos': [round(l.x), round(l.y), round(l.z)], 'malha': [round(ml.x), round(ml.y), round(ml.z)],
                    'visivel': mesh.is_visible(), 'oculto_ator': n.get_editor_property('hidden'),
                    'limites': [round(o.x), round(o.y), round(o.z), round(e.z)], 'giro': round(n.get_actor_rotation().yaw)})
print('SENTADOS ' + json.dumps(out, ensure_ascii=False))
