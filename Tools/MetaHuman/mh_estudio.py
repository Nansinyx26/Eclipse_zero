"""Estúdio de retrato cinematográfico para avaliar um MetaHuman (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_estudio.py montar <Blueprint>
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_estudio.py fotos <prefixo> [ev]
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_estudio.py expressoes <prefixo> [ev]
Nível próprio /Game/EclipseZero/Maps/L_Estudio_Retrato (vazio: sem sol nem céu; fundo preto). Luz de três pontos
presa à câmera: principal quente (frente-esquerda, acima), preenchimento frio e fraco (frente-direita), recorte forte
(atrás-direita, acima). Exposição manual (ev = compensação, padrão 0). O personagem gira (0°, 45°, 90°) e a câmera fica.
'montar' põe o Blueprint (ator 'Estudio_MH'); rode 'fotos'/'expressoes' depois (grooms precisam de alguns quadros).
Expressões: animações faciais masculinas do MetaHuman Creator Core Data (Optional/Animation/TemplateAnimations/
Expression_Loops/*B), tocadas no componente Face em nó único, quadro do meio.
Arquivos: Docs/Evidencias/Kael_Rosto/<prefixo>_<vista>.png. Imprime MH_ESTUDIO {json}.
"""
import json
import math
import os
import sys

import unreal

modo = sys.argv[1]
r = {'modo': modo}
EAL = unreal.EditorAssetLibrary
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
NIVEL = '/Game/EclipseZero/Maps/L_Estudio_Retrato'
SAIDA = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Docs/Evidencias/Kael_Rosto'
EXPR = '/MetaHumanCharacter/Optional/Animation/TemplateAnimations/Expression_Loops/'
EXPRESSOES = {
    'raiva': 'AngerB/mhc_mh002_fmn_f_facialloop_angry_m_s001',
    'tristeza': 'SadB/mhc_mh002_fmn_f_facialloop_sad_m_s001',
    'alegria': 'HappyB/ue_mh002_fmn_f_facialloop_happy_m_s001',
    'surpresa': 'SurpriseB/mhc_mh002_fmn_f_facialloop_surprise_m_s001',
    'preocupacao': 'FearB/mhc_mh002_fmn_f_facialloop_fear_m_s001',
}
DIST, FOV, W, H = 75.0, 28.0, 1200, 1500


def abrir():
    mundo = UES.get_editor_world()
    if mundo.get_name() != 'L_Estudio_Retrato':
        if EAL.does_asset_exist(NIVEL):
            LES.load_level(NIVEL)
        else:
            LES.new_level(NIVEL)
    return UES.get_editor_world()


def ator(rotulo):
    return next((a for a in EAS.get_all_level_actors() if a.get_actor_label() == rotulo), None)


def rosto(mh):
    return next((c for c in mh.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Face'), None)


def luz(rotulo, classe, loc, alvo, intensidade, kelvin, raio=600.0):
    a = ator(rotulo) or EAS.spawn_actor_from_class(classe, loc, unreal.Rotator())
    a.set_actor_label(rotulo)
    a.set_actor_location(loc, False, False)
    d = alvo - loc
    a.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(d), False)
    c = a.get_component_by_class(unreal.LocalLightComponent)
    c.set_intensity(intensidade)
    c.set_use_temperature(True)
    c.set_temperature(kelvin)
    c.set_attenuation_radius(raio)
    if isinstance(c, unreal.SpotLightComponent):
        c.set_outer_cone_angle(30.0)
        c.set_inner_cone_angle(12.0)
    return a


def montar_luzes(cabeca, ev):
    olho = unreal.Vector(-1, 0, 0)        # câmera no -X olhando +X
    cam = cabeca + olho * DIST
    luz('Estudio_Principal', unreal.SpotLight, cabeca + unreal.Vector(-70, -55, 45), cabeca, 260.0, 4800.0)
    luz('Estudio_Preenchimento', unreal.SpotLight, cabeca + unreal.Vector(-80, 70, 5), cabeca, 45.0, 7500.0)
    luz('Estudio_Recorte', unreal.SpotLight, cabeca + unreal.Vector(55, 60, 55), cabeca, 420.0, 6500.0)
    pp = ator('Estudio_Pos') or EAS.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0), unreal.Rotator())
    pp.set_actor_label('Estudio_Pos')
    pp.set_editor_property('unbound', True)
    s = pp.get_editor_property('settings')
    s.set_editor_property('override_auto_exposure_method', True)
    s.set_editor_property('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL)
    s.set_editor_property('override_auto_exposure_apply_physical_camera_exposure', True)
    s.set_editor_property('auto_exposure_apply_physical_camera_exposure', False)
    s.set_editor_property('override_auto_exposure_bias', True)
    s.set_editor_property('auto_exposure_bias', ev)
    s.set_editor_property('override_motion_blur_amount', True)
    s.set_editor_property('motion_blur_amount', 0.0)
    s.set_editor_property('override_vignette_intensity', True)
    s.set_editor_property('vignette_intensity', 0.35)
    pp.set_editor_property('settings', s)
    c = ator('Estudio_Camera') or EAS.spawn_actor_from_class(unreal.SceneCapture2D, cam, unreal.Rotator())
    c.set_actor_label('Estudio_Camera')
    c.set_actor_location(cam, False, False)
    c.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=0), False)
    sc = c.get_editor_property('capture_component2d')
    sc.set_editor_property('fov_angle', FOV)
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    return sc


