"""Teste do manto em movimento no herói JOGÁVEL (PIE do L_Eclipse_Mundo rodando; campo aberto: ez.IrPara 12889 -19420 160):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/teste_manto_jogo.py [prefixo]
Callback de tick: entrada de movimento REAL (AddMovementInput -> CharacterMovement + animação de corrida), sem teletransporte:
  0-2,5 s corrida para a frente · 2,5-4,5 s giro de 180° e corrida de volta · 4,5-7 s parada brusca (balanço e assentamento).
Fotos de lado (SceneCapture que acompanha o herói, lado direito do movimento): corrida, giro, parada, assentado ->
Docs/Evidencias/Kael_Tecido/<prefixo>_<NN>_<momento>.png e a folha <prefixo>_folha.png não é montada aqui (usar montar.py).
Status em Saved/ArmorPipeline/movimento/status_jogo.json. O callback se desliga sozinho no fim ou num erro.
"""
import json
import os
import sys
import time

import unreal

PREFIXO = sys.argv[1] if len(sys.argv) > 1 else 'manto_jogo'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SAIDA = RAIZ + 'Docs/Evidencias/Kael_Tecido'
STATUS = RAIZ + 'Saved/ArmorPipeline/movimento/status_jogo.json'
os.makedirs(os.path.dirname(STATUS), exist_ok=True)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
cam = next((x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D)
            if x.get_actor_label() in ('Teste_Camera', 'Teste_Camera_Heroi')), None)   # a câmera de fotos do mapa
if not cam:
    print('EZ_MANTO_JOGO ' + json.dumps({'erro': 'sem SceneCapture Teste_Camera no mapa'}))
    raise SystemExit
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_every_frame', False)
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
sc.set_editor_property('fov_angle', 45.0)
rt = unreal.RenderingLibrary.create_render_target2d(w, 900, 1200, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
sc.set_editor_property('texture_target', rt)
f0 = h.get_actor_forward_vector()
f0 = unreal.Vector(f0.x, f0.y, 0).normal()
FOTOS = [(2.0, 'corrida'), (3.3, 'giro'), (5.0, 'parada'), (6.8, 'assentado')]
st = {'t0': time.time(), 'fotos': [], 'quadros': 0, 'erro': None, 'fim': False}


def gravar():
    json.dump(st, open(STATUS, 'w', encoding='utf-8'), ensure_ascii=False)


def foto(nome):
    centro = h.get_actor_location() + unreal.Vector(0, 0, 10)
    d = h.get_actor_right_vector()
    pos = centro + d * 380.0 + unreal.Vector(0, 0, 40)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, centro), True)
    sc.capture_scene()
    n = '%s_%02d_%s.png' % (PREFIXO, len(st['fotos']) + 1, nome)
    unreal.RenderingLibrary.export_render_target(w, rt, SAIDA, n)
    st['fotos'].append({'arquivo': n, 't': round(time.time() - st['t0'], 2), 'vel': round(h.get_velocity().length()),
                        'yaw': round(h.get_actor_rotation().yaw)})


def tick(dt):
    try:
        t = time.time() - st['t0']
        st['quadros'] += 1
        if t < 2.5:
            h.add_movement_input(f0, 1.0)
        elif t < 4.5:
            h.add_movement_input(f0 * -1.0, 1.0)
        while FOTOS and t >= FOTOS[0][0]:
            foto(FOTOS.pop(0)[1])
        if t > 7.2 or not FOTOS:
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
print('EZ_MANTO_JOGO ' + json.dumps({'inicio': True, 'prefixo': PREFIXO, 'pos': [round(v) for v in (h.get_actor_location().x, h.get_actor_location().y)]}))
