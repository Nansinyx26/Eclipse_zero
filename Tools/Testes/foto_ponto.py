"""Foto do PIE de um ponto qualquer olhando para outro (horizonte, panoramas), pela SceneCapture 'Teste_Camera':
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_ponto.py mirar <x_m> <y_m> <altura_sobre_chao_m> <alvo_x_m> <alvo_y_m> [alvo_z_m] [fov] [w] [h]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_ponto.py salvar <arquivo.png>
A altura do ponto é medida a partir do chão (traço vertical); o alvo, se não vier z, fica na altura do ponto − 40 m.
Imprime FOTO_PONTO {json}.
"""
import builtins
import json
import os
import sys

import unreal

a = sys.argv[1:]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D)
           if x.get_actor_label() == 'Teste_Camera')
sc = cam.get_editor_property('capture_component2d')
# imagem final (exposição + curva de tom): a cor HDR crua estoura em ambientes escuros com neon (caverna)
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
r = {}
if a[0] == 'mirar':
    x, y, alt, tx, ty = [float(v) * 100 for v in a[1:6]]
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 300000), unreal.Vector(x, y, -300000),
                                                  unreal.TraceTypeQuery.ECC_VISIBILITY, False, [],
                                                  unreal.DrawDebugTrace.NONE, True).to_tuple()
    z = (hit[4].z if hit[0] else 0.0) + alt
    tz = float(a[6]) * 100 if len(a) > 6 else z - 4000
    fov = float(a[7]) if len(a) > 7 else 75.0
    W, H = (int(a[8]), int(a[9])) if len(a) > 9 else (1920, 1080)
    pos = unreal.Vector(x, y, z)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, unreal.Vector(tx, ty, tz)), True)
    sc.set_editor_property('fov_angle', fov)
    rt = unreal.RenderingLibrary.create_render_target2d(w, W, H, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    builtins._ez_foto_ponto = rt
    r = {'camera_m': [round(x / 100), round(y / 100), round(z / 100)], 'chao_achado': bool(hit[0])}
else:
    sc.capture_scene()
    d, n = os.path.split(a[1])
    os.makedirs(d, exist_ok=True)
    unreal.RenderingLibrary.export_render_target(w, builtins._ez_foto_ponto, d, n)
    r = {'arquivo': a[1]}
print('FOTO_PONTO ' + json.dumps(r))
