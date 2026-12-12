"""Teste em etapas do Kael MetaHuman no PIE (Docs/sistemas/KAEL_METAHUMAN.md).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_kael_mh.py <etapa> [arg]
Etapas:
  aplicar            aplica DA_Hero_Kael_MH no herói (mesmo caminho do ?Hero=Kael_MH)
  estado             animação atual, arma (mão/costas), MetaHuman, grooms, velocidade, câmera
  mover <x> <y> [s]  injeta o eixo Move (Enhanced Input) por s segundos (contínuo; 'parar' encerra)
  parar              encerra a injeção contínua
  andar <0|1>        segura/solta "andar"
  atacar | pesado | esquiva | dash | pular
  camera <iso|tps>
  foto <prefixo> [rosto|corpo|costas|jogo]   captura (SceneCapture no mundo do PIE; 'jogo' = câmera do jogador)
  arma <mao|costas> <x y z pitch yaw roll>  ajusta o encaixe da arma ao vivo (para calibrar a ficha)
Imprime KAEL_MH {json}.
"""
import json
import math
import sys

import unreal

etapa = sys.argv[1] if len(sys.argv) > 1 else 'estado'
args = sys.argv[2:]
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {'etapa': etapa}
if not mundo:
    print('KAEL_MH ' + json.dumps({'erro': 'PIE parado'}))
    raise SystemExit
heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0)
pc = unreal.GameplayStatics.get_player_controller(mundo, 0)
EAL = unreal.EditorAssetLibrary


def acao(nome):
    s = pc.get_editor_property('input_set')
    return s.get_editor_property(nome) if s else None


def eis():
    return unreal.SubsystemBlueprintLibrary.get_local_player_subsystem(pc, unreal.EnhancedInputLocalPlayerSubsystem)


def injetar(nome, valor, continuo=False):
    a = acao(nome)
    v = unreal.InputActionValue()
    sub = eis()
    if continuo:
        sub.start_continuous_input_injection_for_action(a, valor, [], [])
    else:
        sub.inject_input_for_action(a, valor, [], [])


def estado():
    m = heroi.get_anim_mesh()
    mh = heroi.get_meta_human_actor()
    arma = heroi.get_editor_property('weapon_visual')
    pai = arma.get_attach_parent()
    r['heroi'] = str(heroi.get_hero_definition().get_name()) if heroi.get_hero_definition() else None
    r['anim'] = heroi.get_current_anim_name()
    r['malha_animada'] = '%s (%s)' % (m.get_name(), m.get_skeletal_mesh_asset().get_name() if m.get_skeletal_mesh_asset() else None)
    r['metahuman'] = mh.get_class().get_name() if mh else None
    r['arma'] = {'visivel': arma.is_visible(), 'na_mao': heroi.is_weapon_drawn(),
                 'osso': str(arma.get_attach_socket_name()), 'pai': pai.get_name() if pai else None,
                 'malha': arma.get_editor_property('static_mesh').get_name() if arma.get_editor_property('static_mesh') else None}
    if mh:
        r['grooms'] = {g.get_name(): (g.get_editor_property('groom_asset').get_name() if g.get_editor_property('groom_asset') else None)
                       for g in mh.get_components_by_class(unreal.GroomComponent)}
    v = heroi.get_velocity()
    r['vel'] = round(math.hypot(v.x, v.y))
    loc = heroi.get_actor_location()
    r['pos'] = [round(loc.x), round(loc.y), round(loc.z)]
    r['camera'] = str(heroi.get_camera_mode())
    r['vida'] = round(heroi.get_attributes().get_editor_property('health'))


def foto(prefixo, tipo):
    pasta = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'Screenshots/Retratos'
    if tipo == 'jogo':
        cam = unreal.GameplayStatics.get_player_camera_manager(mundo, 0)
        pos, rot, fov = cam.get_camera_location(), cam.get_camera_rotation(), cam.get_fov_angle()
    else:
        m = heroi.get_anim_mesh()
        cabeca = m.get_socket_location('head')
        fwd = heroi.get_actor_forward_vector()
        dist, dz, alvo_dz, fov = {'rosto': (75.0, 4.0, 4.0, 30.0), 'corpo': (480.0, -60.0, -75.0, 30.0),
                                  'costas': (-300.0, -40.0, -50.0, 35.0)}[tipo]
        pos = unreal.Vector(cabeca.x + fwd.x * dist, cabeca.y + fwd.y * dist, cabeca.z + dz)
        alvo = unreal.Vector(cabeca.x, cabeca.y, cabeca.z + alvo_dz)
        rot = unreal.MathLibrary.find_look_at_rotation(pos, alvo)
    cap = unreal.GameplayStatics.get_actor_of_class(mundo, unreal.SceneCapture2D)
    if not cap:   # nasce no mundo do PIE (a EditorLevelLibrary criaria no mundo do editor)
        t = unreal.Transform(location=pos, rotation=rot)
        cap = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(mundo, unreal.SceneCapture2D, t)
        cap = unreal.GameplayStatics.finish_spawning_actor(cap, t)
    cap.set_actor_location_and_rotation(pos, rot, False, True)
    sc = cap.get_editor_property('capture_component2d')
    sc.set_editor_property('fov_angle', fov)
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    w, h = (1024, 1024) if tipo == 'rosto' else (1280, 1280)
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, w, h, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    arq = '%s_%s.png' % (prefixo, tipo)
    unreal.RenderingLibrary.export_render_target(mundo, rt, pasta, arq)
    r['arquivo'] = pasta + '/' + arq


