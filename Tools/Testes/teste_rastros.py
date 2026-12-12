"""Teste isolado dos rastros/borrões em volta do personagem e da arma (PIE rodando).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_rastros.py <variante>
Variantes (uma CVar por vez, o resto no padrão do projeto):
  base       TSR (r.AntiAliasingMethod 4) + motion blur 4 (como o jogo estava)
  semblur    r.MotionBlurQuality 0
  taa        r.AntiAliasingMethod 2
  semtemporal r.AntiAliasingMethod 0
  fps        só mede
Liga a corrida em círculo com golpes (callback por quadro) e pede 'Shot' (quadro real do viewport, com histórico).
Imprime RASTROS {json}.
"""
import builtins
import json
import math
import sys

import unreal

v = sys.argv[1]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
cmd = lambda c: unreal.SystemLibrary.execute_console_command(w, c)
PADRAO = {'r.AntiAliasingMethod': 4, 'r.MotionBlurQuality': 4}
VAR = {'base': {}, 'semblur': {'r.MotionBlurQuality': 0}, 'taa': {'r.AntiAliasingMethod': 2},
       'semtemporal': {'r.AntiAliasingMethod': 0}, 'fps': {}}
for k, val in dict(PADRAO, **VAR[v]).items():
    cmd('%s %s' % (k, val))
h.set_camera_mode(unreal.EZCameraMode.THIRD_PERSON)
antigo = getattr(builtins, '_ez_rastro', None)
if antigo:
    unreal.unregister_slate_post_tick_callback(antigo)
estado = {'t': 0.0, 'n': 0, 'dts': []}


def correr(dt):
    ww = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    hh = unreal.GameplayStatics.get_player_pawn(ww, 0) if ww else None
    if not hh:
        return
    estado['t'] += dt
    estado['n'] += 1
    estado['dts'].append(dt)
    a = estado['t'] * 1.2
    hh.add_movement_input(unreal.Vector(math.cos(a), math.sin(a), 0.0), 1.0, False)
    if estado['n'] % 45 == 0:
        hh.get_combat().input_light()
    if estado['t'] > 3.0 and not estado.get('foto'):
        estado['foto'] = True
        unreal.SystemLibrary.execute_console_command(ww, 'Shot')
    if estado['t'] > 3.6:
        unreal.unregister_slate_post_tick_callback(builtins._ez_rastro)
        builtins._ez_rastro = None
        d = estado['dts'][5:] or [1]
        unreal.log('RASTROS_FPS %s %.1f' % (v, len(d) / sum(d)))


builtins._ez_rastro = unreal.register_slate_post_tick_callback(correr)
print('RASTROS ' + json.dumps({'variante': v, 'cvars': dict(PADRAO, **VAR[v])}))
