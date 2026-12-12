"""Roteiro de animações do herói no PIE (dentro dos quadros, Slate post-tick), registrando a animação ativa.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_animacoes.py
Sequência (segundos): parado → corre → vira 180° → combo 3 golpes → pesado → esquiva → dash → pulo → parado.
Ao terminar loga ANIM_ROTEIRO {json} com as trocas de animação (instante, nome, velocidade, no ar).
"""
import builtins
import json
import math

import unreal

ROTEIRO = [(0.0, 'parado'), (1.0, 'corre_frente'), (2.5, 'vira'), (3.5, 'para'), (4.0, 'golpe'), (4.45, 'golpe'),
           (4.9, 'golpe'), (6.2, 'pesado'), (7.6, 'esquiva'), (8.4, 'dash'), (9.2, 'pulo'), (10.6, 'fim')]
st = {'t': 0.0, 'i': 0, 'log': [], 'ultimo': None, 'dir': 0.0, 'movendo': False}
antigo = getattr(builtins, '_ez_anim', None)
if antigo:
    unreal.unregister_slate_post_tick_callback(antigo)


def passo(dt):
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    h = unreal.GameplayStatics.get_player_pawn(w, 0) if w else None
    if not h:
        return
    st['t'] += dt
    while st['i'] < len(ROTEIRO) and st['t'] >= ROTEIRO[st['i']][0]:
        acao = ROTEIRO[st['i']][1]
        st['i'] += 1
        c = h.get_combat()
        if acao == 'corre_frente':
            st['movendo'], st['dir'] = True, 0.0
        elif acao == 'vira':
            st['dir'] = math.pi
        elif acao == 'para':
            st['movendo'] = False
        elif acao == 'golpe':
            c.input_light()
        elif acao == 'pesado':
            c.input_heavy_pressed()
            c.input_heavy_released()
        elif acao == 'esquiva':
            h.try_dodge()
        elif acao == 'dash':
            h.try_dash()
        elif acao == 'pulo':
            h.jump()
        elif acao == 'fim':
            unreal.unregister_slate_post_tick_callback(builtins._ez_anim)
            builtins._ez_anim = None
            unreal.log('ANIM_ROTEIRO ' + json.dumps(st['log'], ensure_ascii=False))
            return
        st['log'].append({'t': round(st['t'], 2), 'acao': acao})
    if st['movendo']:
        yaw = math.radians(unreal.GameplayStatics.get_player_camera_manager(w, 0).get_camera_rotation().yaw) + st['dir']
        h.add_movement_input(unreal.Vector(math.cos(yaw), math.sin(yaw), 0.0), 1.0, False)
    nome = h.get_current_anim_name()
    if nome != st['ultimo']:
        st['ultimo'] = nome
        v = h.get_velocity()
        st['log'].append({'t': round(st['t'], 2), 'anim': nome, 'vel': round(math.hypot(v.x, v.y)),
                          'ar': h.get_editor_property('character_movement').is_falling(),
                          'espada': 'mao' if h.is_weapon_drawn() else 'costas'})


builtins._ez_anim = unreal.register_slate_post_tick_callback(passo)
print('ANIM iniciado')
