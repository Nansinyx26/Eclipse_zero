"""Atualiza a lista de tipos de grama (NamedGrassTypes) em TODOS os pedaços da paisagem do mundo aberto no editor
(PIE parado). Necessário depois de mudar a saída de grama do material do terreno: com o World Partition, só os
pedaços carregados recebem a atualização, e o jogo carrega os outros sem grama.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/atualizar_grama_paisagem.py
Carrega todos os atores do World Partition, reatribui o material da paisagem e salva. Imprime GRAMA_PAISAGEM {json}.
"""
import json

import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
WPL = unreal.WorldPartitionBlueprintLibrary
descs = [d.guid for d in WPL.get_actor_descs() if 'Landscape' in str(d.native_class)]
if descs:
    WPL.load_actors(descs)
r = {'carregados': len(descs)}
for L in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Landscape):
    L.set_editor_property('landscape_material', L.get_editor_property('landscape_material'))
tot = com = 0
for p in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.LandscapeProxy):
    for c in p.get_components_by_class(unreal.LandscapeComponent):
        tot += 1
        com += 1 if c.get_grass_types_bp() else 0
# reatribuir o material atualiza a memória mas não marca os pacotes (atores externos) como alterados: sem isso o
# "salvar" não grava nada e o jogo continua carregando os pedaços sem grama do disco
for p in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.LandscapeProxy):
    p.modify()
    for c in p.get_components_by_class(unreal.LandscapeComponent):
        c.modify()
r['componentes'] = tot
r['com_grama'] = com
r['salvou'] = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('GRAMA_PAISAGEM ' + json.dumps(r))
