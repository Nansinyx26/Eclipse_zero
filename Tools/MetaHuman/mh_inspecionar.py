import unreal, json
EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
r = {'mapa': mundo.get_path_name()}
for nome, y in (('MH_Teste_Masculino', -150.0), ('MH_Teste_Feminino', 150.0)):
    bp = EAL.load_blueprint_class('/Game/EclipseZero/Characters/MetaHumans/Heroes/%s/BP_%s' % (nome, nome))
    if not bp:
        r[nome] = 'BP não carregou'
        continue
    for a in ATORES.get_all_level_actors():
        if a.get_actor_label() == 'Teste_' + nome:
            ATORES.destroy_actor(a)
    a = ATORES.spawn_actor_from_class(bp, unreal.Vector(400.0, y, 0.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0))
    a.set_actor_label('Teste_' + nome)
    comps = []
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        m = c.get_skeletal_mesh_asset()
        ab = c.get_editor_property('anim_class')
        comps.append({'comp': c.get_name(), 'malha': m.get_name() if m else None,
                      'esqueleto': m.get_editor_property('skeleton').get_path_name() if m else None,
                      'anim_bp': ab.get_name() if ab else None, 'modo': str(c.get_editor_property('animation_mode')),
                      'ossos': m.get_editor_property('skeleton').get_editor_property('bone_tree').__len__() if m and False else None,
                      'materiais': c.get_num_materials(), 'lods': unreal.SkeletalMeshEditorSubsystem.get_lod_count(m) if m and hasattr(unreal, 'SkeletalMeshEditorSubsystem') and hasattr(unreal.SkeletalMeshEditorSubsystem, 'get_lod_count') else None})
    r[nome] = {'classe': a.get_class().get_name(), 'componentes': comps,
               'todos': sorted(set(c.get_class().get_name() for c in a.get_components_by_class(unreal.ActorComponent)))}
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('MH_INSPECAO ' + json.dumps(r, ensure_ascii=False))
