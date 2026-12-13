"""Ponto de início do jogador no mundo expandido (roda no editor, mapa L_Eclipse_Mundo_8k):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/inicio_mundo8k.py [regiao]
Põe/move o PlayerStart 'Inicio_8k' no centro da região (padrão carmesin), 2 m acima do chão (traço vertical), e a câmera de fotos 'Teste_Camera' usada no PIE.
Imprime INICIO8K {json}.
"""
import json
import sys

import unreal
import sys as _sys_salvar
_sys_salvar.path.insert(0, 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Tools/Mundo')
from perfil_mundo import salvar_mapa  # noqa: E402  (salva só o mapa do perfil, nunca Save All)
import sys as _sys_perfil
_sys_perfil.path.insert(0, 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Tools/Mundo')
from perfil_mundo import perfil as _perfil  # noqa: E402
_DADOS = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/' + _perfil()['dados'] + '/'   # 'mundo=20k' (perfil_mundo.py)

L = json.load(open(_DADOS + 'layout.json', encoding='utf-8'))
_args = [x for x in sys.argv[1:] if not x.startswith('mundo=')]
reg = _args[0] if _args else 'carmesin'
A = L['regioes'][reg]
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
x, y = A['centro'][0] * 100, A['centro'][1] * 100
hit = unreal.SystemLibrary.line_trace_single(mundo, unreal.Vector(x, y, 150000), unreal.Vector(x, y, -10000),
                                             unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
t = hit.to_tuple() if hit else None
z = (t[4].z if t and t[0] else A['altura_m'] * 100) + 200
_g = [d.guid for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()]
if _g:
    unreal.WorldPartitionBlueprintLibrary.load_actors(_g)
for a in EAS.get_all_level_actors():           # inícios do template Open World (nasciam dentro do terreno novo)
    if isinstance(a, unreal.PlayerStart) and a.get_actor_label() != 'Inicio_8k':
        EAS.destroy_actor(a)
ini = next((a for a in EAS.get_all_level_actors() if a.get_actor_label() == 'Inicio_8k'), None)
if not ini:
    ini = EAS.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, z), unreal.Rotator())
    ini.set_actor_label('Inicio_8k')
ini.set_actor_location(unreal.Vector(x, y, z), False, False)
ini.set_editor_property('is_spatially_loaded', False)   # o GameMode precisa achar o início antes do streaming
if not next((a for a in EAS.get_all_level_actors() if a.get_actor_label() == 'Teste_Camera'), None):
    c = EAS.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(x, y, z + 2000), unreal.Rotator())
    c.set_actor_label('Teste_Camera')     # câmera de fotos no PIE (foto_jogo8k.py)
    c.get_editor_property('capture_component2d').set_editor_property('capture_every_frame', False)
cam = next(a for a in EAS.get_all_level_actors() if a.get_actor_label() == 'Teste_Camera')
cam.set_editor_property('is_spatially_loaded', False)   # sempre carregada (World Partition), para o PIE achar
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
_salvo = salvar_mapa()
print('INICIO8K ' + json.dumps({'salvo': _salvo, 'regiao': reg, 'pos_m': [round(x / 100, 1), round(y / 100, 1), round(z / 100, 1)]}))
