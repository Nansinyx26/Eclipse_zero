"""Importa a DUBLAGEM preparada de um morador (Tools/Audio/preparar_voz_npc.py) para a Unreal (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Audio/importar_voz_npc.py <id>        (ex.: aur_bento)
Lê Data/Audio/VO/NPCs/<id>/falas.json e importa cada WAV como SoundWave em /Game/EclipseZero/Audio/VO/NPCs/<id>/
com o nome SW_<id>_<código> (código = FNV-1a do texto, o mesmo do original: o jogo acha a voz pelo texto da fala).
Idempotente (reimporta por cima). Salva os assets. Imprime VOZ_IMPORTADA {json}."""
import json
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
nid = sys.argv[1] if sys.argv[1:] else 'aur_bento'
destino = '/Game/EclipseZero/Audio/VO/NPCs/' + nid
tab = json.load(open(RAIZ + 'Data/Audio/VO/NPCs/%s/falas.json' % nid, encoding='utf-8'))
r = {'id': nid, 'importadas': [], 'erros': []}
tarefas = []
for f in tab['falas']:
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', RAIZ + f['wav'])
    t.set_editor_property('destination_path', destino)
    t.set_editor_property('destination_name', 'SW_%s_%s' % (nid, f['codigo']))
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', True)
    tarefas.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tarefas)
for f in tab['falas']:
    caminho = '%s/SW_%s_%s' % (destino, nid, f['codigo'])
    s = EAL.load_asset(caminho)
    if isinstance(s, unreal.SoundWave):
        r['importadas'].append({'codigo': f['codigo'], 'tipo': f['tipo'], 'duracao': round(s.get_editor_property('duration'), 2)})
    else:
        r['erros'].append('não importou: ' + f['codigo'])
print('VOZ_IMPORTADA ' + json.dumps(r, ensure_ascii=True))
