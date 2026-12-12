"""Foto do PIE pela SceneCapture2D 'Teste_Camera' do mapa (não depende de qual viewport está ativo nem da janela):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_cena.py mirar <dist_m> <altura_m> <yaw_rel> [fov] [w] [h]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_cena.py salvar <arquivo.png>
'mirar' põe a câmera atrás/ao lado do herói (yaw relativo ao herói: 180 = atrás), olhando para frente do herói, e
captura; 'salvar' (chamada seguinte, um quadro depois — no mesmo quadro sai preto) exporta o PNG. Imprime FOTO_CENA.
"""
import builtins
import json
import math
import os
import sys

import unreal

a = sys.argv[1:]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D)
           if x.get_actor_label() == 'Teste_Camera')
sc = cam.get_editor_property('capture_component2d')
# imagem final (exposição + curva de tom): a cor HDR crua estoura em ambientes escuros com neon (caverna)
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
r = {}
if a[0] == 'mirar':
    dist, alt, yrel = float(a[1]) * 100, float(a[2]) * 100, float(a[3])
    fov = float(a[4]) if len(a) > 4 else 70.0
    W, H = (int(a[5]), int(a[6])) if len(a) > 6 else (1920, 1080)
    p = h.get_actor_location()
    yaw = h.get_actor_rotation().yaw + yrel
    pos = p + unreal.Vector(math.cos(math.radians(yaw)) * dist, math.sin(math.radians(yaw)) * dist, alt)
    alvo = p + h.get_actor_forward_vector() * 1500 + unreal.Vector(0, 0, alt * 0.4)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
    sc.set_editor_property('fov_angle', fov)
    rt = unreal.RenderingLibrary.create_render_target2d(w, W, H, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    builtins._ez_foto_rt = rt
    r = {'cam_m': [round(pos.x / 100), round(pos.y / 100), round(pos.z / 100)]}
else:
    sc.capture_scene()
    d, n = os.path.split(a[1])
    os.makedirs(d, exist_ok=True)
    unreal.RenderingLibrary.export_render_target(w, builtins._ez_foto_rt, d, n)
    r = {'arquivo': a[1]}
print('FOTO_CENA ' + json.dumps(r))
