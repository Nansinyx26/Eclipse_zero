"""Teste da espada nas costas no herói JOGÁVEL (PIE do L_Eclipse_Mundo rodando, sol de frente):
    python -I Tools/UnrealRemote/ez_remote.py Tools/SwordHolster/teste_espada_costas_jogo.py [prefixo]
Callback de tick com o TEMPO DO JOGO (o editor em segundo plano roda a poucos fps): entrada de movimento real
(AddMovementInput -> CharacterMovement + animação), sem teletransporte:
  0-1 s parado · 1-3,5 s corrida para a frente · 3,5-5,5 s giro de 180° e corrida de volta · 5,5-8 s parada.
Em cada momento (parado, corrida, giro, parada, assentado) duas fotos com a SceneCapture do mapa: de trás e do lado direito
-> Docs/Evidencias/Kael_Espada/<prefixo>_<NN>_<momento>_<tras|lado>.png.
Mede também, a cada foto, o cabo e a ponta da espada no espaço do componente do corpo (pose animada) para conferir o encaixe.
Status em Saved/SwordHolster/status_espada_jogo.json. O callback se desliga sozinho no fim ou num erro.
"""
import json
import os
import sys
import time

import unreal

PREFIXO = sys.argv[1] if len(sys.argv) > 1 else 'espada_costas'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SAIDA = RAIZ + 'Docs/Evidencias/Kael_Espada'
STATUS = RAIZ + 'Saved/SwordHolster/status_espada_jogo.json'
os.makedirs(os.path.dirname(STATUS), exist_ok=True)
os.makedirs(SAIDA, exist_ok=True)
GS = unreal.GameplayStatics
ML = unreal.MathLibrary
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = GS.get_player_pawn(w, 0)
cam = next((x for x in GS.get_all_actors_of_class(w, unreal.SceneCapture2D)
            if x.get_actor_label() in ('Teste_Camera', 'Teste_Camera_Heroi')), None)
arma = next((c for c in h.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'WeaponVisual'), None)
if not cam or not arma:
    print('EZ_ESPADA_JOGO ' + json.dumps({'erro': 'sem SceneCapture Teste_Camera' if not cam else 'sem WeaponVisual'}))
    raise SystemExit
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_every_frame', False)
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
sc.set_editor_property('fov_angle', 40.0)
rt = unreal.RenderingLibrary.create_render_target2d(w, 900, 1200, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
sc.set_editor_property('texture_target', rt)
f0 = h.get_actor_forward_vector()
f0 = unreal.Vector(f0.x, f0.y, 0).normal()
FOTOS = [(0.6, 'parado'), (3.0, 'corrida'), (4.3, 'giro'), (6.0, 'parada'), (7.8, 'assentado')]
st = {'t0': GS.get_time_seconds(w), 'r0': time.time(), 'fotos': [], 'quadros': 0, 'erro': None, 'fim': False}


def gravar():
    json.dump(st, open(STATUS, 'w', encoding='utf-8'), ensure_ascii=False)


def medir():
    pai = arma.get_attach_parent()
    comp = ML.make_relative_transform(arma.get_world_transform(), pai.get_world_transform())
    cabo = comp.translation
    ponta = ML.transform_location(comp, unreal.Vector(87.71, 0, 0))
    return {'pai': pai.get_name(), 'socket': str(arma.get_attach_socket_name()),
            'cabo': [round(cabo.x, 1), round(cabo.y, 1), round(cabo.z, 1)],
            'ponta': [round(ponta.x, 1), round(ponta.y, 1), round(ponta.z, 1)]}


def foto(nome):
    centro = h.get_actor_location() + unreal.Vector(0, 0, 35)
    fw = h.get_actor_forward_vector()
    fw = unreal.Vector(fw.x, fw.y, 0).normal()
    reg = {'momento': nome, 't_jogo': round(GS.get_time_seconds(w) - st['t0'], 2), 'vel': round(h.get_velocity().length()),
           'yaw': round(h.get_actor_rotation().yaw), 'espada': medir(), 'arquivos': []}
    for lado, d in (('tras', fw * -1.0), ('lado', h.get_actor_right_vector())):
        pos = centro + d * 300.0 + unreal.Vector(0, 0, 25)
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
        while FOTOS and t >= FOTOS[0][0]:
            foto(FOTOS.pop(0)[1])
        if not FOTOS or time.time() - st['r0'] > 600:
            st['fim'] = True
            gravar()
            unreal.unregister_slate_post_tick_callback(handle)
    except Exception as e:     # noqa: BLE001
        st['erro'] = str(e)[:300]
        st['fim'] = True
        gravar()
        unreal.unregister_slate_post_tick_callback(handle)


gravar()
handle = unreal.register_slate_post_tick_callback(tick)
print('EZ_ESPADA_JOGO ' + json.dumps({'inicio': True, 'prefixo': PREFIXO, 'espada': medir()}))
