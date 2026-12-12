"""Importa as texturas de piso geradas (Data/Pisos/<padrao>/, Tools/Blender/gerar_pisos.py) e cria uma instância do
M_EZ_Piso por padrão (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Pisos/importar_pisos.py [padroes...]
Texturas -> /Game/EclipseZero/Environment/Ground/Textures/<Medieval|Cyberpunk>/<Nome>/
  BC: sRGB, compressão padrão, grupo World | N: TC_Normalmap (já DirectX, sem inverter o verde), WorldNormalMap |
  ARH: linear, TC_Masks, WorldSpecular.
Instância -> /Game/EclipseZero/Environment/Ground/<Medieval|Cyberpunk>/MI_Piso_<Nome> (TamanhoLadrilho e Relevo do
info.json; tom, sujeira e musgo do ESTILO abaixo). Imprime IMPORT_PISOS {json}."""
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
MESTRE = '/Game/EclipseZero/Environment/Ground/MasterMaterials/M_EZ_Piso'
# estilo por padrão: (família, tom RGB, variação, sujeira, musgo, aspereza×)
ESTILO = {
    'paralelepipedo': ('Medieval', (1.0, 1.0, 1.0), 0.12, 0.55, 0.12, 1.0),
    'lajes': ('Medieval', (0.9, 0.88, 0.85), 0.08, 0.35, 0.32, 1.0),
    'blocos': ('Medieval', (0.82, 0.82, 0.8), 0.06, 0.30, 0.0, 1.0),
    'espinha': ('Medieval', (0.95, 0.92, 0.9), 0.10, 0.45, 0.06, 1.0),
    'castelo': ('Medieval', (0.86, 0.85, 0.82), 0.05, 0.15, 0.0, 0.95),
    'fortaleza': ('Medieval', (1.0, 1.0, 1.05), 0.08, 0.30, 0.12, 1.0),
    'terra': ('Medieval', (1.0, 1.0, 1.0), 0.10, 0.0, 0.0, 1.0),
    'terra_pedras': ('Medieval', (1.0, 1.0, 1.0), 0.10, 0.10, 0.05, 1.0),
    'madeira': ('Medieval', (1.0, 1.0, 1.0), 0.12, 0.25, 0.08, 1.0),
    'asfalto': ('Cyberpunk', (1.0, 1.0, 1.0), 0.08, 0.35, 0.0, 1.0),
    'concreto': ('Cyberpunk', (0.78, 0.78, 0.78), 0.06, 0.25, 0.0, 1.0),
    'concreto_rachado': ('Cyberpunk', (0.8, 0.8, 0.8), 0.10, 0.5, 0.04, 1.0),
    'chapa': ('Cyberpunk', (1.0, 1.0, 1.0), 0.05, 0.3, 0.0, 1.0),
    'painel': ('Cyberpunk', (1.0, 1.0, 1.0), 0.06, 0.15, 0.0, 1.0),
    'grade': ('Cyberpunk', (1.0, 1.0, 1.0), 0.06, 0.4, 0.0, 1.0),
    'industrial': ('Cyberpunk', (1.0, 1.0, 1.0), 0.08, 0.35, 0.0, 1.0),
    'subterraneo': ('Cyberpunk', (0.82, 0.82, 0.84), 0.10, 0.5, 0.03, 1.0),
}
# parâmetros extras por padrão (metal e emissão do M_EZ_Piso)
EXTRA = {'chapa': {'Metalico': 1.0}, 'painel': {'Metalico': 0.7}, 'grade': {'Metalico': 0.9},
         'industrial': {'Metalico': 0.9}}
padroes = sys.argv[1:] or [p for p in ESTILO if os.path.exists(RAIZ + 'Data/Pisos/%s/info.json' % p)]
r = {'importados': {}, 'erros': []}


def importar(arq, destino, nome):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', arq)
    t.set_editor_property('destination_path', destino)
    t.set_editor_property('destination_name', nome)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    AT.import_asset_tasks([t])
    return EAL.load_asset(destino + '/' + nome)


