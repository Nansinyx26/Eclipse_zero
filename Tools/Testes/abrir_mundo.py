import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()
    print('MAPA parando PIE')
else:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not w.get_path_name().startswith('/Game/EclipseZero/Maps/L_Eclipse_Mundo'):
        les.load_level('/Game/EclipseZero/Maps/L_Eclipse_Mundo')
    print('MAPA', unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
