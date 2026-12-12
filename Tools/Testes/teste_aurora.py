"""Teste em etapas do Refúgio da Aurora no PIE (cidade, portas, interiores, rotina, loja).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_aurora.py <etapa> [arg]
Etapas: estado · inicio · ir_npc <NOME> · conversar · loja · sair_dialogo · ir_porta <destino|rótulo> · usar ·
        hora <h> · rotina · olhar · iso
"""
import json
import sys
import unicodedata

import unreal

etapa = sys.argv[1] if len(sys.argv) > 1 else 'estado'
arg = ' '.join(sys.argv[2:]) if len(sys.argv) > 2 else ''
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0)
pc = unreal.GameplayStatics.get_player_controller(mundo, 0)
r = {'etapa': etapa}


def perto(alvo, dist=170):
    loc = alvo.get_actor_location()
    fwd = alvo.get_actor_forward_vector()
    p = unreal.Vector(loc.x + fwd.x * dist, loc.y + fwd.y * dist, loc.z + 20)
    rot = unreal.MathLibrary.find_look_at_rotation(p, loc)
    heroi.set_actor_location_and_rotation(p, unreal.Rotator(roll=0.0, pitch=0.0, yaw=rot.yaw), False, True)
    pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=rot.yaw))
    heroi.get_editor_property('character_movement').stop_movement_immediately()


def sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFD', str(s).upper()) if unicodedata.category(c) != 'Mn')


def npcs():
    return list(unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.EZNpcCharacter))


if etapa == 'inicio':
    ini = list(unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.PlayerStart))[0]
    heroi.set_actor_location_and_rotation(ini.get_actor_location(), ini.get_actor_rotation(), False, True)
elif etapa == 'ir_npc':
    lista = sorted([n for n in npcs() if sem_acento(n.get_editor_property('npc_name')) == sem_acento(arg)], key=lambda n: n.get_distance_to(heroi))
    r['achou'] = len(lista)
    if lista:
        perto(lista[0])
elif etapa == 'conversar' or etapa == 'usar':
    r['interagiu'] = heroi.interact_with_best()
elif etapa == 'loja':
    pc.get_dialogue_widget().handle_button('loja')
elif etapa == 'sair_dialogo':
    if pc.get_shop_widget() and pc.get_shop_widget().is_in_viewport():
        pc.get_shop_widget().handle_button('sair')
    elif pc.get_dialogue_widget():
        pc.get_dialogue_widget().handle_button('sair')
elif etapa == 'ir_porta':
    portas = [d for d in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.EZDoor)
              if arg.lower() in (str(d.get_editor_property('destination_id')) + ' ' + str(d.get_editor_property('label')) + ' ' + d.get_actor_label()).lower()]
    portas.sort(key=lambda d: d.get_distance_to(heroi))
    r['achou'] = len(portas)
    if portas:
        d = portas[0]
        loc = d.get_actor_location()
        dest = d.get_editor_property('destination')
        # fica entre a porta e a rua (do lado de onde se chega)
        p = unreal.Vector(loc.x, loc.y, loc.z + 100)
        heroi.set_actor_location_and_rotation(p, heroi.get_actor_rotation(), False, True)
        heroi.get_editor_property('character_movement').stop_movement_immediately()
elif etapa == 'hora':
    pc.set_world_hour(float(arg))
elif etapa == 'rotina':
    out = []
    for n in npcs():
        if n.get_editor_property('schedule'):
            l = n.get_actor_location()
            out.append('%s:%s:%s:%s:%d,%d,%d' % (n.get_editor_property('npc_name'), n.get_current_activity(), 'oculto' if n.get_editor_property('hidden') else 'visivel', n.get_current_anim_name(),
                                               round(l.x), round(l.y), round(l.z)))
    r['moradores'] = out
elif etapa == 'pose':
    x, y, z, yaw, pitch = [float(v) for v in arg.split()]
    heroi.set_actor_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False, True)
    pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    heroi.get_editor_property('character_movement').stop_movement_immediately()
elif etapa == 'foto':
    unreal.SystemLibrary.execute_console_command(mundo, 'shot showui')
elif etapa == 'olhar':
    heroi.set_camera_mode(unreal.EZCameraMode.THIRD_PERSON)
elif etapa == 'iso':
    heroi.set_camera_mode(unreal.EZCameraMode.ISOMETRIC)

alvo = heroi.find_best_interactable()
dlg = pc.get_dialogue_widget()
loc = heroi.get_actor_location()
r.update({
    'pos': [round(loc.x), round(loc.y), round(loc.z)],
    'hora': round(pc.get_world_hour(), 2),
    'aviso': str(alvo.get_interact_prompt()) if alvo else '',
    'dialogo_aberto': bool(dlg and dlg.is_in_viewport()),
    'fala': str(dlg.get_current_text())[:200] if dlg and dlg.is_in_viewport() else '',
    'loja_aberta': bool(pc.get_shop_widget() and pc.get_shop_widget().is_in_viewport()),
    'celulas': heroi.get_inventory().get_editor_property('cells'),
})
print('TESTE_AURORA ' + json.dumps(r, ensure_ascii=False))
