"""Fotos do mundo expandido DENTRO do jogo (PIE rodando em L_Eclipse_Mundo_8k): água, grooms e streaming do
World Partition só aparecem de verdade no mundo do jogo.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/foto_jogo8k.py <prefixo> [vistas...]
Vistas: 'jogador' (atrás e acima do herói), 'alto' (300 m acima do herói, olhando para a frente e para baixo) e
'<regiao>' (câmera a 260 m da região). Arquivos: Docs/Evidencias/Mundo8k/<prefixo>_<vista>.png.
Imprime FOTOJOGO8K {json}.
"""
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
L = json.load(open(RAIZ + 'Data/Mundo8k/layout.json', encoding='utf-8'))
prefixo = sys.argv[1]
vistas = sys.argv[2:] or ['jogador', 'alto']
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {'arquivos': []}
if not mundo:
    print('FOTOJOGO8K ' + json.dumps({'erro': 'PIE parado'}))
    raise SystemExit
heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0)
SAIDA = RAIZ + 'Docs/Evidencias/Mundo8k'
os.makedirs(SAIDA, exist_ok=True)
# a câmera 'Teste_Camera' fica no nível (posta pelo editor: inicio_mundo8k.py) e o PIE a duplica
cam = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.SceneCapture2D)
            if a.get_actor_label() == 'Teste_Camera'), None)
if not cam:
    print('FOTOJOGO8K ' + json.dumps({'erro': 'Teste_Camera ausente no nível (rode inicio_mundo8k.py com o PIE parado)'}))
    raise SystemExit
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
sc.set_editor_property('fov_angle', 75.0)
hp = heroi.get_actor_location()
r['heroi_m'] = [round(hp.x / 100, 1), round(hp.y / 100, 1), round(hp.z / 100, 1)]
for v in vistas:
    if v == 'jogador':
        fw = heroi.get_actor_forward_vector()
        pos = hp - fw * 700 + unreal.Vector(0, 0, 350)
        alvo = hp + fw * 2000
    elif v == 'alto':
        pos = hp + unreal.Vector(-30000, 0, 30000)
        alvo = hp + unreal.Vector(40000, 0, -5000)
    elif v in L['regioes']:
        A = L['regioes'][v]
        alvo = unreal.Vector(A['centro'][0] * 100, A['centro'][1] * 100, A['altura_m'] * 100)
        pos = alvo + unreal.Vector(0, 26000 + A['tam'][1] * 50, 12000)
    else:
        continue
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    sc.capture_scene()
    unreal.RenderingLibrary.export_render_target(mundo, rt, SAIDA, '%s_%s.png' % (prefixo, v))
    r['arquivos'].append('%s_%s.png' % (prefixo, v))
print('FOTOJOGO8K ' + json.dumps(r, ensure_ascii=False))
