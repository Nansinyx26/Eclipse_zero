"""Lê/muda o alcance de carga do World Partition do mapa aberto no editor (UEZWorldLibrary::ConfigureStreaming).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/streaming.py [alcance_m]
Com alcance: muda a partição principal e salva o mapa. Imprime STREAMING {json}."""
import json, sys, unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
novo = int(float(sys.argv[1]) * 100) if len(sys.argv) > 1 else 0
info = json.loads(unreal.EZWorldLibrary.configure_streaming(w, novo))
if novo:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
info['mapa'] = w.get_path_name().split('.')[-1]
print('STREAMING ' + json.dumps(info))
