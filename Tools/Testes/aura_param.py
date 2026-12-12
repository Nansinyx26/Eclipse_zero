"""Muda, ao vivo no PIE, parâmetros do Niagara da aura da espada (testar cores/tamanhos antes de gravar na ficha):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/aura_param.py _ColorHue=0.6 _Size=1.5 ...
Imprime AURA_PARAM {json}."""
import json, sys, unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
auras = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
         if a.get_owner() == h and 'SplineVFX' in a.get_class().get_name() and ('ParticleFollow' in a.get_class().get_name() or 'Magic' in a.get_class().get_name()) or
         (a.get_owner() == h and 'SplineVFX' in a.get_class().get_name() and a.get_class().get_name().startswith('BP_SplineVFX_') and 'Lightning' not in a.get_class().get_name() and 'EnergyLoop' not in a.get_class().get_name())]
r = {'auras': [a.get_class().get_name() for a in auras], 'params': {}}
for a in auras:
    n = a.get_component_by_class(unreal.NiagaraComponent)
    for kv in sys.argv[1:]:
        k, v = kv.split('=')
        n.set_variable_float(k, float(v))
        r['params'][k] = float(v)
    n.reinitialize_system()
    r['ativa'] = n.is_active()
print('AURA_PARAM ' + json.dumps(r))
