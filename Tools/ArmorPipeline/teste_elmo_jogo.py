"""Teste do elmo no herói JOGÁVEL (PIE do L_Eclipse_Mundo rodando; campo aberto: ez.IrPara 12889 -19420 160):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/teste_elmo_jogo.py [prefixo]
Callback de tick: herói parado; 0,3 s aperta H (ToggleHelmet: sem HelmetAnim o elmo só surge, materializando em
HelmetFormSeconds); 3,0 s aperta H de novo (evapora com NS_Kael_Elmo_Evaporar). Fotos de frente/3/4 da cabeça em cada
fase -> Docs/Evidencias/Kael_Elmo/<prefixo>_<NN>_<momento>.png. Registra a animação tocando (deve continuar a de parado:
sem movimento de mãos). Status em Saved/ArmorPipeline/movimento/status_elmo.json.
"""
import json
import os
import sys
import time

import unreal

PREFIXO = sys.argv[1] if len(sys.argv) > 1 else 'elmo_jogo'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SAIDA = RAIZ + 'Docs/Evidencias/Kael_Elmo'
STATUS = RAIZ + 'Saved/ArmorPipeline/movimento/status_elmo.json'
os.makedirs(os.path.dirname(STATUS), exist_ok=True)
os.makedirs(SAIDA, exist_ok=True)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
cam = next((x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D)
            if x.get_actor_label() in ('Teste_Camera', 'Teste_Camera_Heroi')), None)
if not cam:
    print('EZ_ELMO_JOGO ' + json.dumps({'erro': 'sem SceneCapture Teste_Camera no mapa'}))
    raise SystemExit
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_every_frame', False)
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
sc.set_editor_property('fov_angle', 35.0)
rt = unreal.RenderingLibrary.create_render_target2d(w, 900, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
sc.set_editor_property('texture_target', rt)
if h.is_helmet_on():          # começa sem elmo
    h.set_helmet_on(False) if hasattr(h, 'set_helmet_on') else h.toggle_helmet()
EVENTOS = [(0.3, 'H'), (0.45, 'inicio'), (0.75, 'formando'), (1.8, 'formado'), (3.0, 'H'), (3.15, 'evaporando'),
           (3.5, 'evaporando2'), (4.6, 'sem_elmo')]
st = {'t0': time.time(), 'fotos': [], 'quadros': 0, 'erro': None, 'fim': False, 'teclas': []}


def gravar():
    json.dump(st, open(STATUS, 'w', encoding='utf-8'), ensure_ascii=False)


def foto(nome):
    cabeca = h.get_actor_location() + unreal.Vector(0, 0, 72)
    pos = cabeca + h.get_actor_forward_vector() * 190.0 + h.get_actor_right_vector() * 70.0 + unreal.Vector(0, 0, 10)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, cabeca), True)
    sc.capture_scene()
    n = '%s_%02d_%s.png' % (PREFIXO, len(st['fotos']) + 1, nome)
    unreal.RenderingLibrary.export_render_target(w, rt, SAIDA, n)
    st['fotos'].append({'arquivo': n, 't': round(time.time() - st['t0'], 2), 'elmo': h.is_helmet_on(),
                        'trocando': h.is_helmet_swapping(), 'anim': h.get_current_anim_name()})


def tick(dt):
    try:
        t = time.time() - st['t0']
        st['quadros'] += 1
        while EVENTOS and t >= EVENTOS[0][0]:
            ev = EVENTOS.pop(0)[1]
            if ev == 'H':
                h.toggle_helmet()
                st['teclas'].append({'t': round(t, 2), 'elmo': h.is_helmet_on(), 'trocando': h.is_helmet_swapping(),
                                     'anim': h.get_current_anim_name()})
            else:
                foto(ev)
        if not EVENTOS:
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
print('EZ_ELMO_JOGO ' + json.dumps({'inicio': True, 'elmo': h.is_helmet_on(), 'anim': h.get_current_anim_name()}))
