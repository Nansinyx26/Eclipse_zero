"""Fotos da ÁREA DE DEMONSTRAÇÃO dos pisos no PIE (L_Demo_Pisos, Tools/Pisos/criar_demo_pisos.py):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_demo_pisos.py <pasta> [geral|perto|baixo|todas] [sufixo]
geral = vista de cima das faixas; perto = cada faixa a 1,7 m de altura e 3,5 m (3ª pessoa); baixo = rente ao chão
(0,4 m, mostra relevo e reflexo). Arquivos <pasta>/<modo>_<Faixa><sufixo>.png. Imprime FOTO_DEMO {json}."""
import json
import math
import os
import sys

import unreal

a = sys.argv[1:]
pasta = a[0]
modo = a[1] if len(a) > 1 else 'todas'
suf = a[2] if len(a) > 2 else ''
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D) if x.get_actor_label() == 'Teste_Camera')
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
os.makedirs(pasta, exist_ok=True)
faixas = sorted([x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor)
                 if x.get_actor_label().startswith('Demo_MI_Piso_')], key=lambda x: (x.get_actor_location().y, x.get_actor_location().x))
fotos = []


def foto(pos, alvo, nome, fov=60.0, larg=1600, alt=900):
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
    sc.set_editor_property('fov_angle', fov)
    rt = unreal.RenderingLibrary.create_render_target2d(w, larg, alt, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, pasta, nome + '.png')
    fotos.append(nome)


if modo in ('geral', 'todas') and faixas:
    xs = [f.get_actor_location().x for f in faixas]
    c = unreal.Vector((min(xs) + max(xs)) / 2, 0, 0)
    foto(c + unreal.Vector(0, -2600, 1500), c, 'geral' + suf, 70.0)
for f in faixas:
    n = f.get_actor_label().replace('Demo_MI_Piso_', '')
    o = f.get_actor_location()
    if modo in ('perto', 'todas'):
        foto(o + unreal.Vector(-150, -350, 170), o + unreal.Vector(0, 60, 0), 'perto_' + n + suf, 60.0)
    if modo in ('baixo', 'todas'):
        foto(o + unreal.Vector(-100, -330, 40), o + unreal.Vector(80, 150, 0), 'baixo_' + n + suf, 55.0)
s = next((x for x in unreal.ObjectIterator(unreal.EZWeatherSubsystem) if x.get_world() == w), None)
print('FOTO_DEMO ' + json.dumps({'fotos': len(fotos), 'faixas': len(faixas),
                                 'clima': str(s.get_weather()).split('.')[-1].split(':')[0] if s else None,
                                 'umidade': round(s.get_wetness(), 2) if s else None, 'pocas': round(s.get_puddles(), 2) if s else None}))