def foto(mundo, sc, nome):
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, W, H, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    sc.capture_scene()
    os.makedirs(SAIDA, exist_ok=True)
    unreal.RenderingLibrary.export_render_target(mundo, rt, SAIDA, nome + '.png')
    return SAIDA + '/' + nome + '.png'


def no_jogo(mundo, rotulo, classe):
    for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, classe):
        if a.get_actor_label() == rotulo:
            return a
    return None


def posicionar_jogo(mundo, cab, ev):
    """No PIE: câmera, luzes e pós-processo copiados do editor, reposicionados em volta da cabeça do herói."""
    for rot, cls, off in (('Estudio_Principal', unreal.SpotLight, (-70, -55, 45)),
                          ('Estudio_Preenchimento', unreal.SpotLight, (-80, 70, 5)),
                          ('Estudio_Recorte', unreal.SpotLight, (55, 60, 55))):
        a = no_jogo(mundo, rot, cls)
        loc = cab + unreal.Vector(*off)
        a.set_actor_location(loc, False, True)
        a.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(cab - loc), True)
    c = no_jogo(mundo, 'Estudio_Camera', unreal.SceneCapture2D)
    c.set_actor_location(cab + unreal.Vector(-DIST, 0, 0), False, True)
    c.set_actor_rotation(unreal.Rotator(), True)
    sc = c.get_editor_property('capture_component2d')
    sc.set_editor_property('fov_angle', FOV)
    pp = no_jogo(mundo, 'Estudio_Pos', unreal.PostProcessVolume)
    s = pp.get_editor_property('settings')
    s.set_editor_property('auto_exposure_bias', ev)
    pp.set_editor_property('settings', s)
    return sc


if modo == 'preparar_jogo':
    # chão fora do quadro, início do jogador olhando para a câmera (-X) e o MetaHuman avulso afastado/oculto
    mundo = abrir()
    if not ator('Estudio_Chao'):
        chao = EAS.spawn_actor_from_object(EAL.load_asset('/Engine/BasicShapes/Cube'), unreal.Vector(0, 0, -5), unreal.Rotator())
        chao.set_actor_label('Estudio_Chao')
        chao.set_actor_scale3d(unreal.Vector(20, 20, 0.1))
    if not ator('Estudio_Inicio'):
        ini = EAS.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, 0, 100), unreal.Rotator(roll=0, pitch=0, yaw=180))
        ini.set_actor_label('Estudio_Inicio')
    mh = ator('Estudio_MH')
    if mh:
        mh.set_actor_location(unreal.Vector(0, 400, 0), False, False)
        mh.set_actor_hidden_in_game(True)
    LES.save_current_level()
    r['ok'] = True
elif modo == 'jogo_girar':
    # gira o herói (e o controle) e, opcionalmente, troca o groom do cabelo por outro já montado na pasta Grooms.
    # Separado da foto: os grooms só acompanham a cabeça no quadro seguinte.
    mundo = UES.get_game_world()
    heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0)
    yaw = float(sys.argv[2])
    heroi.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=yaw), True)
    unreal.GameplayStatics.get_player_controller(mundo, 0).set_control_rotation(unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    if len(sys.argv) > 3:
        g = '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron/Grooms/' + sys.argv[3]
        hair = next(c for c in heroi.get_meta_human_actor().get_components_by_class(unreal.GroomComponent) if c.get_name() == 'Hair')
        hair.set_binding_asset(EAL.load_asset(g + '_Binding'))
        hair.set_groom_asset(EAL.load_asset(g))
        r['cabelo'] = sys.argv[3]
    r['yaw'] = yaw
elif modo == 'jogo_foto':
    nome = sys.argv[2]
    ev = float(sys.argv[3]) if len(sys.argv) > 3 else -3.0
    mundo = UES.get_game_world()
    heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0)
    face = rosto(heroi.get_meta_human_actor())
    sock = 'FACIAL_C_FacialRoot' if face.does_socket_exist('FACIAL_C_FacialRoot') else 'head'
    cab = face.get_socket_location(sock)
    cab = unreal.Vector(cab.x, cab.y, cab.z + 3.0)
    r['arquivo'] = foto(mundo, posicionar_jogo(mundo, cab, ev), nome)
