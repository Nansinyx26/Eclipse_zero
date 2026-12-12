import sys, unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
acao = sys.argv[1] if len(sys.argv) > 1 else 'estado'
if acao == 'parar' and les.is_in_play_in_editor():
    les.editor_request_end_play()
elif acao == 'iniciar' and not les.is_in_play_in_editor():
    les.editor_play_simulate() if False else les.editor_request_begin_play()
print('PIE_ESTADO', les.is_in_play_in_editor())
if acao == 'estado' and les.is_in_play_in_editor():
    # tempo do mundo do PIE: se fica em 0 entre chamadas, o mundo não está avançando (editor MINIMIZADO não avança o PIE;
    # animações, tecido e fotos ficam congelados na pose de referência). Restaurar a janela do editor.
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    print('PIE_TEMPO', round(unreal.GameplayStatics.get_real_time_seconds(w), 2) if w else None)
