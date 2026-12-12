"""Testa um combo inteiro no PIE: aperta os botões em sequência (cada um assim que o golpe anterior começou, como um
jogador apertando no ritmo; o combate guarda o botão e encadeia na janela do golpe) e registra, quadro a quadro, golpe
atual, animação tocada e sequência do combo. Fotografa cada golpe no 3º quadro depois de começar.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_combo.py <sequencia L/H> <prefixo> [desbloquear]
Letras: L leve, H pesado, E esquiva, D dash (E/D seguidos de L/H testam os golpes de esquiva DL/DH).
Ex.: LLL c_lll desbloquear   |   LLLH c_final desbloquear   |   H c_pesado
'desbloquear' libera as habilidades que os combos exigem (sem elas LLL volta a light1, como no jogo original).
Com o editor em segundo plano o PIE roda a ~3 quadros/s e golpes rápidos cabem num quadro: rode antes
Tools/Testes/fps_fundo.py livre (e depois 'restaurar').
Fotos: Saved/Screenshots/Retratos/<prefixo>_<n>_<golpe>.png. Loga TESTE_COMBO {json} ao terminar (Saved/Logs).
"""
import builtins
import json
import sys

import unreal

seq, prefixo = sys.argv[1].upper(), sys.argv[2]
DESBLOQUEAR = len(sys.argv) > 3 and sys.argv[3] == 'desbloquear'
PASTA = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'Screenshots/Retratos'
st = {'q': 0, 'passo': 0, 'golpes': [], 'ultimo': 'None', 'desde': 0, 'linhas': [], 'fotos': []}
antigo = getattr(builtins, '_ez_combo', None)
if antigo:
    unreal.unregister_slate_post_tick_callback(antigo)


def capturar(w, h, nome):
    cap = unreal.GameplayStatics.get_actor_of_class(w, unreal.SceneCapture2D)
    if not cap:
        t = unreal.Transform()
        cap = unreal.GameplayStatics.finish_spawning_actor(
            unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.SceneCapture2D, t), t)
    cab = h.get_anim_mesh().get_socket_location('head')
    fwd = h.get_actor_forward_vector()
    d = 430
    pos = unreal.Vector(cab.x + fwd.x * d + fwd.y * d * 0.4, cab.y + fwd.y * d - fwd.x * d * 0.4, cab.z - 30)
    alvo = unreal.Vector(cab.x, cab.y, cab.z - 70)
    cap.set_actor_location_and_rotation(pos, unreal.MathLibrary.find_look_at_rotation(pos, alvo), False, True)
    sc = cap.get_editor_property('capture_component2d')
    sc.set_editor_property('fov_angle', 40.0)
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    rt = unreal.RenderingLibrary.create_render_target2d(w, 800, 800, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    st['pendente'] = (rt, nome)      # exporta no quadro seguinte: no mesmo quadro a GPU ainda não desenhou (sai preta)


def exportar(w):
    if st.get('pendente'):
        rt, nome = st.pop('pendente')
        unreal.RenderingLibrary.export_render_target(w, rt, PASTA, nome + '.png')
        st['fotos'].append(nome)


def apertar(c, b, h=None):
    if b == 'E':
        st['ok_' + b] = h.try_dodge()
    elif b == 'D':
        st['ok_' + b] = h.try_dash()
    elif b == 'H':
        c.input_heavy_pressed()
        c.input_heavy_released()
    else:
        c.input_light()


def quadro(dt):
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    h = unreal.GameplayStatics.get_player_pawn(w, 0) if w else None
    if not h:
        return
    c = h.get_combat()
    exportar(w)
    st['q'] += 1
    if st['q'] == 1 and DESBLOQUEAR:
        # teste: libera os golpes de combo que dependem de habilidade (COMBO_REQUIRES)
        # (DT_Combos: LLL exige corte_duplo, LLH lamina_giratoria, LLLH sentenca_eclipse, LHL/HL reves_horizonte...)
        # (pelo caminho do jogo: pontos de habilidade + learn_skill, que repassa os desbloqueios ao combate)
        p = h.get_progression()
        nomes = ['corte_duplo', 'lamina_giratoria', 'sentenca_eclipse', 'uppercut', 'reves_horizonte', 'slam',
                 'pulso_fantasma', 'corte_vazio']
        p.restore_state(p.get_editor_property('level'), p.get_editor_property('xp'), len(nomes), {})
        st['aviso'] = [n for n in nomes if not p.learn_skill(n, 5)] or None
    gid = str(c.get_current_attack_id())
    anim = h.get_current_anim_name()
    t = round(unreal.GameplayStatics.get_time_seconds(w), 2)
    novo = gid != 'None' and gid != st['ultimo']
    if novo:
        st['golpes'].append([gid, anim, c.get_combo_sequence(), t])
        st['desde'] = st['q']
    if gid != 'None' and st['q'] - st['desde'] == 3:
        capturar(w, h, '%s_%d_%s' % (prefixo, len(st['golpes']), gid))
    st['ultimo'] = gid
    st['linhas'].append('%s %s %s %s' % (t, gid, anim, c.get_combo_sequence()))
    if not st.get('anims') or st['anims'][-1][0] != anim:
        st.setdefault('anims', []).append([anim, t])
    # próximo botão: o 1º logo; os seguintes enquanto o golpe anterior estiver em curso (fica guardado)
    # (aperta a cada quadro até o golpe seguinte começar: renova o botão guardado, que expira em tempo real)
    n = len(st['golpes'])
    if st['q'] == 1:
        apertar(c, seq[0], h)
        if seq[0] in 'ED':           # esquiva/dash: não é golpe; conta como passo feito
            st['golpes'].append([seq[0], anim, '', t])
            st['desde'] = st['q']
    elif 0 < n < len(seq) and (gid != 'None' or seq[n - 1] in 'ED'):
        apertar(c, seq[n], h)
    st['passo'] = n
    fim = (st['passo'] >= len(seq) and gid == 'None' and st['q'] - st['desde'] > 20) or st['q'] > 240
    if fim:
        unreal.unregister_slate_post_tick_callback(builtins._ez_combo)
        builtins._ez_combo = None
        r = {'sequencia': seq, 'golpes': st['golpes'], 'fotos': st['fotos'], 'quadros': st['q'],
             'aviso': st.get('aviso'), 'anims': st.get('anims'),
             'ok': {k: v for k, v in st.items() if k.startswith('ok_')}, 'trilha': st['linhas'][::max(1, len(st['linhas']) // 40)]}
        unreal.log('TESTE_COMBO ' + json.dumps(r, ensure_ascii=False))


builtins._ez_combo = unreal.register_slate_post_tick_callback(quadro)
print('TESTE_COMBO iniciado ' + seq)
