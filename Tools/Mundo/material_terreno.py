"""Material do terreno do mundo expandido, com camadas e parallax (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/material_terreno.py
- Importa as texturas procedurais (Data/Mundo8k/Texturas, Tools/Mundo/gerar_texturas_terreno.py) para
  /Game/EclipseZero/Mundo/Terreno/Texturas (normais sem sRGB e com compressão de normal; alturas lineares).
- Cria /Game/EclipseZero/Mundo/Terreno/M_Terreno_8k:
  camadas Grama, Floresta, Rocha, Sombrio, Areia, Neve (Landscape Layer Blend, mistura por peso);
  Parallax Occlusion Mapping (função da engine) sobre T_Terreno_Alturas, com o canal escolhido pelos pesos das camadas
  (R = grama+floresta, G = rocha+sombrio, B = areia, A = neve) -> um único POM para o terreno todo;
  Quality Switch: na qualidade Baixa (Android baixo) usa as UVs sem parallax.
  Parâmetros: Parallax_Altura, Parallax_PassosMin/Max, Ladrilho_m (tamanho da repetição).
Imprime MAT_TERRENO {json}.
"""
import json
import os

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
PASTA = '/Game/EclipseZero/Mundo/Terreno'
TEX = PASTA + '/Texturas'
CAMADAS = ['Grama', 'Floresta', 'Rocha', 'Sombrio', 'Areia', 'Neve']
NORMAL = {'Grama': 'Organico', 'Floresta': 'Organico', 'Rocha': 'Rocha', 'Sombrio': 'Rocha', 'Areia': 'Areia', 'Neve': 'Neve'}
ASPEREZA = {'Grama': 0.88, 'Floresta': 0.92, 'Rocha': 0.78, 'Sombrio': 0.62, 'Areia': 0.9, 'Neve': 0.45}
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
r = {'erros': []}


def importar():
    tarefas = []
    for f in sorted(os.listdir(RAIZ + 'Data/Mundo8k/Texturas')):
        if not f.endswith('.png'):
            continue
        t = unreal.AssetImportTask()
        t.filename = RAIZ + 'Data/Mundo8k/Texturas/' + f
        t.destination_path = TEX
        t.replace_existing = True
        t.automated = True
        t.save = False
        tarefas.append(t)
    AT.import_asset_tasks(tarefas)
    for f in sorted(os.listdir(RAIZ + 'Data/Mundo8k/Texturas')):
        nome = f[:-4]
        tx = EAL.load_asset('%s/%s' % (TEX, nome))
        if not tx:
            r['erros'].append('textura não importou: ' + nome)
            continue
        if nome.endswith('_N'):
            tx.set_editor_property('srgb', False)
            tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
        elif nome == 'T_Terreno_Alturas':
            tx.set_editor_property('srgb', False)
            tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS)
        EAL.save_loaded_asset(tx, False)
    r['texturas'] = len(EAL.list_assets(TEX, recursive=False))


def no(mat, classe, x, y):
    return MEL.create_material_expression(mat, classe, x, y)


def ligar(a, sa, b, sb):
    if not MEL.connect_material_expressions(a, sa, b, sb):
        r['erros'].append('ligação falhou: %s.%s -> %s.%s' % (a.get_name(), sa, b.get_name(), sb))


