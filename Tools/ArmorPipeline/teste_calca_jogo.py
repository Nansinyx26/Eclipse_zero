"""Calça × tassets no herói JOGÁVEL (brief P1 "saia/tassets atravessam as coxas"); PIE do L_Eclipse_Mundo rodando:
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/teste_calca_jogo.py [prefixo]
Callback de tick com o TEMPO DO JOGO: 0-1 s parado · 1-3,5 s corrida · 3,5-5,5 s giro e corrida de volta · 5,5-8 s parada.
1) Fotos de perto das coxas (frente e lado direito) em parado, corrida A/B, giro, parada ->
   Docs/Evidencias/Kael_Calca/<prefixo>_<NN>_<momento>_<frente|lado>.png
2) POSE REAL de todos os ossos do corpo (espaço do componente, já com os ossos corretivos do ABP_Body_PostProcess) em todo
   quadro de 0,5 s a 6,5 s -> Saved/ArmorPipeline/calca/<prefixo>_poses.json, mais a pose de referência da malha do corpo.
   O Blender (medir_calca_pose.py) aplica essas matrizes nas peças (skinning linear, igual à Unreal) e mede a penetração.
Status em Saved/ArmorPipeline/calca/status.json. O callback se desliga sozinho no fim ou num erro.
"""
import json
import os
import sys
import time

import unreal

PREFIXO = sys.argv[1] if len(sys.argv) > 1 else 'calca'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SAIDA = RAIZ + 'Docs/Evidencias/Kael_Calca'
DIR = RAIZ + 'Saved/ArmorPipeline/calca/'
STATUS = DIR + 'status.json'
POSES = DIR + PREFIXO + '_poses.json'
CORPO = '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh'
os.makedirs(SAIDA, exist_ok=True)
os.makedirs(DIR, exist_ok=True)
GS = unreal.GameplayStatics
ML = unreal.MathLibrary
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = GS.get_player_pawn(w, 0)
cam = next((x for x in GS.get_all_actors_of_class(w, unreal.SceneCapture2D)
            if x.get_actor_label() in ('Teste_Camera', 'Teste_Camera_Heroi')), None)
arma = next((c for c in h.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'WeaponVisual'), None)
corpo = arma.get_attach_parent() if arma else None          # a espada guardada fica no corpo (GetAnimMesh)
if not cam or not corpo:
    print('EZ_CALCA_JOGO ' + json.dumps({'erro': 'sem SceneCapture' if not cam else 'sem corpo'}))
    raise SystemExit
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_every_frame', False)
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
sc.set_editor_property('fov_angle', 40.0)
rt = unreal.RenderingLibrary.create_render_target2d(w, 900, 1200, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
sc.set_editor_property('texture_target', rt)
OSSOS = [str(corpo.get_bone_name(i)) for i in range(corpo.get_num_bones())]
f0 = h.get_actor_forward_vector()
f0 = unreal.Vector(f0.x, f0.y, 0).normal()
FOTOS = [(0.6, 'parado'), (2.2, 'corridaA'), (2.6, 'corridaB'), (4.3, 'giro'), (6.0, 'parada')]
st = {'t0': GS.get_time_seconds(w), 'r0': time.time(), 'fotos': [], 'quadros': 0, 'poses': 0, 'erro': None, 'fim': False}
poses = {'ossos': OSSOS, 'corpo_componente': corpo.get_name(), 'quadros': []}


def tf(t):
    p, q, s = t.translation, t.rotation, t.scale3d
    return [round(p.x, 4), round(p.y, 4), round(p.z, 4), round(q.x, 6), round(q.y, 6), round(q.z, 6), round(q.w, 6),
            round(s.x, 4), round(s.y, 4), round(s.z, 4)]


# pose de referência da malha do corpo (o mesmo cálculo de ue_sockets_corpo.py)
mod = unreal.SkeletonModifier()
mod.set_skeletal_mesh(corpo.get_skeletal_mesh_asset())   # no PIE o EditorAssetLibrary.load_asset volta None
poses['ref'] = [tf(mod.get_bone_transform(n, True)) for n in OSSOS]
if all(abs(r[2]) < 1e-3 for r in poses['ref'][:3]) and abs(poses['ref'][OSSOS.index('pelvis')][2]) < 1e-3:
    print('EZ_CALCA_JOGO ' + json.dumps({'erro': 'pose de referencia vazia'}))
    raise SystemExit


def gravar():
    json.dump(st, open(STATUS, 'w', encoding='utf-8'), ensure_ascii=False)


def pose(t):
    poses['quadros'].append({'t': round(t, 3), 'vel': round(h.get_velocity().length()),
                             'm': [tf(corpo.get_socket_transform(n, unreal.RelativeTransformSpace.RTS_COMPONENT)) for n in OSSOS]})
    st['poses'] += 1


def foto(nome):
    centro = h.get_actor_location() + unreal.Vector(0, 0, -38)   # quadril e coxas
    fw = h.get_actor_forward_vector()
    fw = unreal.Vector(fw.x, fw.y, 0).normal()
    reg = {'momento': nome, 't_jogo': round(GS.get_time_seconds(w) - st['t0'], 2), 'vel': round(h.get_velocity().length()),
           'arquivos': []}
    for lado, d in (('frente', fw), ('lado', h.get_actor_right_vector())):
        pos = centro + d * 140.0 + unreal.Vector(0, 0, 4)
        cam.set_actor_location(pos, False, True)
        cam.set_actor_rotation(ML.find_look_at_rotation(pos, centro), True)
        sc.capture_scene()
        n = '%s_%02d_%s_%s.png' % (PREFIXO, len(st['fotos']) + 1, nome, lado)
        unreal.RenderingLibrary.export_render_target(w, rt, SAIDA, n)
        reg['arquivos'].append(n)
    st['fotos'].append(reg)
    gravar()


def tick(dt):
    try:
        t = GS.get_time_seconds(w) - st['t0']
        st['quadros'] += 1
        if 1.0 <= t < 3.5:
            h.add_movement_input(f0, 1.0)
        elif 3.5 <= t < 5.5:
            h.add_movement_input(f0 * -1.0, 1.0)
        if 0.5 <= t <= 6.5:
            pose(t)
        while FOTOS and t >= FOTOS[0][0]:
            foto(FOTOS.pop(0)[1])
        if (not FOTOS and t > 6.5) or time.time() - st['r0'] > 900:
            json.dump(poses, open(POSES, 'w', encoding='utf-8'))
            st['fim'] = True
            st['arquivo_poses'] = POSES
            gravar()
            unreal.unregister_slate_post_tick_callback(handle)
    except Exception as e:     # noqa: BLE001
        st['erro'] = str(e)[:300]
        st['fim'] = True
        gravar()
        unreal.unregister_slate_post_tick_callback(handle)


gravar()
handle = unreal.register_slate_post_tick_callback(tick)
print('EZ_CALCA_JOGO ' + json.dumps({'inicio': True, 'prefixo': PREFIXO, 'ossos': len(OSSOS), 'corpo': corpo.get_name()}))
