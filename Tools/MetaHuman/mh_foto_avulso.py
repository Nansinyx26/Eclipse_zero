"""Fotos de um MetaHuman avulso no estúdio, com o PIE rodando (grooms só renderizam no PIE):
    1) editor:  python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_foto_avulso.py colocar <Blueprint>
    2) Tools/Testes/pie.py iniciar   (com L_Estudio_Retrato aberto)
    3) PIE:     python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_foto_avulso.py girar <yaw>
    4) PIE:     python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_foto_avulso.py foto <nome> [rosto|corpo] [ev]
    PIE:        ... mh_foto_avulso.py comprimento <escala>   (comprimento do cabelo, teste)
'colocar' abre /Game/EclipseZero/Maps/L_Estudio_Retrato e põe o Blueprint como ator 'Estudio_Avulso' em (0, 400, 0),
longe do início do jogador. Girar e fotografar vão em chamadas separadas (os grooms acompanham no quadro seguinte).
yaw 90 = olhando para a câmera (-X). Luzes e câmera do estúdio (Estudio_*) são reposicionadas em volta da cabeça.
Arquivos: Docs/Evidencias/Kael_Rosto/<nome>.png. Imprime MH_AVULSO {json}.
"""
import json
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
POS = unreal.Vector(0, 400, 0)


def achar(mundo, rotulo, classe=unreal.Actor):
    for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, classe):
        if a.get_actor_label() == rotulo:
            return a
    return None


if modo == 'colocar':
    mundo = UES.get_editor_world()
    if mundo.get_path_name().split('.')[0] != NIVEL:
        LES.load_level(NIVEL)
        mundo = UES.get_editor_world()
    velho = achar(mundo, 'Estudio_Avulso')
    if velho:
        EAS.destroy_actor(velho)
    a = EAS.spawn_actor_from_class(EAL.load_blueprint_class(sys.argv[2]), POS, unreal.Rotator(roll=0, pitch=0, yaw=90))
    a.set_actor_label('Estudio_Avulso')
    LES.save_current_level()
    r['ok'] = True
elif modo == 'girar':
    mundo = UES.get_game_world()
    a = achar(mundo, 'Estudio_Avulso')
    a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=float(sys.argv[2])), True)
    r['yaw'] = float(sys.argv[2])
elif modo == 'comprimento':
    # escala do comprimento do cabelo (GroomComponent 'Hair'): 1 = original; < 1 encurta a partir da raiz
    mundo = UES.get_game_world()
    a = achar(mundo, 'Estudio_Avulso')
    h = next(c for c in a.get_components_by_class(unreal.GroomComponent) if c.get_name() == 'Hair')
    h.set_hair_length_scale_enable(True)
    h.set_hair_length_scale(float(sys.argv[2]))
    r['escala'] = float(sys.argv[2])
    r['ativo'] = h.get_is_hair_length_scale_enabled()
elif modo == 'vestir':
    # peças com esqueleto (SkeletalMesh no metahuman_base_skel) presas ao corpo e seguindo-o por leader pose;
    # 'esconder_roupa' esconde a roupa padrão do Creator (Torso/Legs/Feet/Outfits)
    mundo = UES.get_game_world()
    a = achar(mundo, 'Estudio_Avulso')
    corpo = next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body')
    r['pecas'] = []
    for caminho in sys.argv[2:]:
        if caminho == 'esconder_roupa':
            for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
                if c.get_name() not in ('Body', 'Face') and not c.get_name().startswith('EZ_'):
                    c.set_visibility(False, True)
                    r.setdefault('escondidos', []).append(c.get_name())
            continue
        sk = unreal.load_asset(caminho)   # EditorAssetLibrary.load_asset devolve None com o PIE rodando
        # add_component_by_class cria E registra (o construtor Python não registra: o componente não renderiza)
        comp = a.add_component_by_class(unreal.SkeletalMeshComponent, False, unreal.Transform(), False)
        if hasattr(comp, 'set_skeletal_mesh_asset'):
            comp.set_skeletal_mesh_asset(sk)
        else:
            comp.set_skinned_asset_and_update(sk)
        comp.attach_to_component(corpo, '', unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET,
                                 unreal.AttachmentRule.SNAP_TO_TARGET, False)
        comp.set_leader_pose_component(corpo)
        r['pecas'].append(sk.get_name())
