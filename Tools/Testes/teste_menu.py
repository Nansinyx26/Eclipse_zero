"""Teste do menu, escolha de herói, inventário e Continuar (PIE em etapas).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_menu.py <etapa> [arg]
Etapas: menu (estado do menu) · botao <payload> (aperta um botão do menu) · heroi (estado do herói) ·
        equipar <arma> · salvar · almas <n>
"""
import json
import sys

import unreal

etapa = sys.argv[1] if len(sys.argv) > 1 else 'menu'
arg = sys.argv[2] if len(sys.argv) > 2 else ''
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {'mapa': unreal.GameplayStatics.get_current_level_name(mundo, True) if mundo else None}
pc = unreal.GameplayStatics.get_player_controller(mundo, 0) if mundo else None
heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0) if mundo else None

if etapa in ('menu', 'botao'):
    r['controlador'] = pc.get_class().get_name() if pc else None
    menu = pc.get_menu_widget() if pc and hasattr(pc, 'get_menu_widget') else None
    r['menu_na_tela'] = bool(menu and menu.is_in_viewport())
    if etapa == 'botao' and menu:
        menu.handle_button(arg)
        r['apertado'] = arg
elif heroi and hasattr(heroi, 'get_inventory'):
    inv = heroi.get_inventory()
    if etapa == 'equipar':
        r['equipou'] = inv.equip_weapon(arg)
    elif etapa == 'salvar':
        r['salvo'] = pc.quick_save()
    elif etapa == 'almas':
        inv.add_souls(int(arg))
    d = heroi.get_hero_definition()
    r.update({
        'heroi': str(d.get_editor_property('hero_id')) if d else None,
        'estilo': str(heroi.get_combat().get_editor_property('combat_style')),
        'armas': [str(a) for a in inv.get_editor_property('owned_weapons')],
        'equipada': str(inv.get_editor_property('equipped_weapon')),
        'almas': inv.get_editor_property('souls'),
        'nivel': heroi.get_progression().get_editor_property('level'),
        'xp': heroi.get_progression().get_editor_property('xp'),
        'vida_max': heroi.get_attributes().get_editor_property('max_health'),
    })
print('TESTE_MENU ' + json.dumps(r, ensure_ascii=False))
