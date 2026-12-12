"""Vento do jogo no PIE: python -I ... vento_ez.py <intensidade> [velocidade] [direção°] [rajadas]
Usa o comando ez.Vento (UEZWindSubsystem). Imprime VENTO_EZ {json}."""
import json, sys, unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w, 'ez.Vento ' + ' '.join(sys.argv[1:]))
ez = next((o for o in unreal.ObjectIterator(unreal.EZWindSubsystem) if o.get_world() == w), None)
dw = next((o for o in unreal.ObjectIterator(unreal.DynamicWindSubsystem) if o.get_world() == w), None)
print('VENTO_EZ ' + json.dumps({'args': sys.argv[1:], 'ez': bool(ez), 'intensidade_atual': ez.get_current_intensity() if ez else None}))
