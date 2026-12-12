"""Foto de um PODER DO KAEL em ação (PIE, com a HUD). O 'Shot' pedido de dentro de um tique do Slate cai no viewport
do editor, então o jeito é câmera lenta: este script liga 'slomo' e ativa o poder; depois foto_tela.py tira a foto
com calma (com slomo 0,1 a onda da Lâmina fica ~7 s reais na tela) e 'fim' volta a velocidade normal.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_poder.py <1-4> [slomo=0.1]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_tela.py
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_poder.py fim
Imprime FOTO_PODER {json}."""
import json
import sys

import unreal

a = sys.argv[1:]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
r = {}
if a and a[0] == 'fim':
    unreal.SystemLibrary.execute_console_command(w, 'slomo 1', pc)
    r['slomo'] = 1.0
else:
    indice = int(a[0]) - 1 if a else 0
    lento = float(a[1]) if len(a) > 1 else 0.1
    unreal.SystemLibrary.execute_console_command(w, 'slomo %g' % lento, pc)
    h = unreal.GameplayStatics.get_player_pawn(w, 0)
    r = {'poder': indice + 1, 'slomo': lento, 'ativou': h.get_abilities().try_activate(indice)}
print('FOTO_PODER ' + json.dumps(r))
