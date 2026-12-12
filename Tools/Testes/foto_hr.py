import unreal
m = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(m, 'HighResShot 1920x1080')
print('FOTO_HR pedida')