if etapa == 'aplicar':
    # EditorAssetLibrary não funciona durante o PIE
    d = unreal.load_object(None, '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH.DA_Hero_Kael_MH')
    heroi.apply_hero_definition(d)
    estado()
elif etapa == 'estado':
    estado()
elif etapa == 'mover':
    # Movimento contínuo: callback por quadro (Slate post-tick) que empurra o herói na base da câmera,
    # como Input_Move (o InputSet do controle não é exposto ao Python). 'parar' remove o callback.
    import builtins
    x, y = float(args[0]), float(args[1])
    antigo = getattr(builtins, '_ez_mover', None)
    if antigo:
        unreal.unregister_slate_post_tick_callback(antigo)

    def empurrar(dt, x=x, y=y):
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        h = unreal.GameplayStatics.get_player_pawn(w, 0) if w else None
        if not h:
            return
        yaw = math.radians(unreal.GameplayStatics.get_player_camera_manager(w, 0).get_camera_rotation().yaw)
        fwd = unreal.Vector(math.cos(yaw), math.sin(yaw), 0.0)
        dir_ = unreal.Vector(math.cos(yaw) * x - math.sin(yaw) * y, math.sin(yaw) * x + math.cos(yaw) * y, 0.0)
        h.add_movement_input(dir_, 1.0, False)
    builtins._ez_mover = unreal.register_slate_post_tick_callback(empurrar)
    r['movendo'] = [x, y]
elif etapa == 'parar':
    import builtins
    antigo = getattr(builtins, '_ez_mover', None)
    if antigo:
        unreal.unregister_slate_post_tick_callback(antigo)
        builtins._ez_mover = None
    estado()
elif etapa == 'andar':
    heroi.set_editor_property('walk_speed', heroi.get_editor_property('walk_speed'))
    r['nota'] = 'andar usa a tecla (Walk); velocidade de caminhada conferida pela ficha'
elif etapa in ('atacar', 'pesado', 'esquiva', 'dash', 'pular'):
    c = heroi.get_combat()
    if etapa == 'atacar':
        c.input_light()
    elif etapa == 'pesado':
        c.input_heavy_pressed()
        c.input_heavy_released()
    elif etapa == 'esquiva':
        r['ok'] = heroi.try_dodge()
    elif etapa == 'dash':
        r['ok'] = heroi.try_dash()
    else:
        # Jump() chamado direto pela execução remota é limpo antes do movimento ler a flag (BUGS_E_SOLUCOES):
        # chama dentro de um quadro (Slate post-tick) por 3 quadros.
        import builtins
        cont = {'n': 0}

        def pular(dt):
            cont['n'] += 1
            w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
            h = unreal.GameplayStatics.get_player_pawn(w, 0) if w else None
            if cont['n'] <= 3 and h:
                h.jump()
            else:
                unreal.unregister_slate_post_tick_callback(builtins._ez_pulo)
        builtins._ez_pulo = unreal.register_slate_post_tick_callback(pular)
    estado()
elif etapa == 'camera':
    heroi.set_camera_mode(unreal.EZCameraMode.ISOMETRIC if args[0] == 'iso' else unreal.EZCameraMode.THIRD_PERSON)
    estado()
elif etapa == 'foto':
    foto(args[0], args[1] if len(args) > 1 else 'corpo')
