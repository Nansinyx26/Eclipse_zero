"""Importa o retrato do Kael definitivo para a HUD (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/UI/importar_retrato.py
Origem: Data/UI/kael_retrato_hud.png (recorte de Docs/Evidencias/Kael_Rosto/kael_def_tres.png, rosto de frente do
MetaHuman definitivo no jogo). Destino: /Game/EclipseZero/UI/T_Kael_RetratoHUD (UI, sem mipmaps). Imprime RETRATO {json}.
"""
import json

import unreal

t = unreal.AssetImportTask()
t.filename = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/UI/kael_retrato_hud.png'
t.destination_path = '/Game/EclipseZero/UI'
t.destination_name = 'T_Kael_RetratoHUD'
t.automated = True
t.replace_existing = True
t.save = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
tex = unreal.EditorAssetLibrary.load_asset('/Game/EclipseZero/UI/T_Kael_RetratoHUD')
if tex:
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    unreal.EditorAssetLibrary.save_loaded_asset(tex, False)
print('RETRATO ' + json.dumps({'textura': tex.get_path_name() if tex else None,
                               'tamanho': [tex.blueprint_get_size_x(), tex.blueprint_get_size_y()] if tex else None}))
