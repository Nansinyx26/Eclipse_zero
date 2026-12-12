"""Fotografa poses de animações no corpo do Kael, NO PIE (o editor parado não avalia a pose), para escolher idles:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_anims.py pose <anim> <fração 0..1>
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_anims.py salvar <arquivo.png>
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_anims.py limpar
'pose' cria (uma vez) um SkeletalMeshActor com o kael_rig 4 m à frente do herói, no chão, e trava a animação no
instante pedido; 'salvar' (chamada seguinte: precisa de um quadro) captura de frente pela 'Teste_Camera'.
Anim: caminho completo ou nome em /Game/EclipseZero/Animations/Idles/Kael/. Caminho relativo = raiz do projeto.
Imprime FOTO_ANIMS {json}."""
import builtins
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero'
PASTA_IDLES = '/Game/EclipseZero/Animations/Idles/Kael/'
MALHA = '/Game/EclipseZero/Characters/Heroes/Kael/Rig/kael_rig/SkeletalMeshes/kael_rig'
EAL = unreal.EditorAssetLibrary
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
acao = sys.argv[1]
r = {}
comp = getattr(builtins, '_ez_pose_comp', None)
if comp is not None:
    try:
        comp.get_name()
    except Exception:
        comp = None
if acao == 'limpar':
    if comp:
        comp.destroy_component(comp)
    builtins._ez_pose_comp = None
elif acao == 'pose':
    h = unreal.GameplayStatics.get_player_pawn(w, 0)
    if comp is None:
        # componente novo no próprio herói, 4 m à frente, no chão (raiz = centro da cápsula)
        tf = unreal.Transform(unreal.Vector(400, 0, -92), unreal.Rotator(0, 0, 90), unreal.Vector(1, 1, 1))
        comp = h.add_component_by_class(unreal.SkeletalMeshComponent, False, tf, False)
        builtins._ez_pose_comp = comp
    comp.set_skeletal_mesh_asset(EAL.load_asset(MALHA))
    nome = sys.argv[2]
    anim = EAL.load_asset(nome if nome.startswith('/Game/') else PASTA_IDLES + nome)
    dur = unreal.AnimationLibrary.get_sequence_length(anim)
    comp.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    comp.set_animation(anim)
    comp.set_play_rate(0.0)
    comp.play(False)
    comp.set_position(dur * float(sys.argv[3]), False)
    r = {'anim': anim.get_name(), 'duracao_s': round(dur, 2), 't': round(dur * float(sys.argv[3]), 2)}
else:
    h = unreal.GameplayStatics.get_player_pawn(w, 0)
    cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D) if x.get_actor_label() == 'Teste_Camera')
    sc = cam.get_editor_property('capture_component2d')
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    alvo = comp.get_world_location() + unreal.Vector(0, 0, 95)
    pos = h.get_actor_location() + h.get_actor_forward_vector() * 60 + unreal.Vector(0, 0, 10)   # entre o herói e o ator
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
    sc.set_editor_property('fov_angle', 42.0)
    rt = unreal.RenderingLibrary.create_render_target2d(w, 600, 800, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    arq = sys.argv[2] if os.path.isabs(sys.argv[2]) else os.path.join(RAIZ, sys.argv[2])
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    unreal.RenderingLibrary.export_render_target(w, rt, os.path.dirname(arq), os.path.basename(arq))
    r = {'arquivo': arq}
print('FOTO_ANIMS ' + json.dumps(r, ensure_ascii=False))
