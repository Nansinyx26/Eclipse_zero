"""Fotos dos PISOS da Metrópole no PIE (Tools/Pisos/aplicar_pisos_metropole.py), uma vista por distrito, de pé
(1,7 m) olhando o chão e as luzes; os centros vêm de Data/Mundo/metropole_pisos.json:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_metropole_pisos.py <pasta> [sufixo] [distritos...]
Vista 'iso': de cima da Praça Central. Imprime FOTO_METROPOLE {json}."""
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
a = sys.argv[1:]
pasta = a[0]
suf = a[1] if len(a) > 1 else ''
D = json.load(open(RAIZ + 'Data/Mundo/metropole_pisos.json', encoding='utf-8'))
nomes = a[2:] or [k for k in D if k != 'ruas'] + ['ruas', 'iso']
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D) if x.get_actor_label() == 'Teste_Camera')
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
os.makedirs(pasta, exist_ok=True)
fotos = []
cz = D['metro_centro']['centro_m']
for n in nomes:
    if n == 'iso':
        # do alto do cruzamento das ruas entre Praça Central, Torres e Porto (fora das torres)
        tz, pz = D['metro_torres']['centro_m'], D['metro_porto']['centro_m']
        ix = (cz[0] - D['metro_centro']['lado_m'] / 2 + pz[0] + D['metro_porto']['lado_m'] / 2) / 2
        iy = (cz[1] - D['metro_centro']['lado_m'] / 2 + tz[1] + D['metro_torres']['lado_m'] / 2) / 2
        pos = unreal.Vector(ix * 100, iy * 100, (cz[2] + 24) * 100)
        alvo = unreal.Vector(cz[0] * 100, cz[1] * 100, cz[2] * 100)
    elif n == 'ruas':
        # rua entre o Porto Aéreo e as Torres de Vidro
        p_, t_ = D['metro_porto']['centro_m'], D['metro_torres']['centro_m']
        mx, my = (p_[0] + t_[0]) / 2, (p_[1] + t_[1]) / 2
        pos = unreal.Vector(mx * 100, (my - 30) * 100, (D['ruas']['centro_m'][2] + 1.7) * 100)
        alvo = unreal.Vector(mx * 100, (my + 10) * 100, D['ruas']['centro_m'][2] * 100)
    else:
        c = D[n]['centro_m']
        pos = unreal.Vector((c[0] - 6) * 100, (c[1] - 9) * 100, (c[2] + 1.7) * 100)
        alvo = unreal.Vector((c[0] + 2) * 100, (c[1] + 4) * 100, c[2] * 100)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
    sc.set_editor_property('fov_angle', 75.0)
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, pasta, '%s%s.png' % (n, suf))
    fotos.append(n)
print('FOTO_METROPOLE ' + json.dumps({'fotos': fotos}))
