"""Ajusta o Dynamic Wind no PIE pelas cvars do plugin (teste): python -I ... vento.py <amplitude|-1> [velocidade|-1]
-1 volta ao valor dos parâmetros. Imprime VENTO {json} com a amplitude misturada do subsistema."""
import json, sys, unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
amp = sys.argv[1] if len(sys.argv) > 1 else '-1'
vel = sys.argv[2] if len(sys.argv) > 2 else '-1'
unreal.SystemLibrary.execute_console_command(w, 'DynamicWind.OverrideAmplitude %s' % amp)
unreal.SystemLibrary.execute_console_command(w, 'DynamicWind.OverrideSpeed %s' % vel)
sub = next((o for o in unreal.ObjectIterator(unreal.DynamicWindSubsystem) if o.get_world() == w), None)
print('VENTO ' + json.dumps({'amplitude': amp, 'velocidade': vel, 'subsistema': bool(sub),
                             'amplitude_misturada': sub.get_blended_wind_amplitude() if sub else None}))
