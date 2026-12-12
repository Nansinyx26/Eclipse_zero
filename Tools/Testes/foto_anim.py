"""Fotografa o herói do PIE congelado em instantes exatos de uma animação (independe do fps do PIE):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_anim.py pose <AnimSequence> <fração 0..1>
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_anim.py foto <arquivo.png> [lado|frente|tras]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_anim.py soltar
'pose' toca a animação na malha animada do herói e a congela no instante pedido (taxa 0); 'foto' (numa chamada
seguinte, depois de um quadro: espada e cabeça acompanham) usa a SceneCapture2D 'Teste_Camera' do mapa a 4 m do herói;
'soltar' devolve o controle da animação ao herói. Imprime FOTO_ANIM {json}.
"""
import json
import sys

import unreal

modo = sys.argv[1]
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {'modo': modo}
heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0)
malha = heroi.get_anim_mesh() if hasattr(heroi, 'get_anim_mesh') else heroi.get_editor_property('mesh')
if modo == 'pose':
    seq = unreal.load_object(None, sys.argv[2])
    frac = float(sys.argv[3])
    malha.play_animation(seq, False)
    malha.set_play_rate(0.0)
    malha.set_position(seq.get_play_length() * frac, False)
    r['tempo'] = round(seq.get_play_length() * frac, 3)
elif modo == 'foto':
    lado = sys.argv[3] if len(sys.argv) > 3 else 'lado'
    cam = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.SceneCapture2D)
               if a.get_actor_label() == 'Teste_Camera')
    sc = cam.get_editor_property('capture_component2d')
    sc.set_editor_property('fov_angle', 55.0)
    p = heroi.get_actor_location()
    fw = heroi.get_actor_forward_vector()
    rt = heroi.get_actor_right_vector()
    dirs = {'lado': fw * 0.55 + rt * 0.85, 'frente': fw, 'tras': fw * -0.6 + rt * 0.8}
    pos = p + dirs[lado] * 420 + unreal.Vector(0, 0, 40)
    alvo = p + unreal.Vector(0, 0, 20)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
    rtg = unreal.RenderingLibrary.create_render_target2d(mundo, 700, 800, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rtg)
    sc.capture_scene()
    sc.capture_scene()
    import os
    d, n = os.path.split(sys.argv[2])
    unreal.RenderingLibrary.export_render_target(mundo, rtg, d, n)
    r['arquivo'] = sys.argv[2]
elif modo == 'soltar':
    malha.set_play_rate(1.0)
    heroi.set_editor_property('current_anim_asset', None) if hasattr(heroi, 'current_anim_asset') else None
print('FOTO_ANIM ' + json.dumps(r, ensure_ascii=False))
