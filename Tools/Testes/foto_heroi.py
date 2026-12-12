"""Foto do herói inteiro (ou de uma parte) no PIE com a Teste_Camera, em dois passos (como foto_arma.py):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_heroi.py mirar <dist_cm> <lado> [alvo] [fov]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_heroi.py salvar <arquivo.png>
lado: frente | tras | dir | esq | frente_dir | tras_dir | tras_esq ...  (relativo à frente do herói)
alvo: corpo (padrão: meio do corpo) | cabeca | mao_r | mao_l | costas | arma | pes  (posição de osso do corpo do MetaHuman)
Imprime FOTO_HEROI {json} com a posição da arma e das mãos em relação ao herói (cm, espaço do ator).
"""
import builtins
import json
import os
import sys

import unreal

a = sys.argv[1:]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
cam = next((x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D)
            if x.get_actor_label() in ('Teste_Camera', 'Teste_Camera_Heroi')), None)
if not cam:   # mapa sem a câmera de fotos: cria uma só no mundo do PIE (some ao parar o PIE; o mapa não muda)
    cam = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.SceneCapture2D, unreal.Transform())
    cam = unreal.GameplayStatics.finish_spawning_actor(cam, unreal.Transform())
    cam.set_actor_label('Teste_Camera_Heroi')
    cam.get_editor_property('capture_component2d').set_editor_property('capture_every_frame', False)
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
corpo = None
mh = None
for c in h.get_components_by_class(unreal.ChildActorComponent):
    mh = c.get_editor_property('child_actor')
if mh:
    corpo = next((c for c in mh.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body'), None)
corpo = corpo or h.get_editor_property('mesh')
T = h.get_actor_transform()


def local(p):
    v = T.inverse_transform_location(p)
    return [round(v.x, 1), round(v.y, 1), round(v.z, 1)]


r = {'anim': h.get_current_anim_name(), 'arma_na_mao': h.is_weapon_drawn()}
arma = next((c for c in h.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'WeaponVisual'), None)
if arma and arma.is_visible():
    r['arma'] = {'malha': arma.get_editor_property('static_mesh').get_name() if arma.get_editor_property('static_mesh') else None,
                 'preso_em': str(arma.get_attach_socket_name()), 'pos_local': local(arma.get_world_location())}
for o in ('hand_r', 'hand_l', 'head', 'spine_05', 'pelvis'):
    r[o] = local(corpo.get_socket_location(o))
if a[0] == 'mirar':
    dist = float(a[1])
    lado = a[2] if len(a) > 2 else 'frente'
    alvo = a[3] if len(a) > 3 else 'corpo'
    fov = float(a[4]) if len(a) > 4 else 40.0
    ossos = {'cabeca': 'head', 'mao_r': 'hand_r', 'mao_l': 'hand_l', 'costas': 'spine_04', 'pes': 'ball_l'}
    if alvo == 'arma' and arma:
        centro = arma.get_world_location()
    elif alvo in ossos:
        centro = corpo.get_socket_location(ossos[alvo])
    else:
        centro = (corpo.get_socket_location('head') + corpo.get_socket_location('ball_l')) * 0.5
    f, d = h.get_actor_forward_vector(), h.get_actor_right_vector()
    v = unreal.Vector(0, 0, 0)
    for parte in lado.split('_'):
        v = v + {'dir': d, 'esq': d * -1.0, 'tras': f * -1.0, 'frente': f}[parte]
    v = v.normal()
    pos = centro + v * dist + unreal.Vector(0, 0, dist * 0.12)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, centro), True)
    sc.set_editor_property('fov_angle', fov)
    rt = unreal.RenderingLibrary.create_render_target2d(w, 900, 1200, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    builtins._ez_foto_heroi = rt
else:
    sc.capture_scene()
    arq = a[1] if os.path.isabs(a[1]) else unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + a[1]
    d_, n_ = os.path.split(arq)
    os.makedirs(d_, exist_ok=True)
    unreal.RenderingLibrary.export_render_target(w, builtins._ez_foto_heroi, d_, n_)
    r['arquivo'] = a[1]
print('FOTO_HEROI ' + json.dumps(r))
