"""Teste do inventário de armadura (2026-12-11) no herói JOGÁVEL (PIE do L_Eclipse_Mundo rodando, herói parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/teste_inventario_armadura.py [prefixo]
Abre o inventário (AEZPlayerController.ToggleInventory) e aperta os botões da coluna ARMADURA pelo próprio widget
(UEZInventoryWidget.HandleButton, o mesmo caminho do clique): tira as peças uma a uma (de fora para dentro), depois
VESTIR TUDO, TIRAR TUDO e VESTIR TUDO de novo. A cada passo: foto de frente e de costas (SceneCapture 'Teste_Camera'
 do lado do sol; o herói gira de frente/de costas para ela)
-> Docs/Evidencias/Kael_Inventario/<prefixo>_NN_<passo>_<frente|costas>.png, e tela com a interface ('Shot showui',
sai em Saved/Screenshots/WindowsEditor/) nos passos marcados. Status (peças vestidas, corpo visível) em
Saved/ArmorPipeline/inventario/status.json. Termina com tudo vestido e o inventário fechado.
"""
import json
import os
import sys
import time

import unreal

PREFIXO = sys.argv[1] if len(sys.argv) > 1 else 'inventario'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SAIDA = RAIZ + 'Docs/Evidencias/Kael_Inventario'
STATUS = RAIZ + 'Saved/ArmorPipeline/inventario/status.json'
os.makedirs(SAIDA, exist_ok=True)
os.makedirs(os.path.dirname(STATUS), exist_ok=True)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
h = unreal.GameplayStatics.get_player_pawn(w, 0)
corpo = h.get_anim_mesh()
cam = next((x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D)
            if x.get_actor_label() in ('Teste_Camera', 'Teste_Camera_Heroi')), None)
if not cam or not corpo:
    print('EZ_INVENTARIO ' + json.dumps({'erro': 'sem câmera de teste ou corpo animado'}))
    raise SystemExit
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_every_frame', False)
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
sc.set_editor_property('fov_angle', 40.0)
rt = unreal.RenderingLibrary.create_render_target2d(w, 700, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
sc.set_editor_property('texture_target', rt)

ids = [str(i) for i in h.get_armor_piece_ids()]


def peca(parte):
    return next((i for i in ids if parte in i), None)


# (nome do passo, botão do inventário, foto da tela com a interface)
PASSOS = [('vestida', None, True)]
for nome, parte in (('sem_manto', 'Manto'), ('sem_peitoral', 'Fantasy_Armor'), ('sem_tassete', 'Tassete'),
                    ('sem_luvas', 'Luvas'), ('sem_botas', 'Botas'), ('sem_calca', 'pants'),
                    ('sem_subarmadura', 'Subarmadura')):
    if peca(parte):
        PASSOS.append((nome, 'armadura:' + peca(parte), nome in ('sem_luvas', 'sem_subarmadura')))
PASSOS += [('vestir_tudo', 'armadura_tudo', True), ('tirar_tudo', 'armadura_tudo', False),
           ('vestir_tudo_2', 'armadura_tudo', False)]
st = {'pecas': ids, 'passos': [], 'erro': None, 'fim': False, 't0': time.time()}
estado = {'i': -1, 'espera': 0, 'fase': 'abrir'}


def gravar():
    json.dump(st, open(STATUS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def para_o_sol():
    luzes = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.DirectionalLight)
    sol = next((l for l in luzes if l.get_component_by_class(unreal.DirectionalLightComponent).get_editor_property('atmosphere_sun_light')), luzes[0])
    lf = sol.get_actor_forward_vector()
    return unreal.Vector(-lf.x, -lf.y, 0).normal()


def foto(n, nome, lado):
    # câmera sempre do lado do sol (foto iluminada); o herói gira de frente ou de costas para ela
    v = para_o_sol()
    alvo = h.get_actor_location() + unreal.Vector(0, 0, 5)
    pos = alvo + v * 340.0 + unreal.Vector(0, 0, 25)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
    sc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, SAIDA, '%s_%02d_%s_%s.png' % (PREFIXO, n, nome, lado))


def girar(lado):
    v = para_o_sol()
    rot = unreal.MathLibrary.make_rot_from_x(v if lado == 'frente' else v * -1.0)
    h.set_actor_rotation(rot, True)
    pc.set_control_rotation(rot)


def tick(dt):
    try:
        if estado['espera'] > 0:
            estado['espera'] -= 1
            return
        widget = pc.get_inventory_widget()
        if estado['fase'] == 'abrir':
            if not widget or not widget.is_in_viewport():
                pc.toggle_inventory()
            estado['fase'] = 'passo'
            estado['espera'] = 20
            return
        if estado['fase'] == 'passo':
            estado['i'] += 1
            if estado['i'] >= len(PASSOS):
                estado['fase'] = 'fechar'
                return
            nome, botao, tela = PASSOS[estado['i']]
            if botao:
                widget.handle_button(botao)
            # estado logo depois do botão: se mudar até a foto, foi outro clique (mouse do usuário no PIE)
            estado['logo_apos'] = [i for i in ids if h.is_armor_piece_worn(i)]
            estado['fase'] = 'foto'
            estado['espera'] = 25   # tecido do manto volta e o corpo atualiza
            return
        if estado['fase'] == 'foto':
            girar('frente')
            estado['fase'] = 'foto_frente'
            estado['espera'] = 4
            return
        if estado['fase'] == 'foto_frente':
            foto(estado['i'] + 1, PASSOS[estado['i']][0], 'frente')
            girar('costas')
            estado['fase'] = 'foto_costas'
            estado['espera'] = 4
            return
        if estado['fase'] == 'foto_costas':
            n = estado['i']
            nome, botao, tela = PASSOS[n]
            foto(n + 1, nome, 'costas')
            girar('frente')
            if tela:
                unreal.SystemLibrary.execute_console_command(w, 'Shot showui', pc)
            st['passos'].append({'passo': nome, 'botao': botao, 'tela': tela,
                                 'vestidas': [i for i in ids if h.is_armor_piece_worn(i)],
                                 'mudou_depois_do_botao': estado.get('logo_apos') != [i for i in ids if h.is_armor_piece_worn(i)],
                                 'corpo_visivel': corpo.is_visible(), 'elmo': h.is_helmet_on()})
            gravar()
            estado['fase'] = 'passo'
            estado['espera'] = 8 if tela else 2
            return
        if estado['fase'] == 'fechar':
            if widget and widget.is_in_viewport():
                pc.toggle_inventory()
            st['fim'] = True
            st['segundos'] = round(time.time() - st['t0'], 1)
            gravar()
            unreal.unregister_slate_post_tick_callback(handle)
    except Exception as e:     # noqa: BLE001
        st['erro'] = str(e)[:300]
        st['fim'] = True
        gravar()
        unreal.unregister_slate_post_tick_callback(handle)


gravar()
handle = unreal.register_slate_post_tick_callback(tick)
print('EZ_INVENTARIO ' + json.dumps({'inicio': True, 'pecas': ids, 'passos': [p[0] for p in PASSOS]}, ensure_ascii=False))