elif modo == 'animar':
    # animação no corpo (nó único); '-' volta ao Animation Blueprint
    mundo = UES.get_game_world()
    a = achar(mundo, 'Estudio_Avulso')
    corpo = next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body')
    # Só neste PIE (os assets não mudam):
    # - Body/Face vêm com OnlyTickPoseWhenRendered: garante a pose mesmo se o viewport do PIE não mostra o ator;
    # - peças seguidoras (EZ_*) sem tecido usam os limites do corpo: com os próprios, ficam presos na pose de
    #   referência e o Nanite corta metade da peça nos closes (mesma correção do AEZHeroCharacter::SetupArmorPieces).
    # ATENÇÃO: com o editor MINIMIZADO o mundo do PIE não avança (tempo 0) e nada disso tem efeito.
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_name() in ('Body', 'Face'):
            c.set_editor_property('visibility_based_anim_tick_option',
                                  unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
        elif c.get_name().startswith('EZ_'):
            sk = c.get_skeletal_mesh_asset()
            if sk and not len(sk.get_editor_property('mesh_clothing_assets')):
                c.set_editor_property('use_bounds_from_leader_pose_component', True)
                c.set_editor_property('bounds_scale', 1.15)
    if sys.argv[2] == '-':
        corpo.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
    else:
        anim = unreal.load_asset(sys.argv[2])
        corpo.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        corpo.set_animation(anim)
        corpo.play(True)
        if len(sys.argv) > 3:      # congela num quadro (fração 0..1 da duração)
            corpo.set_position(anim.get_play_length() * float(sys.argv[3]), False)
            corpo.set_play_rate(0.0)
    r['anim'] = sys.argv[2]
elif modo == 'foto':
    nome = sys.argv[2]
    tipo = sys.argv[3] if len(sys.argv) > 3 else 'rosto'
    ev = float(sys.argv[4]) if len(sys.argv) > 4 else -3.0
    mundo = UES.get_game_world()
    a = achar(mundo, 'Estudio_Avulso')
    face = next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Face')
    sock = 'FACIAL_C_FacialRoot' if face.does_socket_exist('FACIAL_C_FacialRoot') else 'head'
    cab = face.get_socket_location(sock)
    cab = unreal.Vector(cab.x, cab.y, cab.z + 3.0)
    if tipo == 'pes':                        # close dos pés/botas
        alvo = unreal.Vector(cab.x, cab.y, 12.0)
        dist, fov, w, h = 120.0, 28.0, 1400, 900
    elif tipo == 'corpo':
        alvo = unreal.Vector(cab.x, cab.y, cab.z * 0.5)
        dist, fov, w, h = 330.0, 28.0, 900, 1500
    elif tipo == 'tronco':                   # close do peito/ombros (placas rígidas)
        alvo = unreal.Vector(cab.x, cab.y, cab.z - 38.0)
        dist, fov, w, h = 190.0, 28.0, 1200, 1200
    elif tipo == 'pernas':                   # close de joelhos/canos das botas
        alvo = unreal.Vector(cab.x, cab.y, 45.0)
        dist, fov, w, h = 190.0, 28.0, 1200, 1200
    else:
        alvo, dist, fov, w, h = cab, 75.0, 28.0, 1200, 1500
    for rot, off in (('Estudio_Principal', (-70, -55, 45)), ('Estudio_Preenchimento', (-80, 70, 5)), ('Estudio_Recorte', (55, 60, 55))):
        luz = achar(mundo, rot, unreal.SpotLight)
        k = dist / 75.0 if tipo in ('corpo', 'tronco', 'pernas') else 1.0
        loc = alvo + unreal.Vector(off[0] * k, off[1] * k, off[2] * k)
        luz.set_actor_location(loc, False, True)
        luz.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(alvo - loc), True)
        if tipo in ('corpo', 'tronco', 'pernas'):
            luz.spot_light_component.set_attenuation_radius(3000.0)
            luz.spot_light_component.set_outer_cone_angle(40.0)
    c = achar(mundo, 'Estudio_Camera', unreal.SceneCapture2D)
    c.set_actor_location(alvo + unreal.Vector(-dist, 0, 0), False, True)
    c.set_actor_rotation(unreal.Rotator(), True)
    sc = c.get_editor_property('capture_component2d')
    sc.set_editor_property('fov_angle', fov)
    pp = achar(mundo, 'Estudio_Pos', unreal.PostProcessVolume)
    s = pp.get_editor_property('settings')
    s.set_editor_property('auto_exposure_bias', ev)
    pp.set_editor_property('settings', s)
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, w, h, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    sc.capture_scene()
    os.makedirs(SAIDA, exist_ok=True)
    unreal.RenderingLibrary.export_render_target(mundo, rt, SAIDA, nome + '.png')
    r['arquivo'] = SAIDA + '/' + nome + '.png'
    r['cabeca'] = [round(cab.x, 1), round(cab.y, 1), round(cab.z, 1)]
print('MH_AVULSO ' + json.dumps(r, ensure_ascii=False))
