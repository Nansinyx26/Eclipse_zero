"""Coloca no mapa os perfis climáticos das regiões (AEZWeatherRegion) a partir do campo "clima" do layout
(campo, floresta, neve, deserto, costa, sombrio, devastado — Data/Mundo8k|Mundo20k/layout.json):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Clima/regioes_clima.py [mundo=20k]
Abre o mapa do perfil se não for o atual, apaga os Clima_* antigos, cria um por região (centro do layout, raio =
0,75 × o maior lado), sempre carregados, e salva. Imprime REGIOES_CLIMA {json}."""
import json
import sys

import unreal
import sys as _sys_salvar
_sys_salvar.path.insert(0, 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Tools/Mundo')
from perfil_mundo import salvar_mapa  # noqa: E402  (salva só o mapa do perfil, nunca Save All)

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
sys.path.insert(0, RAIZ + 'Tools/Mundo')
from perfil_mundo import perfil  # noqa: E402

P = perfil()
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
r = {'mapa': P['mapa'], 'regioes': {}, 'erros': []}
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if mundo.get_path_name().split('.')[0] != P['mapa']:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(P['mapa'])
layout = json.load(open(RAIZ + P['dados'] + '/layout.json', encoding='utf-8'))
removidos = 0
for a in ATORES.get_all_level_actors():
    if isinstance(a, unreal.EZWeatherRegion):
        ATORES.destroy_actor(a)
        removidos += 1
r['removidos'] = removidos
for chave, reg in layout['regioes'].items():
    perfil_clima = reg.get('clima') or 'campo'
    cx, cy = reg['centro']
    lado = max(reg.get('tam') or [reg.get('lado_m') or 400.0])
    raio_m = 0.75 * lado
    a = ATORES.spawn_actor_from_class(unreal.EZWeatherRegion, unreal.Vector(cx * 100.0, cy * 100.0, 0.0))
    if not a:
        r['erros'].append('não criou ' + chave)
        continue
    a.set_actor_label('Clima_' + chave)
    a.set_editor_property('radius', raio_m * 100.0)
    a.set_editor_property('profile', perfil_clima)
    a.set_editor_property('place_name', reg.get('nome', chave))
    a.set_editor_property('is_spatially_loaded', False)
    a.set_folder_path('Clima')
    r['regioes'][chave] = {'clima': perfil_clima, 'raio_m': round(raio_m), 'centro_m': [round(cx), round(cy)]}
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
r['salvo'] = salvar_mapa(P)
print('REGIOES_CLIMA ' + json.dumps(r, ensure_ascii=False))