elif modo in ('jogo_fotos', 'jogo_expressoes'):
    prefixo = sys.argv[2]
    ev = float(sys.argv[3]) if len(sys.argv) > 3 else -3.0
    mundo = UES.get_game_world()
    heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0)
    mh = heroi.get_meta_human_actor()
    face = rosto(mh)
    r['arquivos'] = []
    vistas = (('frente', 180.0), ('45', 135.0), ('perfil', 90.0)) if modo == 'jogo_fotos' else (('expr', 165.0),)
    for nome, yaw in vistas:
        heroi.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=yaw), True)
        pc = unreal.GameplayStatics.get_player_controller(mundo, 0)
        pc.set_control_rotation(unreal.Rotator(roll=0, pitch=0, yaw=yaw))
        sock = 'FACIAL_C_FacialRoot' if face.does_socket_exist('FACIAL_C_FacialRoot') else 'head'
        cab = face.get_socket_location(sock)
        cab = unreal.Vector(cab.x, cab.y, cab.z + 3.0)
        sc = posicionar_jogo(mundo, cab, ev)
        if modo == 'jogo_fotos':
            r['arquivos'].append(foto(mundo, sc, '%s_%s' % (prefixo, nome)))
        else:
            for ex, caminho in EXPRESSOES.items():
                anim = EAL.load_asset(EXPR + caminho)
                face.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
                face.set_animation(anim)
                face.set_position(anim.get_play_length() * 0.5, False)
                face.set_play_rate(0.0)
                face.refresh_bone_transforms()
                r['arquivos'].append(foto(mundo, sc, '%s_%s' % (prefixo, ex)))
            face.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
    r['cabeca'] = [round(cab.x, 1), round(cab.y, 1), round(cab.z, 1)]
elif modo == 'montar':
    bp = sys.argv[2]
    mundo = abrir()
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == 'Estudio_MH':
            EAS.destroy_actor(a)
    classe = EAL.load_blueprint_class(bp)
    mh = EAS.spawn_actor_from_class(classe, unreal.Vector(0, 0, 0), unreal.Rotator(roll=0, pitch=0, yaw=90))
    mh.set_actor_label('Estudio_MH')
    LES.save_current_level()
    r['ok'] = True
else:
    prefixo = sys.argv[2]
    ev = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    mundo = abrir()
    mh = ator('Estudio_MH')
    face = rosto(mh)
    sock = 'FACIAL_C_FacialRoot' if face.does_socket_exist('FACIAL_C_FacialRoot') else 'head'
    cab = face.get_socket_location(sock)
    cab = unreal.Vector(cab.x, cab.y, cab.z + 3.0)
    sc = montar_luzes(cab, ev)
    r['cabeca'] = [round(cab.x, 1), round(cab.y, 1), round(cab.z, 1)]
    r['arquivos'] = []
    if modo == 'fotos':
        for nome, giro in (('frente', 0.0), ('45', -45.0), ('perfil', -90.0)):
            mh.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=90 + giro), False)
            r['arquivos'].append(foto(mundo, sc, '%s_%s' % (prefixo, nome)))
        mh.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=90), False)
    elif modo == 'expressoes':
        mh.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=90 + -15.0), False)
        r['erros'] = []
        for nome, caminho in EXPRESSOES.items():
            anim = EAL.load_asset(EXPR + caminho)
            if not anim:
                r['erros'].append('animação ausente: ' + nome)
                continue
            face.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
            face.set_animation(anim)
            face.set_position(anim.get_editor_property('sequence_length') * 0.5 if hasattr(anim, 'sequence_length') else anim.get_play_length() * 0.5, False)
            face.set_play_rate(0.0)
            face.refresh_bone_transforms()
            r['arquivos'].append(foto(mundo, sc, '%s_%s' % (prefixo, nome)))
        face.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
        mh.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=90), False)
print('MH_ESTUDIO ' + json.dumps(r, ensure_ascii=False))
