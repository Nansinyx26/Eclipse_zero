"""Testes dos PODERES DO KAEL no PIE (L_Eclipse_Mundo):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_poderes.py estado
    ... teste_poderes.py alvo <dist_m>     põe o herói a <dist> m de frente para o inimigo vivo mais perto (herói invencível no teste)
    ... teste_poderes.py usar <1-4>        o mesmo que a tecla (UEZAbilityComponent.TryActivate)
    ... teste_poderes.py energia <v> | recarga0
Imprime PODERES {json}: energia, recargas, estados da barra do HUD, vida e distância do inimigo-alvo, último Avanço."""
import json
import math
import sys

import unreal

a = sys.argv[1:]
acao = a[0] if a else 'estado'
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
ab = h.get_abilities()
attr = h.get_component_by_class(unreal.EZAttributeComponent)
r = {'acao': acao}
# o alvo escolhido por "alvo" fica guardado para as chamadas seguintes (o mais perto muda quando os lobos andam)
ARQ_ALVO = unreal.Paths.project_saved_dir() + 'teste_poderes_alvo.txt'
TODOS = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.EZEnemyCharacter)


def inimigo():
    p = h.get_actor_location()
    vivos = [e for e in TODOS if 'DEAD' not in str(e.get_enemy_state())]
    vivos.sort(key=lambda e: (e.get_actor_location() - p).length())
    return vivos[0] if vivos else None


def descrever(e):
    p = h.get_actor_location()
    ea = e.get_component_by_class(unreal.EZAttributeComponent)
    q = e.get_actor_location()
    return {'nome': e.get_actor_label(), 'vida': round(ea.get_editor_property('health'), 1), 'dist_m': round((q - p).length() / 100, 2),
            'estado': str(e.get_enemy_state()).split('.')[-1].split(':')[0]}


if acao == 'alvo':
    e = inimigo()
    if e:
        with open(ARQ_ALVO, 'w', encoding='utf-8') as f:
            f.write(e.get_name())   # nome único (há rótulos repetidos entre lobos)
        d = float(a[1]) * 100 if len(a) > 1 else 600.0
        q = e.get_actor_location()
        # procura, de 30 em 30°, um ponto a <d> do inimigo com chão e linha livre até ele (sem árvore/muro no meio)
        escolha = None
        for k in range(12):
            yaw = k * 30.0
            dv = unreal.MathLibrary.get_forward_vector(unreal.Rotator(0, 0, yaw))
            pos = q - dv * d
            ch = unreal.SystemLibrary.line_trace_single(w, pos + unreal.Vector(0, 0, 400), pos - unreal.Vector(0, 0, 800),
                                                         unreal.TraceTypeQuery.ECC_VISIBILITY, False, [h, e], unreal.DrawDebugTrace.NONE, True)
            ch = ch.to_tuple() if ch else None
            if not ch or not ch[0]:
                continue
            pos = unreal.Vector(pos.x, pos.y, ch[4].z + 100)
            vis = unreal.SystemLibrary.line_trace_single(w, pos + unreal.Vector(0, 0, 20), q, unreal.TraceTypeQuery.ECC_VISIBILITY, False,
                                                          [h, e], unreal.DrawDebugTrace.NONE, True)
            vis = vis.to_tuple() if vis else None
            # e também livre para trás, onde fica a câmera (o braço da câmera atravessa alguns troncos)
            cam = unreal.SystemLibrary.line_trace_single(w, pos + unreal.Vector(0, 0, 60), pos - dv * 500 + unreal.Vector(0, 0, 180),
                                                          unreal.TraceTypeQuery.ECC_VISIBILITY, False, [h, e], unreal.DrawDebugTrace.NONE, True)
            cam = cam.to_tuple() if cam else None
            if (not vis or not vis[0]) and (not cam or not cam[0]):
                escolha = (pos, yaw)
                break
        if escolha is None:
            escolha = (unreal.Vector(q.x - d, q.y, q.z + 20), 0.0)
        h.set_actor_location(escolha[0], False, True)
        h.set_actor_rotation(unreal.Rotator(0, 0, escolha[1]), True)
        pc.set_control_rotation(unreal.Rotator(-8, 0, escolha[1]))
        r['linha_livre'] = escolha[1]
        attr.set_invulnerable_for(600.0)
elif acao == 'usar':
    r['motivo'] = str(ab.get_block_reason(int(a[1]) - 1))
    r['ativou'] = ab.try_activate(int(a[1]) - 1)
elif acao == 'energia':
    # Energy é só leitura no Python: chega ao valor por AddEnergy / SpendEnergy
    atual = attr.get_editor_property('energy')
    alvo_e = float(a[1])
    if alvo_e > atual:
        attr.add_energy(alvo_e - atual)
    elif alvo_e < atual:
        attr.spend_energy(atual - alvo_e)
elif acao == 'recarga0':
    ab.reset_cooldowns()
elif acao == 'cancelar_retorno':
    # tecla T e, na mesma moldura, o poder 1: o poder tem de interromper a canalização do Retorno à Aurora
    travel = next((o for o in unreal.ObjectIterator(unreal.EZTravelSubsystem) if o.get_world() == w), None)
    travel.reset_return_cooldown()
    r['retorno_pode'] = str(travel.can_return_to_aurora(h))
    r['retorno_comecou'] = travel.start_return_to_aurora(h)
    r['canal_antes'] = round(travel.get_return_channel_fraction(), 2)
    r['ativou'] = ab.try_activate(0)
    r['canal_depois'] = round(travel.get_return_channel_fraction(), 2)
    r['retorno_recarga_s'] = round(travel.get_return_cooldown_remaining(), 1)
