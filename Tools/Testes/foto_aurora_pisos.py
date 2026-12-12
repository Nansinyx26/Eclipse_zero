"""Fotos dos PISOS da Aurora no PIE (L_Eclipse_Mundo), sempre dos mesmos pontos (Teste_Camera):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_aurora_pisos.py <pasta> [sufixo] [vistas...]
Vistas: praca (de pé, olhando o monumento da Chama), caminho (rente, caminho radial em espinha), bairro (de pé),
bairro_baixo (rente ao chão), iso (de cima, como a câmera isométrica). Imprime FOTO_AURORA {json}."""
import json
import os
import sys

import unreal

a = sys.argv[1:]
pasta = a[0]
suf = a[1] if len(a) > 1 else ''
# (posição m, alvo m, fov)
VISTAS = {
    'praca': ((128.0, -252.0, 1.7), (140.75, -239.25, 0.3), 70.0),
    'caminho': ((146.0, -219.0, 0.45), (142.7, -228.0, 0.0), 60.0),
    'bairro': ((188.0, -266.0, 1.7), (204.0, -282.0, 0.0), 70.0),
    'bairro_baixo': ((196.0, -272.0, 0.4), (202.0, -279.0, 0.0), 60.0),
    'iso': ((118.0, -272.0, 32.0), (146.0, -238.0, 0.0), 60.0),
}
nomes = a[2:] or list(VISTAS)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D) if x.get_actor_label() == 'Teste_Camera')
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
os.makedirs(pasta, exist_ok=True)
for n in nomes:
    (p, t, fov) = VISTAS[n]
    pos = unreal.Vector(p[0] * 100, p[1] * 100, p[2] * 100)
    alvo = unreal.Vector(t[0] * 100, t[1] * 100, t[2] * 100)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
    sc.set_editor_property('fov_angle', fov)
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, pasta, '%s%s.png' % (n, suf))
s = next((x for x in unreal.ObjectIterator(unreal.EZWeatherSubsystem) if x.get_world() == w), None)
print('FOTO_AURORA ' + json.dumps({'fotos': len(nomes), 'clima': str(s.get_weather()).split('.')[-1].split(':')[0] if s else None,
                                   'umidade': round(s.get_wetness(), 2) if s else None, 'pocas': round(s.get_puddles(), 2) if s else None}))
