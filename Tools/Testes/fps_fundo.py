"""Liga/desliga o limite de CPU do editor quando a janela não está em primeiro plano (só para testes no PIE; a
preferência original é guardada e restaurada).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/fps_fundo.py <livre|restaurar|estado>
Imprime FPS_FUNDO {json}.
"""
import builtins
import json
import sys

import unreal

acao = sys.argv[1] if len(sys.argv) > 1 else 'estado'
s = unreal.load_object(None, '/Script/UnrealEd.Default__EditorPerformanceSettings')
P = 'bThrottleCPUWhenNotForeground'   # o nome Python convertido não é aceito nesta classe
if acao == 'livre':
    if getattr(builtins, '_ez_fps_original', None) is None:
        builtins._ez_fps_original = s.get_editor_property(P)
    s.set_editor_property(P, False)
elif acao == 'restaurar':
    orig = getattr(builtins, '_ez_fps_original', None)
    s.set_editor_property(P, True if orig is None else orig)
    builtins._ez_fps_original = None
print('FPS_FUNDO ' + json.dumps({'limitar_em_segundo_plano': s.get_editor_property(P)}))
