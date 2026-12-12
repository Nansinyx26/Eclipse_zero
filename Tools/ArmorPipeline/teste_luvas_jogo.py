"""Teste das luvas (mão MetaHuman + luva) no herói JOGÁVEL (PIE do L_Eclipse_Mundo rodando; campo aberto):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/teste_luvas_jogo.py [prefixo]
Callback de tick: 0,4 s mão aberta (parado) · 0,8 s saca a espada (ToggleSword: mão fecha no cabo = punho) ·
2,6 s golpe leve (EZCombatComponent.InputLight) · 5,0 s guarda. Fotos de perto da mão direita (e esquerda no início),
mirando o osso hand_r/hand_l do corpo animado -> Docs/Evidencias/Kael_Luvas/<prefixo>_<NN>_<momento>.png.
Status em Saved/ArmorPipeline/movimento/status_luvas.json.
"""
import json
import os
import sys
import time

import unreal

PREFIXO = sys.argv[1] if len(sys.argv) > 1 else 'luvas_jogo'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SAIDA = RAIZ + 'Docs/Evidencias/Kael_Luvas'
STATUS = RAIZ + 'Saved/ArmorPipeline/movimento/status_luvas.json'
os.makedirs(os.path.dirname(STATUS), exist_ok=True)
os.makedirs(SAIDA, exist_ok=True)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
corpo = h.get_anim_mesh()
combate = h.get_component_by_class(unreal.EZCombatComponent)
cam = next((x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D)
            if x.get_actor_label() in ('Teste_Camera', 'Teste_Camera_Heroi')), None)
if not cam or not corpo:
    print('EZ_LUVAS_JOGO ' + json.dumps({'erro': 'sem câmera de teste ou corpo animado'}))
    raise SystemExit
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_every_frame', False)
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
sc.set_editor_property('fov_angle', 38.0)
rt = unreal.RenderingLibrary.create_render_target2d(w, 900, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
sc.set_editor_property('texture_target', rt)
EVENTOS = [(0.4, 'foto', 'aberta_dir', 'hand_r', 1), (0.5, 'foto', 'aberta_esq', 'hand_l', -1), (0.8, 'sacar', '', '', 0),
           (2.3, 'foto', 'empunhando', 'hand_r', 1), (2.6, 'golpe', '', '', 0), (2.85, 'foto', 'golpe1', 'hand_r', 1),
           (3.3, 'foto', 'golpe2', 'hand_r', 1), (5.0, 'sacar', '', '', 0), (6.8, 'foto', 'guardou', 'hand_r', 1)]
st = {'t0': time.time(), 'fotos': [], 'quadros': 0, 'erro': None, 'fim': False, 'acoes': []}


def gravar():
    json.dump(st, open(STATUS, 'w', encoding='utf-8'), ensure_ascii=False)


def foto(nome, osso, lado):
    mao = corpo.get_socket_location(osso)
    # de frente e um pouco para fora (o manto e as abas ficam atrás/do lado e cobriam a mão)
    pos = mao + h.get_actor_forward_vector() * 230.0 + h.get_actor_right_vector() * (45.0 * lado) + unreal.Vector(0, 0, 35)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, mao), True)
    sc.capture_scene()
    n = '%s_%02d_%s.png' % (PREFIXO, len(st['fotos']) + 1, nome)
    unreal.RenderingLibrary.export_render_target(w, rt, SAIDA, n)
    st['fotos'].append({'arquivo': n, 't': round(time.time() - st['t0'], 2), 'anim': h.get_current_anim_name()})


def tick(dt):
    try:
        t = time.time() - st['t0']
        st['quadros'] += 1
        while EVENTOS and t >= EVENTOS[0][0]:
            _, acao, nome, osso, lado = EVENTOS.pop(0)
            if acao == 'foto':
                foto(nome, osso, lado)
            elif acao == 'sacar':
                h.toggle_sword()
                st['acoes'].append({'t': round(t, 2), 'acao': 'espada', 'anim': h.get_current_anim_name()})
            elif acao == 'golpe':
                ok = combate.input_light() if combate else None
                st['acoes'].append({'t': round(t, 2), 'acao': 'golpe', 'ok': ok, 'anim': h.get_current_anim_name()})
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
print('EZ_LUVAS_JOGO ' + json.dumps({'inicio': True, 'pecas': h.get_armor_piece_count(), 'anim': h.get_current_anim_name()}))