for p in padroes:
    info = json.load(open(RAIZ + 'Data/Pisos/%s/info.json' % p, encoding='utf-8'))
    fam, tom, var, suj, musgo, asp = ESTILO.get(p, ('Medieval', (1, 1, 1), 0.08, 0.3, 0.0, 1.0))
    N = info['nome']
    destino = '/Game/EclipseZero/Environment/Ground/Textures/%s/%s' % (fam, N)
    tex = {}
    mapas = {'BC': (True, unreal.TextureCompressionSettings.TC_DEFAULT, unreal.TextureGroup.TEXTUREGROUP_WORLD),
                                   'N': (False, unreal.TextureCompressionSettings.TC_NORMALMAP, unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP),
             'ARH': (False, unreal.TextureCompressionSettings.TC_MASKS, unreal.TextureGroup.TEXTUREGROUP_WORLD_SPECULAR)}
    if os.path.exists(RAIZ + 'Data/Pisos/%s/T_%s_E.png' % (p, N)):
        mapas['E'] = (False, unreal.TextureCompressionSettings.TC_MASKS, unreal.TextureGroup.TEXTUREGROUP_WORLD)
    for k, (srgb, comp, grupo) in mapas.items():
        nome = 'T_%s_%s' % (N, k)
        t = importar(RAIZ + 'Data/Pisos/%s/%s.png' % (p, nome), destino, nome)
        if not t:
            r['erros'].append('não importou ' + nome)
            continue
        t.set_editor_property('srgb', srgb)
        t.set_editor_property('compression_settings', comp)
        t.set_editor_property('lod_group', grupo)
        if k == 'N':
            t.set_editor_property('flip_green_channel', False)
        EAL.save_loaded_asset(t, False)
        tex[k] = t
    if len(tex) < 3 or not EAL.does_asset_exist(MESTRE):
        continue
    pasta_mi = '/Game/EclipseZero/Environment/Ground/%s' % fam
    nome_mi = 'MI_Piso_%s' % N
    mi = EAL.load_asset(pasta_mi + '/' + nome_mi) if EAL.does_asset_exist(pasta_mi + '/' + nome_mi) else \
        AT.create_asset(nome_mi, pasta_mi, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, EAL.load_asset(MESTRE))
    MEL.set_material_instance_texture_parameter_value(mi, 'Cor', tex['BC'])
    MEL.set_material_instance_texture_parameter_value(mi, 'Normal', tex['N'])
    MEL.set_material_instance_texture_parameter_value(mi, 'ARH', tex['ARH'])
    MEL.set_material_instance_scalar_parameter_value(mi, 'TamanhoLadrilho', float(info['ladrilho_cm']))
    MEL.set_material_instance_scalar_parameter_value(mi, 'Relevo', min(1.0, float(info.get('relevo_cm', 4.0)) / 8.0))
    MEL.set_material_instance_scalar_parameter_value(mi, 'VariacaoTom', var)
    MEL.set_material_instance_scalar_parameter_value(mi, 'Sujeira', suj)
    MEL.set_material_instance_scalar_parameter_value(mi, 'Musgo', musgo)
    MEL.set_material_instance_scalar_parameter_value(mi, 'AsperezaMult', asp)
    MEL.set_material_instance_vector_parameter_value(mi, 'Tom', unreal.LinearColor(tom[0], tom[1], tom[2], 1.0))
    for k_, v_ in EXTRA.get(p, {}).items():
        MEL.set_material_instance_scalar_parameter_value(mi, k_, v_)
    if 'E' in tex:
        MEL.set_material_instance_static_switch_parameter_value(mi, 'TemEmissao', True)
        MEL.set_material_instance_texture_parameter_value(mi, 'Emissao', tex['E'])
    MEL.update_material_instance(mi)
    EAL.save_loaded_asset(mi, False)
    r['importados'][p] = {'mi': pasta_mi + '/' + nome_mi, 'ladrilho_cm': info['ladrilho_cm'], 'relevo_cm': info.get('relevo_cm')}
print('IMPORT_PISOS ' + json.dumps(r, ensure_ascii=False))
