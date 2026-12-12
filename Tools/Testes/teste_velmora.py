"""Teste em etapas da região Velmora no PIE (NPC, diálogo, baú, salvar).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_velmora.py <etapa> [arg]
Etapas: estado · inicio · ir_npc <NOME> · conversar · tema <n> · sair · ir_bau · abrir · salvar · carregar · loja ·
        comprar <i> · capsula · vender · equipar_reliquia · usar_capsula · dar_celulas <n> · olhar
"""
import json
import sys

import unreal

etapa = sys.argv[1] if len(sys.argv) > 1 else 'estado'
arg = sys.argv[2] if len(sys.argv) > 2 else ''
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0)
pc = unreal.GameplayStatics.get_player_controller(mundo, 0)
r = {'etapa': etapa}


def perto(alvo, dist=180):
    loc = alvo.get_actor_location()
    fwd = alvo.get_actor_forward_vector()
    p = unreal.Vector(loc.x + fwd.x * dist, loc.y + fwd.y * dist, loc.z + 30)
    heroi.set_actor_location_and_rotation(p, unreal.MathLibrary.find_look_at_rotation(p, loc), False, True)
    pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(p, loc))
    heroi.get_editor_property('character_movement').stop_movement_immediately()


if etapa == 'ir_npc':
    npcs = [a for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.EZNpcCharacter)
            if str(a.get_editor_property('npc_name')).upper() == arg.upper()]
    r['achou'] = len(npcs)
    npcs.sort(key=lambda n: n.get_distance_to(heroi))   # o mais próximo (há um mercador por zona de chegada)
    if npcs:
        perto(npcs[0])
elif etapa == 'inicio':
    ini = [a for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.PlayerStart)][0]
    heroi.set_actor_location_and_rotation(ini.get_actor_location(), unreal.Rotator(), False, True)
    heroi.get_editor_property('character_movement').stop_movement_immediately()
elif etapa == 'conversar':
    r['interagiu'] = heroi.interact_with_best()
elif etapa == 'tema':
    pc.get_dialogue_widget().handle_button('tema_' + arg)
elif etapa == 'sair':
    pc.get_dialogue_widget().handle_button('sair')
elif etapa == 'ir_bau':
    baus = [b for b in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.EZChest) if not b.get_editor_property('opened')]
    baus.sort(key=lambda b: b.get_distance_to(heroi))
    r['bau'] = str(baus[0].get_editor_property('chest_id')) if baus else None
    if baus:
        perto(baus[0], 140)
elif etapa == 'abrir':
    r['interagiu'] = heroi.interact_with_best()
elif etapa == 'salvar':
    r['salvo'] = pc.quick_save()
elif etapa == 'carregar':
    r['carregado'] = pc.quick_load()
elif etapa == 'usar_capsula':
    heroi.get_attributes().revive(0.1)   # vida em 10%
    r['usou'] = heroi.get_inventory().use_capsule()
    r['vida'] = round(heroi.get_attributes().get_editor_property('health'), 1)
elif etapa == 'loja':
    pc.get_dialogue_widget().handle_button('loja')
elif etapa in ('comprar', 'capsula', 'vender'):
    loja = pc.get_shop_widget()
    if etapa == 'comprar':
        loja.handle_button('comprar_' + arg)
    elif etapa == 'capsula':
        loja.handle_button('capsula')
    else:
        rel_ = heroi.get_inventory().get_editor_property('relics')
        if rel_:
            loja.handle_button('vender_%d' % rel_[0].get_editor_property('uid'))
elif etapa == 'equipar_reliquia':
    rel_ = heroi.get_inventory().get_editor_property('relics')
    r['equipou'] = heroi.get_inventory().equip_relic(rel_[0].get_editor_property('uid')) if rel_ else False
elif etapa == 'dar_xp':
    heroi.get_progression().add_xp(int(arg))
elif etapa == 'dar_celulas':
    heroi.get_inventory().add_cells(int(arg))
elif etapa == 'olhar':
    heroi.set_camera_mode(unreal.EZCameraMode.THIRD_PERSON)

alvo = heroi.find_best_interactable()
dlg = pc.get_dialogue_widget()
inv = heroi.get_inventory()
loc = heroi.get_actor_location()
r.update({
    'pos': [round(loc.x), round(loc.y), round(loc.z)],
    'aviso': str(alvo.get_interact_prompt()) if alvo else '',
    'dialogo_aberto': bool(dlg and dlg.is_in_viewport()),
    'fala': str(dlg.get_current_text())[:220] if dlg and dlg.is_in_viewport() else '',
    'celulas': inv.get_editor_property('cells'),
    'reliquias': [str(x.get_editor_property('base')) + ':' + str(x.get_editor_property('rarity')) + ':nv' + str(x.get_editor_property('level')) for x in inv.get_editor_property('relics')],
    'capsulas': inv.get_editor_property('capsules'), 'equipadas': list(inv.get_editor_property('equipped_relics')),
    'dano_mult': round(heroi.get_combat().get_editor_property('damage_mult'), 4),
    'vida_max': round(heroi.get_attributes().get_editor_property('max_health'), 1),
    'loja_aberta': bool(pc.get_shop_widget() and pc.get_shop_widget().is_in_viewport()), 'baus_abertos': [str(x) for x in inv.get_editor_property('opened_chests')],
    'xp': heroi.get_progression().get_editor_property('xp'), 'nivel': heroi.get_progression().get_editor_property('level'),
})
if r['loja_aberta']:
    merc = sorted([a for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.EZNpcCharacter) if a.get_editor_property('merchant')],
                  key=lambda n: n.get_distance_to(heroi))[0]
    r['estoque'] = ['%s:%s:nv%d:%s' % (x.get_editor_property('base'), x.get_editor_property('rarity'), x.get_editor_property('level'),
                                         'vendida' if x.get_editor_property('uid') < 0 else unreal.EZRelicLibrary.value(x) if hasattr(unreal, 'EZRelicLibrary') else '?')
                    for x in inv.get_merchant_stock(merc.get_editor_property('region'), merc.get_editor_property('zone_level'))]
print('TESTE_VELMORA ' + json.dumps(r, ensure_ascii=False))
