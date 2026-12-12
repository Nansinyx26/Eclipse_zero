"""Pose de uma animação no corpo do Kael, no MUNDO DO EDITOR (PIE parado), para escolher idles:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_pose_editor.py pose <anim> <fração 0..1> [mao|costas]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_pose_editor.py salvar <arquivo.png>
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_pose_editor.py limpar     ← obrigatório no fim
'pose' cria (uma vez) um SkeletalMeshActor 'EZ_Pose' no chão do início (Carmesin), liga a atualização da animação no
editor e trava a animação no instante pedido; 'salvar' (chamada seguinte, depois de um quadro do editor) captura de
frente pela 'Teste_Camera' ('salvar <arq> tras|lado' muda o lado). Com mao/costas, a espada da ficha DA_Hero_Kael_MH
fica presa no osso e no encaixe que o jogo usa (WeaponHand*/WeaponBack*). Caminho relativo = raiz do projeto. Imprime FOTO_POSE {json}."""
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero'
PASTA_IDLES = '/Game/EclipseZero/Animations/Idles/Kael/'
MALHA = '/Game/EclipseZero/Characters/Heroes/Kael/Rig/kael_rig/SkeletalMeshes/kael_rig'
EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acao = sys.argv[1]
r = {}
ator = next((a for a in ATORES.get_all_level_actors() if a.get_actor_label() == 'EZ_Pose'), None)
for velho in [a for a in ATORES.get_all_level_actors() if a.get_actor_label() == 'EZ_Pose_Arma']:
    ATORES.destroy_actor(velho)
X, Y = 27080.0, -46920.0
if acao == 'limpar':
    # SEMPRE rodar no fim: o PIE copia o mundo do editor, e o boneco 'EZ_Pose' (Kael com a cabeça original) e a
    # câmera apareceram no jogo do usuário, no ponto de início (2026-11-28)
    if ator:
        ATORES.destroy_actor(ator)
    cam = next((a for a in ATORES.get_all_level_actors() if a.get_actor_label() == 'Teste_Camera'), None)
    if cam:
        cam.set_actor_location(unreal.Vector(X, Y, 6170.0 - 5000.0), False, True)   # 50 m abaixo do início
    r = {'limpo': True}
elif acao == 'pose':
    # ator novo a cada pose: o editor só avalia a 1ª animação de um componente (as seguintes repetiam a mesma pose)
    z = None
    if ator is not None:
        z = ator.get_actor_location().z
        ATORES.destroy_actor(ator)
    if z is None:
        hit = unreal.SystemLibrary.line_trace_single(mundo, unreal.Vector(X, Y, 100000), unreal.Vector(X, Y, -100000),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        z = hit.to_tuple()[4].z if hit else 6170.0
    ator = ATORES.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(X, Y, z), unreal.Rotator(0, 0, 0))
    ator.set_actor_label('EZ_Pose')
    ator.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0), False)   # frente (+Y do GLB) para −Y, lado do sol
    comp = ator.skeletal_mesh_component
    # malha da ficha (a do jogo); sem ficha, o kael_rig
    da = EAL.load_asset('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH')
    comp.set_skeletal_mesh_asset(da.get_editor_property('skeletal_mesh') or EAL.load_asset(MALHA))
    comp.set_update_animation_in_editor(True)
    nome = sys.argv[2]
    anim = EAL.load_asset(nome if nome.startswith('/Game/') else PASTA_IDLES + nome)
    dur = unreal.AnimationLibrary.get_sequence_length(anim)
    comp.override_animation_data(anim, False, False, dur * float(sys.argv[3]), 0.0)
    r = {'anim': anim.get_name(), 'duracao_s': round(dur, 2)}
    if len(sys.argv) > 4 and sys.argv[4] in ('mao', 'costas'):
        da = EAL.load_asset('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH')
        sm = da.get_editor_property('weapon_mesh').load_synchronous() if hasattr(da.get_editor_property('weapon_mesh'), 'load_synchronous') else da.get_editor_property('weapon_mesh')
        mao = sys.argv[4] == 'mao'
        osso = da.get_editor_property('weapon_hand_bone' if mao else 'weapon_back_bone')
        rel_t = da.get_editor_property('weapon_hand_transform' if mao else 'weapon_back_transform')
        arma = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, ator.get_actor_location())
        arma.set_actor_label('EZ_Pose_Arma')
        arma.static_mesh_component.set_static_mesh(sm)
        arma.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        arma.attach_to_component(comp, osso, unreal.AttachmentRule.KEEP_RELATIVE, unreal.AttachmentRule.KEEP_RELATIVE,
                                 unreal.AttachmentRule.KEEP_RELATIVE, False)
        arma.root_component.set_relative_transform(rel_t, False, False)
        r['arma'] = '%s em %s' % (sm.get_name() if sm else None, osso)
else:
    cam = next(a for a in ATORES.get_all_level_actors() if a.get_actor_label() == 'Teste_Camera')
    sc = cam.get_editor_property('capture_component2d')
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    base = ator.get_actor_location()
    alvo = base + unreal.Vector(0, 0, 100)
    lado = sys.argv[3] if len(sys.argv) > 3 else 'frente'
    if lado.startswith('mao'):                       # de perto na mão direita (mao, mao2 = do outro lado)
        alvo = ator.skeletal_mesh_component.get_socket_location('middle_01_r')
        pos = alvo + {'mao': unreal.Vector(0, -70, 10), 'mao2': unreal.Vector(0, 70, 10), 'mao3': unreal.Vector(75, -25, 20),
                      'mao4': unreal.Vector(-75, -25, 20), 'mao5': unreal.Vector(20, -30, 75)}.get(lado, unreal.Vector(0, -70, 10))
        sc.set_editor_property('fov_angle', 35.0)
    else:
        pos = None
    pos = pos or base + {'frente': unreal.Vector(0, -380, 120), 'tras': unreal.Vector(0, 380, 120),
                  'lado': unreal.Vector(-380, 0, 120), 'lado2': unreal.Vector(380, 0, 120)}.get(lado, unreal.Vector(0, -380, 120))   # ator girado 180°: a frente fica para −Y, iluminada
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
    if not lado.startswith('mao'):
        sc.set_editor_property('fov_angle', 40.0)
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, 600, 800, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    arq = sys.argv[2] if os.path.isabs(sys.argv[2]) else os.path.join(RAIZ, sys.argv[2])
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    unreal.RenderingLibrary.export_render_target(mundo, rt, os.path.dirname(arq), os.path.basename(arq))
    r = {'arquivo': arq}
print('FOTO_POSE ' + json.dumps(r, ensure_ascii=False))
