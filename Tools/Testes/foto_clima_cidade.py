"""Fotos do CLIMA NA CIDADE no PIE, sempre do MESMO ponto (para comparar seco / molhando / encharcado / secando):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_clima_cidade.py pose            (guarda a câmera do jogador)
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_clima_cidade.py foto <arquivo.png>
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_clima_cidade.py raio <dist_m> <arquivo.png>
'raio' dispara UEZWeatherSubsystem::TriggerLightning e fotografa no mesmo instante (o raio dura ~0,5 s).
Usa a Teste_Camera (SceneCapture2D, imagem final com tonemapping). Pose em Saved/foto_clima_pose.json.
Imprime FOTO_CLIMA {json} com o estado do clima (umidade, poças, raios, trovões)."""
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
POSE = RAIZ + 'Saved/foto_clima_pose.json'
a = sys.argv[1:]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
s = next((o for o in unreal.ObjectIterator(unreal.EZWeatherSubsystem) if o.get_world() == w), None)
r = {}
if a[0] == 'pose':
    cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
    l, ro = cm.get_camera_location(), cm.get_camera_rotation()
    json.dump({'loc': [l.x, l.y, l.z], 'rot': [ro.pitch, ro.yaw, ro.roll]}, open(POSE, 'w'))
    r['pose'] = [round(l.x), round(l.y), round(l.z), round(ro.yaw)]
else:
    p = json.load(open(POSE))
    cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D) if x.get_actor_label() == 'Teste_Camera')
    sc = cam.get_editor_property('capture_component2d')
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    cam.set_actor_location(unreal.Vector(*p['loc']), False, True)
    cam.set_actor_rotation(unreal.Rotator(pitch=p['rot'][0], yaw=p['rot'][1], roll=0.0), True)
    sc.set_editor_property('fov_angle', 90.0)
    if a[0] == 'raio' and s:
        s.trigger_lightning(float(a[1]), True, float(a[3]) if len(a) > 3 else 0.0)   # 0 = na frente da câmera
        arq = a[2]
    else:
        arq = a[1]
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    d_, n_ = os.path.split(arq)
    os.makedirs(d_, exist_ok=True)
    unreal.RenderingLibrary.export_render_target(w, rt, d_, n_)
    r['arquivo'] = arq
if s:
    r.update({'t': round(unreal.GameplayStatics.get_time_seconds(w), 1), 'clima': str(s.get_weather()).split('.')[-1].split(':')[0],
              'umidade': round(s.get_wetness(), 2), 'pocas': round(s.get_puddles(), 2), 'relampagos': s.get_lightning_count(),
              'raios': s.get_bolt_count(), 'trovoes': s.get_thunder_count(), 'ultimo_m': round(s.get_last_strike_distance()),
              'atraso_s': round(s.get_last_thunder_delay(), 1), 'abrigado': unreal.EZAmbientZone.is_player_sheltered(w)})
print('FOTO_CLIMA ' + json.dumps(r))
