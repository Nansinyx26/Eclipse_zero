"""Testes da VIAGEM RÁPIDA e do RETORNO À AURORA no PIE (L_Eclipse_Mundo):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_portais.py estado
    ... teste_portais.py viajar <zona>     abre o painel no portal mais perto, escolhe o destino e confirma (como o jogador)
    ... teste_portais.py painel            só abre o painel e lista os destinos
    ... teste_portais.py limpar            esquece os portais ativados (sessão)
    ... teste_portais.py retorno           tecla T (StartReturnToAurora)
    ... teste_portais.py recarga0          zera a recarga do retorno
    ... teste_portais.py salvar | carregar (F5 / F9)
    ... teste_portais.py mover             anda 2 m (para testar o cancelamento)
Imprime PORTAIS_TESTE {json}."""
import json
import sys

import unreal

a = sys.argv[1:]
acao = a[0] if a else 'estado'
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
travel = next((o for o in unreal.ObjectIterator(unreal.EZTravelSubsystem) if o.get_world() == w), None)
h = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
portais = list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.EZPortal))
r = {'acao': acao}


def perto():
    p = h.get_actor_location()
    return min(portais, key=lambda x: (x.get_actor_location() - p).length()) if portais else None


if acao == 'viajar' or acao == 'painel':
    o = perto()
    pc.open_travel(o)
    wd = pc.get_travel_widget()
    r['origem'] = str(o.get_editor_property('zone_id'))
    r['destinos'] = [str(x) for x in wd.get_listed_destinations()]
    if acao == 'viajar':
        wd.handle_button(unreal.Name('dest_' + a[1]))
        wd.handle_button(unreal.Name('confirmar'))
        r['viajando'] = travel.is_traveling()
elif acao == 'limpar':
    travel.restore_activated([])
elif acao == 'retorno':
    r['pode'] = str(travel.can_return_to_aurora(h))
    r['comecou'] = travel.start_return_to_aurora(h)
elif acao == 'recarga0':
    travel.reset_return_cooldown()
elif acao == 'salvar':
    r['ok'] = pc.quick_save()
elif acao == 'carregar':
    r['ok'] = pc.quick_load()
elif acao == 'mover':
    p = h.get_actor_location()
    h.set_actor_location(unreal.Vector(p.x + 200, p.y, p.z), True, False)
p = h.get_actor_location()
attr = h.get_component_by_class(unreal.EZAttributeComponent)
mov = h.get_component_by_class(unreal.CharacterMovementComponent)
o = perto()
r.update({'heroi_m': [round(p.x / 100, 1), round(p.y / 100, 1), round(p.z / 100, 2)],
          'modo': str(mov.get_editor_property('movement_mode')).split('.')[-1].split(':')[0],
          'energia': round(attr.get_editor_property('energy'), 1),
          'ativados': [str(x) for x in travel.get_editor_property('activated_portals')],
          'portal_mais_perto': str(o.get_editor_property('zone_id')) if o else None,
          'dist_portal_m': round((o.get_actor_location() - p).length() / 100, 1) if o else None,
          'canalizando': round(travel.get_return_channel_fraction(), 2),
          'recarga_s': round(travel.get_return_cooldown_remaining(), 1),
          'n_portais': len(portais)})
print('PORTAIS_TESTE ' + json.dumps(r, ensure_ascii=False))
