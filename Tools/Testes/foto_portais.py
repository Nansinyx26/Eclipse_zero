"""Portais no PIE: ativar (todos, sem aviso) e fotografar de frente:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_portais.py ativar
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_portais.py foto <pasta> [sufixo] [dist_m] [zonas...]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_portais.py estado
Imprime FOTO_PORTAIS {json}."""
import json
import math
import os
import sys

import unreal

a = sys.argv[1:]
acao = a[0] if a else 'estado'
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
travel = next((o for o in unreal.ObjectIterator(unreal.EZTravelSubsystem) if o.get_world() == w), None)
portais = list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.EZPortal))
r = {'portais': [str(p.get_editor_property('zone_id')) for p in portais]}
if acao == 'ativar':
    for p in portais:
        travel.activate_portal(p, False)
    r['ativados'] = [str(x) for x in travel.get_editor_property('activated_portals')]
elif acao == 'foto':
    pasta = a[1]
    suf = a[2] if len(a) > 2 else ''
    dist = float(a[3]) * 100 if len(a) > 3 else 1500.0
    so = a[4:]
    cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D) if x.get_actor_label() == 'Teste_Camera')
    sc = cam.get_editor_property('capture_component2d')
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    os.makedirs(pasta, exist_ok=True)
    r['fotos'] = []
    for p in portais:
        z = str(p.get_editor_property('zone_id'))
        if so and z not in so:
            continue
        o = p.get_actor_location()
        f = p.get_actor_forward_vector()
        rt_ = p.get_actor_right_vector()
        pos = unreal.Vector(o.x + f.x * dist + rt_.x * dist * 0.25, o.y + f.y * dist + rt_.y * dist * 0.25, o.z + 220)
        alvo = unreal.Vector(o.x, o.y, o.z + 380)
        cam.set_actor_location(pos, False, True)
        cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
        sc.set_editor_property('fov_angle', 70.0)
        rt = unreal.RenderingLibrary.create_render_target2d(w, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        sc.set_editor_property('texture_target', rt)
        sc.capture_scene()
        unreal.RenderingLibrary.export_render_target(w, rt, pasta, 'portal_%s%s.png' % (z, suf))
        r['fotos'].append(z)
r['niveis'] = {str(p.get_editor_property('zone_id')): round(p.get_activation_level(), 2) for p in portais}
print('FOTO_PORTAIS ' + json.dumps(r, ensure_ascii=False))
