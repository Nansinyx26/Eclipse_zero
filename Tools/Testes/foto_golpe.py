"""Fotografa o herói NO MEIO de um golpe (dispara o golpe e captura dentro dos quadros seguintes).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_golpe.py <leve|pesado> <prefixo>
Usa a SceneCapture2D 'Teste_Camera' do mapa (Tools/Mundo/pos_processo.py). Salva
Saved/Screenshots/Retratos/<prefixo>_q<N>.png nos quadros 1 a 8 depois do início do golpe e loga FOTO_GOLPE.
"""
import builtins
import sys

import unreal

tipo, prefixo = sys.argv[1], sys.argv[2]
PERTO = len(sys.argv) > 3 and sys.argv[3] == 'perto'   # close do pescoço/cabeça
PASTA = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'Screenshots/Retratos'
st = {'n': -1, 'fotos': []}
antigo = getattr(builtins, '_ez_golpe', None)
if antigo:
    unreal.unregister_slate_post_tick_callback(antigo)


def capturar(w, h, nome):
    cap = unreal.GameplayStatics.get_actor_of_class(w, unreal.SceneCapture2D)
    m = h.get_anim_mesh()
    cab = m.get_socket_location('head')
    fwd = h.get_actor_forward_vector()
    d, dz, az = (110, 0, -12) if PERTO else (420, -40, -70)
    pos = unreal.Vector(cab.x + fwd.x * d + fwd.y * d * 0.38, cab.y + fwd.y * d - fwd.x * d * 0.38, cab.z + dz)
    alvo = unreal.Vector(cab.x, cab.y, cab.z + az)
    cap.set_actor_location_and_rotation(pos, unreal.MathLibrary.find_look_at_rotation(pos, alvo), False, True)
    sc = cap.get_editor_property('capture_component2d')
    sc.set_editor_property('fov_angle', 40.0)
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    rt = unreal.RenderingLibrary.create_render_target2d(w, 900, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, PASTA, nome + '.png')
    st['fotos'].append('%s (%s)' % (nome, h.get_current_anim_name()))


def quadro(dt):
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    h = unreal.GameplayStatics.get_player_pawn(w, 0) if w else None
    if not h:
        return
    st['n'] += 1
    if st['n'] == 0:
        c = h.get_combat()
        if tipo == 'pesado':
            c.input_heavy_pressed()
            c.input_heavy_released()
        else:
            c.input_light()
        return
    if 1 <= st['n'] <= 8:
        capturar(w, h, '%s_q%d' % (prefixo, st['n']))
    if st['n'] >= 8:
        unreal.unregister_slate_post_tick_callback(builtins._ez_golpe)
        builtins._ez_golpe = None
        unreal.log('FOTO_GOLPE ' + ' | '.join(st['fotos']))


builtins._ez_golpe = unreal.register_slate_post_tick_callback(quadro)
print('FOTO_GOLPE iniciado')