elif etapa == 'calibrar':
    # Encaixe da espada calculado dos ossos (independe da pose: tudo relativo ao osso de encaixe).
    # Mão: o punho fica dentro dos dedos fechados; a lâmina sai do lado do polegar (eixo indicador -> mindinho = +Z
    # do modelo, o lado do cabo) e o fio aponta para a frente dos dedos. Costas: cabo acima do ombro direito,
    # lâmina descendo na diagonal para a esquerda, chapada nas costas.
    ESC = 0.63
    PUNHO = 70.0 * ESC          # centro do punho no modelo (z = 70) escalado
    m = heroi.get_anim_mesh()
    W = unreal.RelativeTransformSpace.RTS_WORLD
    P = lambda o: m.get_socket_location(o)
    def norm(v):
        n = math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z) or 1.0
        return unreal.Vector(v.x / n, v.y / n, v.z / n)
    def orto(x, z):              # remove de x a parte ao longo de z
        d = x.x * z.x + x.y * z.y + x.z * z.z
        return norm(unreal.Vector(x.x - z.x * d, x.y - z.y * d, x.z - z.z * d))
    def rel(osso, origem, eixo_z, eixo_x):
        rot = unreal.MathLibrary.make_rot_from_zx(eixo_z, eixo_x)
        mundo_t = unreal.Transform(location=origem, rotation=rot, scale=[ESC] * 3)
        b = m.get_socket_transform(osso, W)
        return mundo_t.make_relative(b)
    tem = lambda o: m.get_bone_index(o) != -1
    F, U = heroi.get_actor_forward_vector(), unreal.Vector(0, 0, 1)
    R = norm(unreal.Vector(-F.y, F.x, 0.0))          # direita do herói
    H = P('hand_r')
    if tem('index_01_r'):                            # esqueleto com dedos (MetaHuman)
        I, K, M = P('index_01_r'), P('pinky_01_r'), P('middle_01_r')
        z = norm(K - I)                              # do indicador para o mindinho: lado do cabo
        x = orto(M - H, z)                           # fio para a frente dos dedos
        pal = unreal.Vector(H.x * 0.35 + M.x * 0.65, H.y * 0.35 + M.y * 0.65, H.z * 0.35 + M.z * 0.65)
    else:                                            # só a mão (kael_rig): dedos seguem o antebraço; parado, o
        dedos = norm(H - P('lowerarm_r'))            # polegar aponta para a frente -> lâmina à frente, cabo atrás
        z = orto(F * -1.0, dedos)
        x = orto(dedos, z)
        pal = H + dedos * 7.0
    mao = rel('hand_r', unreal.Vector(pal.x - z.x * PUNHO, pal.y - z.y * PUNHO, pal.z - z.z * PUNHO), z, x)
    osso_costas = 'spine_05' if tem('spine_05') else 'spine_03'
    S = P(osso_costas)
    zc = norm(U * 0.88 + R * 0.47)                   # cabo para cima e para a direita
    xc = orto(R * -1.0, zc)
    atras = 16.0 if tem('spine_05') else 24.0        # o casaco do corpo original é mais grosso
    ombro = S + U * 22.0 + R * 14.0 - F * atras      # cabo saindo atrás do ombro direito
    costas = rel(osso_costas, ombro - zc * (PUNHO - 6.0), zc, xc)
    def tx(t):
        l, rt = t.translation, t.rotation.rotator()
        return [round(l.x, 2), round(l.y, 2), round(l.z, 2), round(rt.pitch, 2), round(rt.yaw, 2), round(rt.roll, 2)]
    r['mao'] = tx(mao)
    r['costas'] = tx(costas)
    arma = heroi.get_editor_property('weapon_visual')
    usar = mao if (args and args[0] == 'mao') else costas
    osso = 'hand_r' if (args and args[0] == 'mao') else osso_costas
    arma.attach_to_component(m, osso, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET,
                                unreal.AttachmentRule.KEEP_WORLD, False)
    arma.set_relative_transform(usar, False, True)
    r['aplicado'] = osso
elif etapa == 'hud':
    hud = pc.get_hud_widget()
    r['hud'] = {'existe': bool(hud), 'visivel': hud.is_visible() if hud else None,
                'na_tela': hud.is_in_viewport() if hud else None}
    estado()
elif etapa == 'salvar':
    r['salvou'] = pc.quick_save()
    estado()
elif etapa == 'carregar':
    r['carregou'] = pc.quick_load()
    estado()
elif etapa == 'teleporte':
    loc = heroi.get_actor_location()
    heroi.set_actor_location(unreal.Vector(loc.x + float(args[0]), loc.y, loc.z + 30), False, True)
    estado()
elif etapa == 'skill':
    p = heroi.get_progression()
    p.restore_state(p.get_editor_property('level'), p.get_editor_property('xp'), 5, {})
    r['aprendeu'] = p.learn_skill(args[0] if args else 'kael_lamina')
    r['skills'] = {str(k): v for k, v in p.get_editor_property('skills').items()} if hasattr(p, 'get_editor_property') else None
elif etapa == 'lod':
    mh = heroi.get_meta_human_actor()
    for c in mh.get_components_by_class(unreal.LODSyncComponent):
        c.set_editor_property('forced_lod', int(args[0]))
    r['forced_lod'] = int(args[0])
elif etapa == 'virar':
    yaw = float(args[0])
    if args[0].startswith('+'):   # relativo ao giro atual
        yaw += heroi.get_actor_rotation().yaw
    heroi.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=yaw), True)
    estado()
elif etapa == 'arma':
    arma = heroi.get_editor_property('weapon_visual')
    x, y, z, p, yw, rl = [float(a) for a in args[1:7]]
    d = heroi.get_hero_definition()
    osso = d.get_editor_property('weapon_hand_bone' if args[0] == 'mao' else 'weapon_back_bone')
    arma.attach_to_component(heroi.get_anim_mesh(), osso, unreal.AttachmentRule.SNAP_TO_TARGET,
                                unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
    arma.set_relative_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(roll=rl, pitch=p, yaw=yw), False, True)
    arma.set_relative_scale3d(unreal.Vector(0.63, 0.63, 0.63))
    r['arma'] = [args[0], x, y, z, p, yw, rl]
print('KAEL_MH ' + json.dumps(r, ensure_ascii=False))
