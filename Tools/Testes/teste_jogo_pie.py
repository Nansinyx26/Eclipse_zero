"""Teste de jogo no PIE, em etapas (o tempo do jogo corre entre uma etapa e outra).

Uso (com o PIE rodando, iniciado pelo MCP StartPIE):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_jogo_pie.py <etapa>
Etapas:
    estado     herói, lobos, vida, energia, nível, XP
    golpe      coloca o Kael na frente do Lobo_1 e aperta o ataque leve (mesma função da tecla J)
    combo      três ataques leves seguidos (buffer + encadeamento)
    derrotar   derrota os lobos restantes pelo componente de atributos (testa morte → XP)
    salvar     salvamento rápido (mesma função da tecla F5)
    mexer      dá XP e muda a posição (para provar que o carregar desfaz)
    carregar   carregamento rápido (mesma função da tecla F9)
Cada etapa imprime uma linha TESTE_<ETAPA> {json}.
"""
import json
import sys

import unreal

etapa = sys.argv[1] if len(sys.argv) > 1 else 'estado'
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if not mundo:
    print('TESTE_ERRO {"motivo": "PIE não está rodando"}')
    raise SystemExit

heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0)
pc = unreal.GameplayStatics.get_player_controller(mundo, 0)
lobos = sorted(unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.EZEnemyCharacter), key=lambda a: a.get_name())


def attr(ator):
    return ator.get_component_by_class(unreal.EZAttributeComponent)


def estado():
    a = attr(heroi)
    p = heroi.get_component_by_class(unreal.EZProgressionComponent)
    c = heroi.get_component_by_class(unreal.EZCombatComponent)
    loc = heroi.get_actor_location()
    return {
        'heroi': heroi.get_class().get_name(), 'vida': round(a.get_editor_property('health'), 1),
        'vida_max': a.get_editor_property('max_health'), 'energia': round(a.get_editor_property('energy'), 1),
        'nivel': p.get_editor_property('level'), 'xp': p.get_editor_property('xp'),
        'pontos': p.get_editor_property('skill_points'), 'golpe': str(c.get_current_attack_id()),
        'sequencia': c.get_combo_sequence(), 'pos': [round(loc.x), round(loc.y), round(loc.z)],
        'lobos': [{'nome': l.get_name(), 'vida': round(attr(l).get_editor_property('health'), 1),
                   'estado': str(l.get_enemy_state()), 'dist': round(l.get_distance_to(heroi))} for l in lobos],
    }


resultado = {}
if etapa == 'golpe' or etapa == 'combo':
    alvo = next((l for l in lobos if not attr(l).is_dead()), None)
    if alvo:
        loc = alvo.get_actor_location()
        frente = alvo.get_actor_forward_vector()
        pos = unreal.Vector(loc.x + frente.x * 150, loc.y + frente.y * 150, loc.z + 20)
        heroi.set_actor_location_and_rotation(pos, unreal.MathLibrary.find_look_at_rotation(pos, loc), False, True)
        resultado['vida_lobo_antes'] = attr(alvo).get_editor_property('health')
        resultado['alvo'] = alvo.get_name()
        combate = heroi.get_component_by_class(unreal.EZCombatComponent)
        for _ in range(3 if etapa == 'combo' else 1):
            combate.input_light()
elif etapa == 'derrotar':
    for l in lobos:
        if not attr(l).is_dead():
            attr(l).apply_damage(9999.0, heroi, False)
elif etapa == 'salvar':
    resultado['salvo'] = pc.quick_save()
    resultado['existe'] = unreal.GameplayStatics.does_save_game_exist('EZ_Espaco_0', 0)
elif etapa == 'mexer':
    heroi.get_component_by_class(unreal.EZProgressionComponent).add_xp(500)
    heroi.set_actor_location_and_rotation(unreal.Vector(800, 800, 150), unreal.Rotator(), False, True)
elif etapa == 'carregar':
    resultado['carregado'] = pc.quick_load()

resultado['estado'] = estado()
print('TESTE_%s %s' % (etapa.upper(), json.dumps(resultado, ensure_ascii=False)))
