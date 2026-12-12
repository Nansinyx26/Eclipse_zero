"""Exporta / importa o relevo do Landscape de L_Eclipse_Mundo (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/relevo_ue.py exportar Data/Mundo/relevo_atual.png
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/relevo_ue.py importar Data/Mundo/relevo_novo.png
Formato: PNG RGBA 8 bits, 2017×2017 (1 m por pixel, o Landscape tem escala 100 e origem em −1008 m); a altura de
16 bits da Unreal vai em R (byte alto) e G (byte baixo). Altura em cm = (H − 32768) / 128 × 100 + 100.
O relevo novo é gerado fora da Unreal por Tools/Mundo/gerar_relevo.py (numpy). Imprime RELEVO {json}.
"""
import json
import os
import sys

import unreal

modo, arquivo = sys.argv[1], os.path.abspath(sys.argv[2])
N = 2017
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAL = unreal.EditorAssetLibrary
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not mundo.get_path_name().startswith('/Game/EclipseZero/Maps/L_Eclipse_Mundo'):
    LES.load_level('/Game/EclipseZero/Maps/L_Eclipse_Mundo')
    mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
# World Partition: os pedaços do terreno só existem no editor quando carregados; carrega todos os proxies
WPL = unreal.WorldPartitionBlueprintLibrary
guids = [d.guid for d in WPL.get_actor_descs() if 'LandscapeStreamingProxy' in str(d.native_class)]
if guids:
    WPL.load_actors(guids)
land = [a for a in EAS.get_all_level_actors() if a.get_class().get_name() == 'Landscape'][0]
rt = unreal.RenderingLibrary.create_render_target2d(mundo, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA8, unreal.LinearColor(0, 0, 0, 1), False)
r = {'modo': modo, 'arquivo': arquivo}
if modo == 'zerar':
    # O template Open World tem a camada de edição 1 ("Flat Middle"), somada à base. O relevo gerado já é o
    # resultado final, então essa camada vai para o valor neutro (32768 = R 128, G 0).
    unreal.RenderingLibrary.clear_render_target2d(mundo, rt, unreal.LinearColor(128.0 / 255.0, 0.0, 0.0, 1.0))
    r['ok'] = land.landscape_import_heightmap_from_render_target(rt, True, int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
elif modo == 'exportar':
    r['ok'] = land.landscape_export_heightmap_to_render_target(rt, True, True)
    unreal.RenderingLibrary.export_render_target(mundo, rt, os.path.dirname(arquivo), os.path.basename(arquivo))
    r['bytes'] = os.path.getsize(arquivo) if os.path.exists(arquivo) else 0
else:
    # PNG -> textura sem compressão, sem mips, filtro "mais próximo" -> desenhada 1:1 no render target -> Landscape
    pasta = '/Game/EclipseZero/Maps/Relevo'
    t = unreal.AssetImportTask()
    t.filename = arquivo
    t.destination_path = pasta
    t.destination_name = 'T_Relevo'
    t.automated = True
    t.replace_existing = True
    t.save = False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tex = EAL.load_asset(pasta + '/T_Relevo')
    tex.set_editor_property('srgb', False)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('filter', unreal.TextureFilter.TF_NEAREST)
    tex.set_editor_property('never_stream', True)
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_PIXELS2D)
    EAL.save_loaded_asset(tex, False)
    canvas, tam, ctx = unreal.RenderingLibrary.begin_draw_canvas_to_render_target(mundo, rt)
    canvas.draw_texture(tex, unreal.Vector2D(0, 0), unreal.Vector2D(N, N), unreal.Vector2D(0, 0), unreal.Vector2D(1, 1),
                        unreal.LinearColor(1, 1, 1, 1), unreal.BlendMode.BLEND_OPAQUE, 0.0, unreal.Vector2D(0.5, 0.5))
    unreal.RenderingLibrary.end_draw_canvas_to_render_target(mundo, ctx)
    # confere: amostra o centro do render target antes de aplicar
    px = unreal.RenderingLibrary.read_render_target_raw_pixel(mundo, rt, N // 2, N // 2)
    r['centro_rg'] = [round(px.r * 255), round(px.g * 255)]
    r['ok'] = land.landscape_import_heightmap_from_render_target(rt, True)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('RELEVO ' + json.dumps(r))
