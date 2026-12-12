"""Teleporta o herói do PIE para uma região do mundo expandido (roda no editor com o PIE em L_Eclipse_Mundo_8k):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/teleporte8k.py <regiao> [dx_m dy_m]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/teleporte8k.py pousar
1º passo: põe o herói parado (modo voo, sem gravidade) acima do chão esperado da região, para o World Partition
carregar as células sem ele cair pelo terreno ainda ausente. 'pousar' (depois de alguns segundos): traço vertical no
mundo do jogo, herói 1 m acima do chão e volta a andar. Imprime TELEPORTE8K {json}.
"""
import json
import sys

import unreal

L = json.load(open('C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Mundo8k/layout.json', encoding='utf-8'))
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0)
mov = heroi.get_movement_component()
if sys.argv[1] == 'pousar':
    p = heroi.get_actor_location()
    hit = unreal.SystemLibrary.line_trace_single(mundo, unreal.Vector(p.x, p.y, 100000), unreal.Vector(p.x, p.y, -10000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, False, [heroi], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    ok = bool(t and t[0])
    if ok:
        heroi.set_actor_location(unreal.Vector(p.x, p.y, t[4].z + 120), False, True)
    mov.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
    print('TELEPORTE8K ' + json.dumps({'pousou': ok, 'chao_m': round(t[4].z / 100, 1) if ok else None}))
    raise SystemExit
reg = sys.argv[1]
dx = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
dy = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
A = L['regioes'][reg]
pos = unreal.Vector((A['centro'][0] + dx) * 100, (A['centro'][1] + dy) * 100, (A['altura_m'] + 30) * 100)
heroi.set_actor_location(pos, False, True)
mov.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
mov.set_editor_property('velocity', unreal.Vector(0, 0, 0))
print('TELEPORTE8K ' + json.dumps({'regiao': reg, 'pos_m': [round(pos.x / 100), round(pos.y / 100), round(pos.z / 100)]}))
