"""Importa a fauna do jogo original (GLB com esqueleto e animações) para a Unreal (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/importar_fauna.py [nome ...]
Origem (só leitura): EclipseZero_Original/.../assets/Creatures/<grupo>/<nome>/<nome>.glb.
Destino: /Game/EclipseZero/Characters/Fauna/<nome>/ (malha esquelética, esqueleto, animações idle/andar/trotar/
correr/comer/sentar/dormir/…, materiais e texturas), pelo importador glTF nativo (Interchange), como o Lobo-Raiz.
Pula o que já foi importado. Imprime FAUNA_IMPORT {json}.
"""
import json
import os
import sys

import unreal

ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/assets/Creatures/'
DESTINO = '/Game/EclipseZero/Characters/Fauna/'
ANIMAIS = {
    'ovelha': 'DomesticAnimals/ovelha', 'cabra': 'DomesticAnimals/cabra', 'galinha': 'DomesticAnimals/galinha',
    'galinha_preta': 'DomesticAnimals/galinha_preta', 'galinha_ruiva': 'DomesticAnimals/galinha_ruiva',
    'cavalo': 'Mounts/cavalo', 'cavalo_negro': 'Mounts/cavalo_negro', 'cavalo_tordilho': 'Mounts/cavalo_tordilho',
    'raposa': 'Wildlife/Mammals/raposa', 'lobo_cinzento': 'Wildlife/Mammals/lobo_cinzento',
    'beagle': 'Pets/Dogs/beagle', 'cao_pequeno': 'Pets/Dogs/cao_pequeno', 'gato_malhado': 'Pets/Cats/gato_malhado',
    'cao_neve': 'Pets/Dogs/cao_neve',
}
EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
nomes = sys.argv[1:] or list(ANIMAIS)
r = {'importados': {}, 'pulados': [], 'erros': []}
for n in nomes:
    pasta = DESTINO + n
    if EAL.does_directory_exist(pasta) and EAL.list_assets(pasta, recursive=True):
        r['pulados'].append(n)
        continue
    arq = ORIGEM + ANIMAIS[n] + '/' + n + '.glb'
    if not os.path.exists(arq):
        r['erros'].append('sem arquivo: ' + arq)
        continue
    t = unreal.AssetImportTask()
    t.filename = arq
    t.destination_path = pasta
    t.automated = True
    t.replace_existing = True
    t.save = True
    AT.import_asset_tasks([t])
    ativos = EAL.list_assets(pasta, recursive=True)
    sk = [a for a in ativos if isinstance(EAL.load_asset(a), unreal.SkeletalMesh)]
    an = [a.split('.')[-1] for a in ativos if isinstance(EAL.load_asset(a), unreal.AnimSequence)]
    r['importados'][n] = {'malha': sk[0].split('.')[0] if sk else None, 'animacoes': len(an)}
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('FAUNA_IMPORT ' + json.dumps(r, ensure_ascii=False))
