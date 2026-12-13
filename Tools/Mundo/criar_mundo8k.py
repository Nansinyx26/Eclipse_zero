"""Cria o mundo expandido L_Eclipse_Mundo_8k (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/criar_mundo8k.py [refazer]
- Mapa novo a partir do template Open World da engine (céu, sol, névoa, World Partition, HLOD); o L_Eclipse_Mundo de
  2 km fica intacto (backup em C:/EclipseZero/EclipseZero_Unreal/Backups/2026-11-22_mundo_2km).
- Apaga a paisagem de exemplo do template e cria a paisagem nova pelo C++ (UEZWorldLibrary::CreateLandscapeFromR16):
  Data/Mundo8k/relevo.r16 (Tools/Mundo/gerar_mundo8k.py), 32 × 127 quads de 2 m = 8.128 m, ZScale 300,
  centro na origem, células de streaming do World Partition de 2 componentes (~508 m).
'refazer': apaga a paisagem atual do mapa novo e cria de novo (depois de regerar o relevo).
Imprime MUNDO8K {json}.
"""
import json
import sys

import unreal
import sys as _sys_salvar
_sys_salvar.path.insert(0, 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Tools/Mundo')
from perfil_mundo import salvar_mapa  # noqa: E402  (salva só o mapa do perfil, nunca Save All)

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
sys.path.insert(0, RAIZ + 'Tools/Mundo')
from perfil_mundo import perfil  # noqa: E402
P = perfil()                                     # 'mundo=20k' cria L_Eclipse_Mundo_20k (Tools/Mundo/perfil_mundo.py)
MAPA = P['mapa']
DADOS = RAIZ + P['dados'] + '/'
ROTULO = 'Paisagem_' + P['rotulo']
TEMPLATE = '/Engine/Maps/Templates/OpenWorld'
L = json.load(open(DADOS + 'layout.json', encoding='utf-8'))['paisagem']
EAL = unreal.EditorAssetLibrary
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
refazer = 'refazer' in sys.argv[1:]
r = {}

if EAL.does_asset_exist(MAPA):
    if UES.get_editor_world().get_path_name().split('.')[0] != MAPA:
        LES.load_level(MAPA)
    r['mapa'] = 'aberto'
else:
    ok = LES.new_level_from_template(MAPA, TEMPLATE)
    r['mapa'] = 'criado' if ok else 'falhou'
mundo = UES.get_editor_world()
r['mundo'] = mundo.get_path_name()
# World Partition: células descarregadas não aparecem; carrega tudo antes de apagar (senão ficam proxies órfãos)
_g = [d.guid for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()]
if _g:
    unreal.WorldPartitionBlueprintLibrary.load_actors(_g)

paisagens = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.LandscapeProxy)]
nossa = [a for a in paisagens if a.get_actor_label().startswith(ROTULO)]
material = None
for a in paisagens:
    if a.get_editor_property('landscape_material'):
        material = a.get_editor_property('landscape_material')
        break
r['material_base'] = material.get_path_name() if material else None
if nossa and not refazer:
    r['paisagem'] = 'já existe (use refazer)'
else:
    # a paisagem de exemplo do template (ou a nossa, ao refazer) sai inteira: proxies de streaming e o ator principal
    for a in sorted(paisagens, key=lambda x: isinstance(x, unreal.Landscape)):
        EAS.destroy_actor(a)
    r['apagadas'] = len(paisagens)
    # material com camadas e parallax (Tools/Mundo/material_terreno.py) e pesos por bioma (gerar_mundo8k.py)
    mat8k = unreal.EditorAssetLibrary.load_asset('/Game/EclipseZero/Mundo/Terreno/M_Terreno_8k')
    if mat8k:
        material = mat8k
        r['material'] = mat8k.get_path_name()
    p = unreal.EZWorldLibrary.create_landscape_with_layers(
        mundo, DADOS + 'relevo.r16', L['componentes'], L['quad_m'] * 100.0, L['zscale'],
        unreal.Vector(0, 0, 0), material, 2, ROTULO,
        ['Grama', 'Floresta', 'Rocha', 'Sombrio', 'Areia', 'Neve'],
        '/Game/EclipseZero/Mundo/Terreno/Camadas', DADOS[:-1])
    r['paisagem'] = p.get_actor_label() if p else 'falhou'
    if p:
        b = p.get_actor_bounds(False)
        r['limites_m'] = [round(b[1].x * 2 / 100), round(b[1].y * 2 / 100), round(b[1].z * 2 / 100)]
LES.save_current_level()
r['salvo'] = salvar_mapa(P)
r['proxies'] = len([a for a in EAS.get_all_level_actors() if isinstance(a, unreal.LandscapeStreamingProxy)])
r['perfil'] = P['nome']
print('MUNDO8K ' + json.dumps(r, ensure_ascii=False))
