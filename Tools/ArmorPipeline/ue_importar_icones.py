"""Importa os ícones do inventário (Data/UI/Icones/T_Icone_*.png, de icones_inventario.py) para /Game/EclipseZero/UI/Icones
como textura de interface (UserInterface2D, sem mips, grupo UI). Não sobrescreve um ícone que já existe, a não ser com
o argumento 'substituir'. Uso (editor aberto, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_importar_icones.py [substituir] [renomear:<de>=<para>]
Imprime ICONES_UE {json}.
"""
import glob
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
DESTINO = '/Game/EclipseZero/UI/Icones'
args = sys.argv[1:]
substituir = 'substituir' in args
renomear = dict(a.split(':', 1)[1].split('=', 1) for a in args if a.startswith('renomear:'))
R = {'importados': [], 'pulados': [], 'erros': []}
tarefas = []
for png in sorted(glob.glob(RAIZ + 'Data/UI/Icones/T_Icone_*.png')):
    nome = os.path.splitext(os.path.basename(png))[0]
    nome = renomear.get(nome, nome)
    caminho = DESTINO + '/' + nome
    if unreal.EditorAssetLibrary.does_asset_exist(caminho) and not substituir:
        R['pulados'].append(nome)
        continue
    t = unreal.AssetImportTask()
    t.filename = png
    t.destination_path = DESTINO
    t.destination_name = nome
    t.automated = True
    t.replace_existing = substituir
    t.save = False
    tarefas.append((t, caminho))
if tarefas:
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t for t, _ in tarefas])
for t, caminho in tarefas:
    tex = unreal.EditorAssetLibrary.load_asset(caminho)
    if not isinstance(tex, unreal.Texture2D):
        R['erros'].append(caminho)
        continue
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property('srgb', True)
    unreal.EditorAssetLibrary.save_loaded_asset(tex, False)
    R['importados'].append(caminho)
print('ICONES_UE ' + json.dumps(R, ensure_ascii=False))
