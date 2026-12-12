"""Importa os ÍCONES DOS PODERES para a barra da HUD (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/UI/importar_icones_poderes.py
Origem: Data/UI/Poderes/icone_<id>.png (desenhados por Tools/UI/gerar_icones_poderes.py). Destino:
/Game/EclipseZero/UI/Poderes/T_Poder_<Nome> (grupo UI, sem mipmaps, compressão de ícone). Imprime ICONES_PODERES {json}."""
import json

import unreal

ORIGEM = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/UI/Poderes/'
PASTA = '/Game/EclipseZero/UI/Poderes'
NOMES = {'corte_arcano': 'T_Poder_CorteArcano', 'lamina_dimensional': 'T_Poder_LaminaDimensional',
         'explosao_arcana': 'T_Poder_ExplosaoArcana', 'avanco_dimensional': 'T_Poder_AvancoDimensional',
         'retorno_aurora': 'T_Poder_RetornoAurora'}
r = {'texturas': {}, 'erros': []}
tarefas = []
for origem, nome in NOMES.items():
    t = unreal.AssetImportTask()
    t.filename = ORIGEM + 'icone_%s.png' % origem
    t.destination_path = PASTA
    t.destination_name = nome
    t.automated = True
    t.replace_existing = True
    t.save = True
    tarefas.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tarefas)
for nome in NOMES.values():
    tex = unreal.EditorAssetLibrary.load_asset(PASTA + '/' + nome)
    if not tex:
        r['erros'].append('não importou: ' + nome)
        continue
    tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    unreal.EditorAssetLibrary.save_loaded_asset(tex, False)
    r['texturas'][nome] = [tex.blueprint_get_size_x(), tex.blueprint_get_size_y()]
print('ICONES_PODERES ' + json.dumps(r, ensure_ascii=False))
