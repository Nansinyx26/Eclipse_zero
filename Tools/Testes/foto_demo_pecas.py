"""Fotos dos trechos de rua com as PEÇAS (Tools/Pisos/criar_demo_pecas.py) no PIE da L_Demo_Pisos:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_demo_pecas.py <pasta> [sufixo]
Vistas por trecho (medieval em (20, 13) m, cyberpunk em (20, −22) m): rua (de ponta), canaleta (fim da canaleta com
bueiro/tampa), calcada (meio-fio e calçada), escada. Imprime FOTO_PECAS {json}."""
import json
import os
import sys

import unreal

a = sys.argv[1:]
pasta = a[0]
suf = a[1] if len(a) > 1 else ''
TRECHOS = {'medieval': (2000.0, 1300.0), 'cyberpunk': (2000.0, -2200.0)}
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D) if x.get_actor_label() == 'Teste_Camera')
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
os.makedirs(pasta, exist_ok=True)
fotos = []
for nome, (ox, oy) in TRECHOS.items():
    vistas = {'rua': ((ox - 650, oy - 250, 160), (ox + 300, oy + 50, 0)),
              'canaleta': ((ox + 380, oy - 330, 70), (ox + 545, oy - 194, 0)),
              'calcada': ((ox - 200, oy + 60, 60), (ox + 100, oy + 230, 10)),
              'escada': ((ox - 680, oy - 260, 110), (ox - 760, oy + 120, 30))}
    for v, (p, t) in vistas.items():
        pos, alvo = unreal.Vector(*p), unreal.Vector(*t)
        cam.set_actor_location(pos, False, True)
        cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
        sc.set_editor_property('fov_angle', 65.0)
        rt = unreal.RenderingLibrary.create_render_target2d(w, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        sc.set_editor_property('texture_target', rt)
        sc.capture_scene()
        unreal.RenderingLibrary.export_render_target(w, rt, pasta, '%s_%s%s.png' % (nome, v, suf))
        fotos.append('%s_%s' % (nome, v))
print('FOTO_PECAS ' + json.dumps({'fotos': fotos}))
