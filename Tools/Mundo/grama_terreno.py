"""Grama do mundo pelo Landscape Grass Type (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/grama_terreno.py [densidade=1.0]
Cria /Game/EclipseZero/Mundo/Vegetacao/LGT_Campo (camada Grama) e LGT_Floresta (camada Floresta) com as malhas de
grama realista do Scene_QuarrySlate (tufos "Grass Thatching": altos C/E/F/K, médios G/H/J/L, rasteiros M/O) e do
OvergrownFactoryENV (grama e plantas) e flores do StyleHex_Studio (tufos esparsos). Acrescenta ao M_Terreno_8k uma saída de grama (LandscapeGrassOutput) ligada
aos pesos das camadas Grama e Floresta: a grama nasce em volta da câmera, some com a distância (corte por altura) e
fica fora das estradas (pintadas na camada Areia), da neve, da rocha e do mar. Densidade: multiplicador opcional.
Imprime GRAMA {json}.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
PASTA = '/Game/EclipseZero/Mundo/Vegetacao'
Q = '/Game/Scene_QuarrySlate/'
DENS = float(sys.argv[1].split('=')[1]) if len(sys.argv) > 1 else 1.0
r = {'tipos': {}, 'erros': []}


def malha(nome):
    for base in ('', ):
        pass
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in (ar.get_assets_by_path('/Game/Scene_QuarrySlate', recursive=True) + ar.get_assets_by_path('/Game/OvergrownFactoryENV/Meshes/Foliage', recursive=True)
              + ar.get_assets_by_path('/Game/StyleHex_Studio', recursive=True)):
        if str(a.asset_name) == nome:
            return a.get_asset()
    r['erros'].append('sem malha ' + nome)
    return None


# (malha, densidade, corte inicial cm, corte final cm, escala min, max, sombra)
ALTA = 'SM_Qua_Lim_Grass_Thatching_Common_Set_01_'
CAMPO = [(ALTA + 'C', 50, 4500, 7000, 0.9, 1.5, True), (ALTA + 'E', 50, 4500, 7000, 0.9, 1.5, True),
         (ALTA + 'F', 50, 4500, 7000, 0.9, 1.5, True), (ALTA + 'K', 30, 4500, 7000, 0.9, 1.4, True),
         (ALTA + 'G', 120, 3500, 5500, 0.9, 1.4, False), (ALTA + 'H', 120, 3500, 5500, 0.9, 1.4, False),
         (ALTA + 'J', 120, 3500, 5500, 0.9, 1.4, False), (ALTA + 'L', 120, 3500, 5500, 0.9, 1.4, False),
         (ALTA + 'M', 160, 2200, 3800, 0.9, 1.3, False), (ALTA + 'O', 160, 2200, 3800, 0.9, 1.3, False),
         ('SM_B_Grass_01', 40, 4000, 6500, 0.9, 1.4, True),
         # flores (StyleHex: as únicas flores dos pacotes; em tufos esparsos)
         ('SM_Fol_Flower_Clump_1', 8, 4000, 6000, 0.7, 1.1, False), ('SM_Fol_Flower_Clump_2', 8, 4000, 6000, 0.7, 1.1, False),
         ('SM_Fol_Flower_Clump_3', 6, 4000, 6000, 0.7, 1.1, False), ('SM_Fol_Flower_Clump_4', 6, 4000, 6000, 0.7, 1.1, False)]
FLORESTA = [(ALTA + 'G', 80, 3500, 5500, 0.9, 1.4, False), (ALTA + 'J', 80, 3500, 5500, 0.9, 1.4, False),
            (ALTA + 'M', 120, 2200, 3800, 0.9, 1.3, False), (ALTA + 'O', 120, 2200, 3800, 0.9, 1.3, False),
            ('SM_B_Grass_02', 40, 4000, 6500, 0.9, 1.4, True), ('SM_Plant_A_01', 6, 5000, 8000, 0.8, 1.3, True),
            ('SM_Plant_A_02', 6, 5000, 8000, 0.8, 1.3, True), ('SM_Plant_A_03', 6, 5000, 8000, 0.8, 1.3, True),
            ('SM_Fol_Flower_Clump_2', 4, 4000, 6000, 0.7, 1.0, False), ('SM_Fol_Plant_3', 6, 4000, 6500, 0.8, 1.2, False)]


def tipo(nome, lista):
    caminho = PASTA + '/' + nome
    g = EAL.load_asset(caminho) if EAL.does_asset_exist(caminho) else \
        AT.create_asset(nome, PASTA, unreal.LandscapeGrassType, unreal.LandscapeGrassTypeFactory())
    vs = []
    for nm, dens, c0, c1, s0, s1, sombra in lista:
        m = malha(nm)
        if not m:
            continue
        v = unreal.GrassVariety()
        v.set_editor_property('grass_mesh', m)
        v.set_editor_property('grass_density', unreal.PerPlatformFloat(default=dens * DENS))
        v.set_editor_property('start_cull_distance', unreal.PerPlatformInt(default=c0))
        v.set_editor_property('end_cull_distance', unreal.PerPlatformInt(default=c1))
        v.set_editor_property('scaling', unreal.GrassScaling.UNIFORM)
        v.set_editor_property('scale_x', unreal.FloatInterval(s0, s1))
        v.set_editor_property('random_rotation', True)
        v.set_editor_property('align_to_surface', True)
        v.set_editor_property('cast_dynamic_shadow', sombra)
        v.set_editor_property('use_grid', True)
        v.set_editor_property('placement_jitter', 1.0)
        vs.append(v)
    g.set_editor_property('grass_varieties', vs)
    EAL.save_loaded_asset(g, False)
    r['tipos'][nome] = len(vs)
    return g


campo = tipo('LGT_Campo', CAMPO)
floresta = tipo('LGT_Floresta', FLORESTA)

# Saída de grama no material do terreno (amostras de camada próprias; não mexe no resto do material)
mat = EAL.load_asset('/Game/EclipseZero/Mundo/Terreno/M_Terreno_8k')
# Apaga as saídas de grama anteriores e as amostras de camada ligadas a elas (o material só pode ter uma saída)
saidas = [e for e in MEL.get_material_expressions(mat) if isinstance(e, unreal.MaterialExpressionLandscapeGrassOutput)]
for e in saidas:
    for entrada in MEL.get_inputs_for_material_expression(mat, e):
        if isinstance(entrada, unreal.MaterialExpressionLandscapeLayerSample):
            MEL.delete_material_expression(mat, entrada)
    MEL.delete_material_expression(mat, e)
r['saidas_apagadas'] = len(saidas)
if True:
    out = MEL.create_material_expression(mat, unreal.MaterialExpressionLandscapeGrassOutput, 400, 1400)
    gi_c = unreal.GrassInput()
    gi_c.set_editor_property('name', 'Campo')
    gi_c.set_editor_property('grass_type', campo)
    gi_f = unreal.GrassInput()
    gi_f.set_editor_property('name', 'Floresta')
    gi_f.set_editor_property('grass_type', floresta)
    out.set_editor_property('grass_types', [gi_c, gi_f])
    for i, (camada, pino) in enumerate((('Grama', 'Campo'), ('Floresta', 'Floresta'))):
        s = MEL.create_material_expression(mat, unreal.MaterialExpressionLandscapeLayerSample, 0, 1400 + i * 120)
        s.set_editor_property('parameter_name', camada)
        s.set_editor_property('preview_weight', 0.0)
        r['ligou_' + pino] = MEL.connect_material_expressions(s, '', out, pino)
    r['saida'] = 'criada'
MEL.recompile_material(mat)
EAL.save_loaded_asset(mat, False)
r['nos_material'] = MEL.get_num_material_expressions(mat)
print('GRAMA ' + json.dumps(r, ensure_ascii=False))
