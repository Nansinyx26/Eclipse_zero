"""Remove proxies de paisagem órfãos ou de paisagens antigas no mapa aberto (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/limpar_paisagens.py [apagar] [mundo=20k]
Carrega todos os atores do World Partition e agrupa os proxies pela paisagem dona (get_landscape_actor);
mantém só os da 'Paisagem_8k' (ou 'Paisagem_20k' com mundo=20k; os sem dono são de paisagens apagadas).
Sem 'apagar' só lista. Imprime LIMPAR {json}.
"""
import json
import sys

import unreal
import sys as _sys_salvar
_sys_salvar.path.insert(0, 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Tools/Mundo')
from perfil_mundo import salvar_mapa  # noqa: E402  (salva só o mapa do perfil, nunca Save All)

sys.path.insert(0, 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Tools/Mundo')
from perfil_mundo import perfil  # noqa: E402
MANTER = 'Paisagem_' + perfil()['rotulo']
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
WPL = unreal.WorldPartitionBlueprintLibrary
guids = [d.guid for d in WPL.get_actor_descs()]
if guids:
    WPL.load_actors(guids)
ps = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.LandscapeProxy)]


def dono(a):
    if isinstance(a, unreal.Landscape):
        return a.get_actor_label()
    la = a.get_landscape_actor()
    return la.get_actor_label() if la else 'NENHUM'


grupos = {}
for a in ps:
    grupos.setdefault(dono(a), []).append(a)
r = {'proxies': len(ps), 'grupos': {g: len(v) for g, v in grupos.items()}, 'manter': MANTER}
if 'apagar' in sys.argv[1:] and MANTER in grupos:
    fora = [a for a in ps if dono(a) != MANTER]
    for a in fora:
        EAS.destroy_actor(a)
    r['apagados'] = len(fora)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    r['salvo'] = salvar_mapa()
print('LIMPAR ' + json.dumps(r, ensure_ascii=False))