def escalar(mat, nome, valor, x, y):
    e = no(mat, unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property('parameter_name', nome)
    e.set_editor_property('default_value', valor)
    return e


def mistura(mat, x, y):
    b = no(mat, unreal.MaterialExpressionLandscapeLayerBlend, x, y)
    lst = []
    for c in CAMADAS:
        li = unreal.LayerBlendInput()
        li.set_editor_property('layer_name', c)
        li.set_editor_property('blend_type', unreal.LandscapeLayerBlendType.LB_WEIGHT_BLEND)
        li.set_editor_property('preview_weight', 1.0 if c == 'Grama' else 0.0)
        lst.append(li)
    b.set_editor_property('layers', lst)
    return b


def amostra(mat, textura, uv, x, y, normal=False):
    s = no(mat, unreal.MaterialExpressionTextureSample, x, y)
    s.set_editor_property('texture', EAL.load_asset('%s/%s' % (TEX, textura)))
    s.set_editor_property('sampler_source', unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
    if normal:
        s.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    ligar(uv, '', s, 'UVs')
    return s


def material():
    caminho = PASTA + '/M_Terreno_8k'
    if EAL.does_asset_exist(caminho):
        mat = EAL.load_asset(caminho)
        MEL.delete_all_material_expressions(mat)
    else:
        mat = AT.create_asset('M_Terreno_8k', PASTA, unreal.Material, unreal.MaterialFactoryNew())
    # coordenadas da paisagem: repetição a cada Ladrilho_m (em quads de 2 m)
    coords = no(mat, unreal.MaterialExpressionLandscapeLayerCoords, -2200, 0)
    coords.set_editor_property('mapping_scale', 2.0)          # 2 quads = 4 m por repetição
    # pesos das camadas -> canal do parallax (R grama+floresta, G rocha+sombrio, B areia, A neve)
    amost = {}
    for i, c in enumerate(CAMADAS):
        s = no(mat, unreal.MaterialExpressionLandscapeLayerSample, -2200, 200 + i * 80)
        s.set_editor_property('parameter_name', c)
        s.set_editor_property('preview_weight', 1.0 if c == 'Grama' else 0.0)
        amost[c] = s

    def somar(a, b, x, y):
        e = no(mat, unreal.MaterialExpressionAdd, x, y)
        ligar(a, '', e, 'A')
        ligar(b, '', e, 'B')
        return e

    def juntar(a, b, x, y):
        e = no(mat, unreal.MaterialExpressionAppendVector, x, y)
        ligar(a, '', e, 'A')
        ligar(b, '', e, 'B')
        return e

    org = somar(amost['Grama'], amost['Floresta'], -1950, 220)
    roc = somar(amost['Rocha'], amost['Sombrio'], -1950, 320)
    canal = juntar(juntar(org, roc, -1800, 260), juntar(amost['Areia'], amost['Neve'], -1800, 420), -1650, 320)
    # parallax occlusion mapping (função da engine)
    pom = no(mat, unreal.MaterialExpressionMaterialFunctionCall, -1450, 0)
    pom.set_material_function(unreal.load_asset('/Engine/Functions/Engine_MaterialFunctions01/Texturing/ParallaxOcclusionMapping'))
    alt = no(mat, unreal.MaterialExpressionTextureObject, -1700, -260)
    alt.set_editor_property('texture', EAL.load_asset(TEX + '/T_Terreno_Alturas'))
    ligar(alt, '', pom, 'Heightmap Texture')
    ligar(escalar(mat, 'Parallax_Altura', 0.06, -1700, -160), '', pom, 'Height Ratio')
    ligar(escalar(mat, 'Parallax_PassosMin', 8.0, -1700, -100), '', pom, 'Min Steps')
    ligar(escalar(mat, 'Parallax_PassosMax', 32.0, -1700, -40), '', pom, 'Max Steps')
    ligar(coords, '', pom, 'UVs')
    ligar(canal, '', pom, 'Heightmap Channel')
    ligar(escalar(mat, 'Parallax_PlanoReferencia', 1.0, -1700, 60), '', pom, 'Reference Plane')
    # qualidade baixa (Android baixo) sem parallax
    q = no(mat, unreal.MaterialExpressionQualitySwitch, -1150, 0)
    ligar(pom, 'Parallax UVs', q, 'Default')
    ligar(coords, '', q, 'Low')
    cor = mistura(mat, -400, -300)
    nor = mistura(mat, -400, 300)
    asp = mistura(mat, -400, 800)
    for i, c in enumerate(CAMADAS):
        sc = amostra(mat, 'T_Terreno_%s_C' % c, q, -900, -600 + i * 180)
        ligar(sc, 'RGB', cor, 'Layer ' + c)
        sn = amostra(mat, 'T_Terreno_%s_N' % NORMAL[c], q, -900, 500 + i * 180, normal=True)
        ligar(sn, 'RGB', nor, 'Layer ' + c)
        k = no(mat, unreal.MaterialExpressionConstant, -700, 900 + i * 60)
        k.set_editor_property('r', ASPEREZA[c])
        ligar(k, '', asp, 'Layer ' + c)
    MEL.connect_material_property(cor, '', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(nor, '', unreal.MaterialProperty.MP_NORMAL)
    MEL.connect_material_property(asp, '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.layout_material_expressions(mat)
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat, False)
    r['material'] = mat.get_path_name()
    r['nos'] = MEL.get_num_material_expressions(mat)


importar()
material()
print('MAT_TERRENO ' + json.dumps(r, ensure_ascii=False))
