"""Aperta uma ação de entrada do jogador no PIE pelo Enhanced Input, o mesmo caminho do teclado/controle
(AEZHeroCharacter::Input_*), ao contrário de estado_idle.py golpe, que chama o UEZCombatComponent direto:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/apertar.py <LightAttack|HeavyAttack|Dodge|...>
As ações são criadas em tempo de execução (UEZInputSet, nomes IA_*): acha a do PIE pelo nome.
Imprime APERTAR {json}."""
import json
import sys

import unreal

nome = sys.argv[1] if sys.argv[1:] else 'LightAttack'
nome = nome if nome.startswith('IA_') else 'IA_' + nome
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {'acao': nome}
pc = unreal.GameplayStatics.get_player_controller(w, 0) if w else None
if not pc:
    r['erro'] = 'PIE parado'
else:
    # SubsystemBlueprintLibrary não existe no Python do editor: acha o subsistema do LocalPlayer do PIE
    lp = pc.get_local_player() if hasattr(pc, 'get_local_player') else None
    subs = list(unreal.ObjectIterator(unreal.EnhancedInputLocalPlayerSubsystem))
    sub = next((s for s in subs if lp and s.get_outer() == lp), None) or (subs[-1] if subs else None)
    r['subsistemas'] = len(subs)
    mundo = w.get_path_name().split('.')[0]
    acao = None
    for a in unreal.ObjectIterator(unreal.InputAction):
        if a.get_name() == nome and a.get_path_name().startswith(mundo):
            acao = a
    if not acao or not sub:
        r['erro'] = 'acao ou subsistema nao encontrado'
    else:
        sub.inject_input_vector_for_action(acao, unreal.Vector(1.0, 0.0, 0.0), [], [])
        h = unreal.GameplayStatics.get_player_pawn(w, 0)
        r.update({'t': round(unreal.GameplayStatics.get_time_seconds(w), 2), 'arma_na_mao': h.is_weapon_drawn(),
                  'anim': str(h.get_current_anim_name())})
print('APERTAR ' + json.dumps(r))
