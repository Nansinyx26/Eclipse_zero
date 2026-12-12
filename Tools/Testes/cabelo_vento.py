"""Cabelo do MetaHuman com vento no PIE (AEZHeroCharacter::UpdateHairWind), em dois passos:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/cabelo_vento.py            (só mostra)
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/cabelo_vento.py mirar <dist_cm> <dir|esq|tras|frente>
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/cabelo_vento.py salvar <arquivo.png>
Mostra, por groom do MetaHuman: simulação ligada, velocidade do ar (cm/s) e arrasto; e a intensidade do vento
(UEZWindSubsystem). A foto usa a Teste_Camera (como foto_arma.py), mirando a cabeça.
Imprime CABELO {json}."""
import builtins
import json
import os
import sys

import unreal

a = sys.argv[1:]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
mh = h.get_meta_human_actor()
r = {'metahuman': bool(mh), 'grooms': []}
cabeca = None
if mh:
    for g in mh.get_components_by_class(unreal.GroomComponent):
        ga = g.get_editor_property('groom_asset')
        s = g.get_editor_property('simulation_settings')
        ef = s.get_editor_property('external_forces')
        av = ef.get_editor_property('air_velocity')
        nome = ga.get_name() if ga else ''
        r['grooms'].append({'asset': nome, 'override': s.get_editor_property('override_settings'),
                            'simulacao': s.get_editor_property('solver_settings').get_editor_property('enable_simulation'),
                            'ar_cm_s': [round(av.x), round(av.y), round(av.z)], 'arrasto': round(ef.get_editor_property('air_drag'), 2)})
        if nome.startswith('Hair_'):
            cabeca = g
vs = next((o for o in unreal.ObjectIterator(unreal.EZWindSubsystem) if o.get_world() == w), None)
if vs:
    r['vento'] = {'intensidade': round(vs.get_current_intensity(), 2)}
if a and cabeca:
    cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D)
               if x.get_actor_label() == 'Teste_Camera')
    sc = cam.get_editor_property('capture_component2d')
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    if a[0] == 'mirar':
        dist = float(a[1])
        lado = a[2] if len(a) > 2 else 'dir'
        o, ext, _ = unreal.SystemLibrary.get_component_bounds(cabeca)
        f, d = h.get_actor_forward_vector(), h.get_actor_right_vector()
        v = {'dir': d, 'esq': d * -1.0, 'tras': f * -1.0, 'frente': f}[lado]
        pos = o + v * dist + unreal.Vector(0, 0, dist * 0.15)
        cam.set_actor_location(pos, False, True)
        cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, o), True)
        sc.set_editor_property('fov_angle', 40.0)
        rt = unreal.RenderingLibrary.create_render_target2d(w, 1000, 1000, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        sc.set_editor_property('texture_target', rt)
        sc.capture_scene()
        builtins._ez_foto_cabelo = rt
    else:
        sc.capture_scene()
        d_, n_ = os.path.split(a[1])
        os.makedirs(d_, exist_ok=True)
        unreal.RenderingLibrary.export_render_target(w, builtins._ez_foto_cabelo, d_, n_)
        r['arquivo'] = a[1]
print('CABELO ' + json.dumps(r))
