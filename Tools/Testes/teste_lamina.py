"""Testa o acerto pela lâmina e o tempo do golpe no PIE (Docs/sistemas/TESTES_COMBATE.md).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_lamina.py alvo <dist_cm> <angulo_graus>
        põe um Lobo Raiz parado (sem perseguir) a <dist> do Kael, no ângulo dado em relação à frente dele (0 = frente,
        180 = costas); vira o Kael para a frente original. Apaga o lobo de teste anterior.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_lamina.py golpe <id> <prefixo>
        dispara o golpe (DT_Attacks) e registra, quadro a quadro: tempo do golpe, fase, lâmina em uso, vida do alvo e
        tempo da animação e pedaços do rastro. Fotografa o rastro (até 3 quadros) e o quadro do acerto. Loga TESTE_LAMINA {json} (Saved/Logs) ao terminar.
"""
import builtins
import json
import math
import sys

import unreal

etapa = sys.argv[1]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
c = h.get_combat()
PASTA = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'Screenshots/Retratos'
TAG = 'EZ_TesteLamina'


def alvo():
    for a in unreal.GameplayStatics.get_all_actors_with_tag(w, TAG):
        return a
    return None


def vida(a):
    return round(a.get_editor_property('attributes').get_editor_property('health'), 1) if a else None


if etapa == 'alvo':
    dist, ang = float(sys.argv[2]), float(sys.argv[3])
    # O Python não cria atores no mundo do PIE: usa um inimigo vivo do mapa (L_Eclipse_Mundo tem lobos) e o traz
    lobo = alvo()
    if not lobo:
        vivos = [e for e in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.EZEnemyCharacter)
                 if e.get_editor_property('attributes').get_editor_property('health') > 0]
        if not vivos:
            print('TESTE_LAMINA ' + json.dumps({'erro': 'nenhum inimigo vivo no mapa'}))
            raise SystemExit
        lobo = min(vivos, key=lambda e: e.get_distance_to(h))
        lobo.tags = [TAG]
    lobo.set_editor_property('aggro_range', 0.0)     # fica parado: alvo de teste
    lobo.get_editor_property('attributes').set_max_values(1000.0, 100.0, True)   # aguenta a série de golpes
    yaw = h.get_actor_rotation().yaw
    p = h.get_actor_location()
    rad = math.radians(yaw + ang)
    pos = unreal.Vector(p.x + math.cos(rad) * dist, p.y + math.sin(rad) * dist, p.z + 10)
    lobo.set_actor_location_and_rotation(pos, unreal.Rotator(roll=0, pitch=0, yaw=yaw + ang + 180), False, True)
    lobo.get_movement_component().stop_movement_immediately()
    cap = lobo.get_component_by_class(unreal.CapsuleComponent)
    print('TESTE_LAMINA ' + json.dumps({'alvo': lobo.get_name(), 'dist': dist, 'angulo': ang, 'vida': vida(lobo),
                                        'capsula': [round(cap.get_scaled_capsule_radius()), round(cap.get_scaled_capsule_half_height())]}))
