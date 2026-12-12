"""Importa imagens de interface do original como texturas de UI (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/importar_ui.py
assets/images/capa.jpg -> /Game/EclipseZero/UI/Menu/T_Capa (fundo do menu principal; grupo UI, sem mips, sem streaming).
Imprime UI_IMPORT {json}.
"""
import json

import unreal

ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/'
ITENS = [('assets/images/capa.jpg', '/Game/EclipseZero/UI/Menu', 'T_Capa')]
EAL = unreal.EditorAssetLibrary
r = {}
for arq, pasta, nome in ITENS:
    t = unreal.AssetImportTask()
    t.filename = ORIGEM + arq
    t.destination_path = pasta
    t.destination_name = nome
    t.automated = True
    t.replace_existing = True
    t.save = False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tex = EAL.load_asset('%s/%s' % (pasta, nome))
    if not tex:
        r[nome] = 'falhou'
        continue
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('never_stream', True)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    EAL.save_loaded_asset(tex, False)
    r[nome] = [tex.blueprint_get_size_x(), tex.blueprint_get_size_y()]
print('UI_IMPORT ' + json.dumps(r))