elif acao == 'irparede':
    # raio horizontal em 48 direções (até 60 m): acha a parede mais perto, põe o herói a 4,5 m dela olhando para ela
    p0 = h.get_actor_location() + unreal.Vector(0, 0, 40)
    melhor = None
    for k in range(48):
        yaw = k * 7.5
        dv = unreal.MathLibrary.get_forward_vector(unreal.Rotator(0, 0, yaw))
        hit = unreal.SystemLibrary.line_trace_single(w, p0, p0 + dv * 6000, unreal.TraceTypeQuery.ECC_VISIBILITY, False, [h],
                                                      unreal.DrawDebugTrace.NONE, True)
        t = hit.to_tuple() if hit else None
        if not t or not t[0] or not t[9] or 'HLOD' in t[9].get_class().get_name() or isinstance(t[9], unreal.Pawn):
            continue
        if abs(t[7].z) > 0.3:          # chão/rampa, não parede
            continue
        dist = (t[4] - p0).length()
        if dist > 500 and (melhor is None or dist < melhor[0]):
            melhor = (dist, yaw, dv, t[4], t[9].get_actor_label() if hasattr(t[9], 'get_actor_label') else t[9].get_name())
    if melhor:
        dist, yaw, dv, ponto, nome = melhor
        alvo_p = ponto - dv * 450
        hit = unreal.SystemLibrary.line_trace_single(w, alvo_p + unreal.Vector(0, 0, 500), alvo_p - unreal.Vector(0, 0, 1500),
                                                      unreal.TraceTypeQuery.ECC_VISIBILITY, False, [h], unreal.DrawDebugTrace.NONE, True)
        t = hit.to_tuple()
        if t[0]:
            h.set_actor_location(unreal.Vector(alvo_p.x, alvo_p.y, t[4].z + 100), False, True)
            h.set_actor_rotation(unreal.Rotator(0, 0, yaw), True)
            pc.set_control_rotation(unreal.Rotator(0, 0, yaw))
        r['irparede'] = {'ator': nome, 'yaw': yaw, 'chao': bool(t[0])}
elif acao == 'parede':
    # vira o herói para o obstáculo mais perto entre 2 e 6,5 m (teste do Avanço: não pode atravessar)
    p0 = h.get_actor_location() + unreal.Vector(0, 0, 40)
    melhor = None
    for k in range(48):
        yaw = k * 7.5
        dv = unreal.MathLibrary.get_forward_vector(unreal.Rotator(0, 0, yaw))
        hit = unreal.SystemLibrary.line_trace_single(w, p0, p0 + dv * 650, unreal.TraceTypeQuery.ECC_VISIBILITY, False, [h],
                                                      unreal.DrawDebugTrace.NONE, True)
        t = hit.to_tuple() if hit else None
        if not t or not t[0] or not t[9] or 'HLOD' in t[9].get_class().get_name() or isinstance(t[9], unreal.Pawn):
            continue
        dist = (t[4] - p0).length()
        if dist >= 200 and (melhor is None or dist < melhor[0]):
            melhor = (dist, yaw, t[9].get_actor_label() if hasattr(t[9], 'get_actor_label') else t[9].get_name())
    if melhor:
        h.set_actor_rotation(unreal.Rotator(0, 0, melhor[1]), True)
        pc.set_control_rotation(unreal.Rotator(0, 0, melhor[1]))
        r['parede'] = {'dist_m': round(melhor[0] / 100, 2), 'yaw': melhor[1], 'ator': melhor[2]}
    else:
        r['parede'] = None
e = inimigo()
p = h.get_actor_location()
r['energia'] = round(attr.get_editor_property('energy'), 1)
r['recargas_s'] = [round(ab.get_cooldown_remaining(i), 1) for i in range(ab.get_ability_count())]
r['nomes'] = [str(ab.get_ability(i).display_name) for i in range(ab.get_ability_count())]
barra = next((x for x in unreal.ObjectIterator(unreal.EZAbilityBarWidget) if x.get_owning_player() == pc), None)
r['barra'] = list(barra.get_slot_states()) if barra else None
r['icones'] = barra.get_icon_count() if barra else None
r['fase'] = str(ab.get_cast_phase()).split('.')[-1].split(':')[0]
r['fase_alfa'] = round(ab.get_cast_phase_alpha(), 2)
r['conjurando'] = h.is_power_casting()
r['heroi_m'] = [round(p.x / 100, 2), round(p.y / 100, 2), round(p.z / 100, 2)]
r['modo'] = str(h.get_component_by_class(unreal.CharacterMovementComponent).movement_mode).split('.')[-1].split(':')[0]
if e:
    r['inimigo'] = descrever(e)
try:
    with open(ARQ_ALVO, encoding='utf-8') as f:
        nome_alvo = f.read().strip()
    ea = next((x for x in TODOS if x.get_name() == nome_alvo), None)
    r['alvo'] = descrever(ea) if ea else {'nome': nome_alvo, 'removido': True}
except OSError:
    pass
# todos os inimigos a menos de 25 m (a Lâmina atravessa vários)
r['perto'] = sorted([descrever(x) for x in TODOS if (x.get_actor_location() - p).length() < 2500], key=lambda d: d['dist_m'])
lf, lt = ab.get_editor_property('last_step_from'), ab.get_editor_property('last_step_to')
r['ultimo_avanco_m'] = round(math.hypot(lt.x - lf.x, lt.y - lf.y) / 100, 2)
print('PODERES ' + json.dumps(r, ensure_ascii=False))