elif etapa == 'golpe':
    gid, prefixo = sys.argv[2], sys.argv[3]
    st = {'q': 0, 'linhas': [], 'acertos': [], 'inicio': None}
    antigo = getattr(builtins, '_ez_lamina', None)
    if antigo:
        unreal.unregister_slate_post_tick_callback(antigo)

    def foto(w, h, nome):
        cap = unreal.GameplayStatics.get_actor_of_class(w, unreal.SceneCapture2D)
        if not cap:
            t = unreal.Transform()
            cap = unreal.GameplayStatics.finish_spawning_actor(
                unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.SceneCapture2D, t), t)
        cab = h.get_anim_mesh().get_socket_location('head')
        fwd = h.get_actor_forward_vector()
        d = 330
        pos = unreal.Vector(cab.x + fwd.y * d - fwd.x * 120, cab.y - fwd.x * d - fwd.y * 120, cab.z + 260)   # de lado e de cima
        alvo_p = unreal.Vector(cab.x + fwd.x * 90, cab.y + fwd.y * 90, cab.z - 80)
        cap.set_actor_location_and_rotation(pos, unreal.MathLibrary.find_look_at_rotation(pos, alvo_p), False, True)
        sc = cap.get_editor_property('capture_component2d')
        sc.set_editor_property('fov_angle', 45.0)
        sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
        rt = unreal.RenderingLibrary.create_render_target2d(w, 900, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        sc.set_editor_property('texture_target', rt)
        sc.capture_scene()
        st['pendente'] = (rt, nome)

    def quadro(dt):
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        h = unreal.GameplayStatics.get_player_pawn(w, 0) if w else None
        if not h:
            return
        c = h.get_combat()
        a = alvo()
        if st.get('pendente'):
            rt, nome = st.pop('pendente')
            unreal.RenderingLibrary.export_render_target(w, rt, PASTA, nome + '.png')
            st['foto'] = nome
        st['q'] += 1
        t = unreal.GameplayStatics.get_time_seconds(w)
        if st['q'] == 1:
            st['vida0'] = vida(a)
            c.start_attack_by_id(gid)
            st['inicio'] = t
        inst = h.get_anim_mesh().get_anim_instance()
        pos_anim = round(h.get_anim_mesh().get_position(), 3)   # tempo na animação (modo nó único)
        v = vida(a)
        ativo = str(c.get_current_attack_id())
        ponta = c.get_blade_points()
        dist_ponta = round(min(math.dist((p.x, p.y), (a.get_actor_location().x, a.get_actor_location().y)) for p in ponta)) if (ponta and a) else None
        alt = round(min(p.z for p in ponta) - a.get_actor_location().z) if (ponta and a) else None
        tg = round(t - st['inicio'], 3)
        # [tempo do golpe, golpe, lâmina em uso, tempo na animação, vida do alvo, menor dist. 2D lâmina-alvo,
        #  altura do ponto mais baixo da lâmina em relação ao centro do alvo, ponta no referencial do herói,
        #  distância (cm) entre a ponta amostrada pela animação e a ponta real do quadro]
        loc_p = None
        if ponta:
            f, hp = h.get_actor_forward_vector(), h.get_actor_location()
            dx, dy = ponta[-1].x - hp.x, ponta[-1].y - hp.y
            loc_p = [round(dx * f.x + dy * f.y), round(-dx * f.y + dy * f.x), round(ponta[-1].z - hp.z)]   # frente, direita, altura
        amostra = c.sample_blade_at(c.get_attack_time()) if ativo != 'None' else []
        erro_amostra = round(math.dist((amostra[-1].x, amostra[-1].y, amostra[-1].z),
                                       (ponta[-1].x, ponta[-1].y, ponta[-1].z))) if (amostra and ponta) else None
        st['linhas'].append([tg, ativo, c.is_using_blade(), pos_anim, v, dist_ponta, alt, loc_p, erro_amostra])
        rastro = h.get_blade_trail_sample_count()
        area = h.get_area_fx_count()
        st.setdefault('rastro', []).append(rastro)
        st.setdefault('area', []).append(area)
        if (rastro > 0 or area > 0) and not st.get('pendente') and st.get('fotos_rastro', 0) < 3 and st['q'] % 2 == 0:
            st['fotos_rastro'] = st.get('fotos_rastro', 0) + 1
            foto(w, h, '%s_rastro%d' % (prefixo, st['fotos_rastro']))
        if v is not None and st.get('vida_ant') is not None and v < st['vida_ant']:
            st['acertos'].append({'t_golpe': tg, 'pos_anim': pos_anim, 'dano': round(st['vida_ant'] - v, 1)})
            foto(w, h, '%s_acerto' % prefixo)
        st['vida_ant'] = v
        if st['q'] > 4 and ativo == 'None' and not st.get('pendente') and area == 0 or st['q'] > 200:
            unreal.unregister_slate_post_tick_callback(builtins._ez_lamina)
            builtins._ez_lamina = None
            d = c.find_attack(gid) if hasattr(c, 'find_attack') else None
            r = {'golpe': gid, 'anim': h.get_current_anim_name(), 'vida_antes': st['vida0'], 'vida_depois': v,
                 'acertos': st['acertos'], 'foto': st.get('foto'), 'rastro_pedacos': st.get('rastro'), 'aneis_area': st.get('area'),
                 'quadros': st['linhas']}
            unreal.log('TESTE_LAMINA ' + json.dumps(r, ensure_ascii=False))

    builtins._ez_lamina = unreal.register_slate_post_tick_callback(quadro)
    print('TESTE_LAMINA iniciado ' + gid)
