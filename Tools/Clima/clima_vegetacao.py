"""Liga o clima (MPC_Weather) aos materiais da vegetação e das rochas (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Clima/clima_vegetacao.py [desfazer] [so=<parte do caminho>]
- Mestres dos pacotes do projeto (arbustos GV, grama/flores StyleHex, Overgrown, Mobile44, QuarrySlate, amieiro):
  insere 3 nós Custom (EZ_Clima_Cor/_Asp/_Nor) entre o que já ia para BaseColor/Roughness/Normal e a saída.
- Megaplants: o mestre delas é do plugin da engine (/ProceduralVegetationEditor/.../MA_Foliage_Trees) e NÃO é
  alterado: é duplicado para /Game/EclipseZero/Clima/MA_Foliage_Trees_EZ (com os nós) e as instâncias de material da
  /Game/Megaplant_Library que eram filhas diretas dele passam a ser filhas da cópia ('desfazer' devolve).
Efeitos: Wetness escurece um pouco e dá brilho (folhas e cascas molhadas); SnowAmount cobre de branco o que está
virado para cima (copas, topo das rochas e arbustos). Backup de cada .uasset antes da 1ª mudança em
Saved/bak_clima/vegetacao/. Idempotente. Imprime CLIMA_VEGETACAO {json}.
"""
import json
import os
import shutil
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
BAK = RAIZ + 'Saved/bak_clima/vegetacao/'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
MPC = '/Game/EclipseZero/Clima/MPC_Weather'
PLUGIN_ARVORES = '/ProceduralVegetationEditor/SampleAssets/Materials/MasterMaterials/MA_Foliage_Trees'
COPIA_ARVORES = '/Game/EclipseZero/Clima/MA_Foliage_Trees_EZ'
MESTRES = [
    '/Game/GV_FreeShrubsPack/Materials/MASTER/M_Shrub_Leaf_A_Master_Wind_Opaque',
    '/Game/GV_FreeShrubsPack/Materials/MASTER/M_Shrub_Bark_Master_Wind',
    '/Game/Scene_QuarrySlate/Materials/MSPresets/M_MS_Default_Material_VT/M_MS_Default_Material_VT',
    '/Game/StyleHex_Studio/Shared_Resources/Free_Packs/Master_Materials_STARTER/M_Foliage_Flowers_Master_STARTER',
    '/Game/StyleHex_Studio/Shared_Resources/Free_Packs/Master_Materials_STARTER/M_Foliage_Grass_Master_STARTER',
    '/Game/OvergrownFactoryENV/Material/MasterMaterial/MM_FoliagelMaterial_01',
    '/Game/OvergrownFactoryENV/Material/MasterMaterial/MM_GeneralMaterial_01',
    '/Game/Mobile_Trees_44/Materials/M_Mobile44_Trunk',
    '/Game/Mobile_Trees_44/Materials/M_Mobile44_Leaf',
    '/Game/Prop/Kit_Tree_Alder/Material/Bark_Mat',
]
MASC = """
float neve = saturate(Snow * 1.6 - (1.0 - VN.z) * 2.2) * 0.9;
float wet = Wet * (1.0 - neve);
"""
CODIGO = {
    'Cor': MASC + 'float3 c = C * lerp(1.0, 0.72, wet);\nreturn lerp(c, float3(0.82, 0.85, 0.90), neve);',
    'Asp': MASC + 'return lerp(lerp(R, 0.3, wet), 0.65, neve);',
    'Nor': MASC + 'return normalize(lerp(C, float3(0, 0, 1), neve * 0.4));',
}
SAIDA = {'Cor': MP.MP_BASE_COLOR, 'Asp': MP.MP_ROUGHNESS, 'Nor': MP.MP_NORMAL}
desfazer = 'desfazer' in sys.argv[1:]
so = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('so=')), None)
r = {'materiais': {}, 'erros': [], 'instancias_religadas': 0}


def arquivo(caminho):
    return RAIZ + 'Content/' + caminho[len('/Game/'):] + '.uasset'


def backup(caminho):
    a = arquivo(caminho)
    d = BAK + caminho[len('/Game/'):] + '.uasset'
    if os.path.exists(a) and not os.path.exists(d):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(a, d)


def nome_saida(mat, prop):
    try:
        return str(MEL.get_material_property_input_node_output_name(mat, prop))
    except Exception:
        return ''


PINOS = ['BaseColor', 'Metallic', 'Specular', 'Roughness', 'Anisotropy', 'EmissiveColor', 'Opacity', 'OpacityMask',
         'Normal', 'Tangent', 'WorldPositionOffset', 'SubsurfaceColor', 'ClearCoat', 'ClearCoatRoughness',
         'AmbientOcclusion', 'Refraction', 'PixelDepthOffset', 'ShadingModel', 'Displacement'] + ['CustomizedUV%d' % i for i in range(8)]


def aplicar_atributos(mat, caminho):
    """Materiais com 'Use Material Attributes' (Megaplants, QuarrySlate, Overgrown): Break → nós de clima em
    BaseColor/Roughness/Normal → Make (todos os outros pinos passam direto, inclusive WPO do vento) → saída."""
    MA = MP.MP_MATERIAL_ATTRIBUTES
    nos = MEL.get_material_expressions(mat)
    brk = next((e for e in nos if isinstance(e, unreal.MaterialExpressionBreakMaterialAttributes)
                and str(e.get_editor_property('desc')) == 'EZ_Clima_Break'), None)
    if brk:
        ent = MEL.get_inputs_for_material_expression(mat, brk)
        orig = ent[0] if ent else None
        try:
            saida = str(MEL.get_input_node_output_name_for_material_expression(brk, orig)) if orig else ''
        except Exception:
            saida = ''
    else:
        orig, saida = MEL.get_material_property_input_node(mat, MA), nome_saida(mat, MA)
    for e in nos:
        try:
            if str(e.get_editor_property('desc')).startswith('EZ_Clima') or (
                    isinstance(e, unreal.MaterialExpressionCustom) and str(e.get_editor_property('description')).startswith('EZ_Clima_')):
                MEL.delete_material_expression(mat, e)
        except Exception:
            pass
    if desfazer:
        if orig:
            MEL.connect_material_property(orig, saida, MA)
        MEL.recompile_material(mat)
        EAL.save_loaded_asset(mat, False)
        return 'desfeito'
    if not orig:
        return 'Material Attributes sem ligação (pulado)'

    def no(classe, x, y, desc='EZ_Clima'):
        e = MEL.create_material_expression(mat, classe, x, y)
        e.set_editor_property('desc', desc)
        return e
    brk = no(unreal.MaterialExpressionBreakMaterialAttributes, -900, 2000, 'EZ_Clima_Break')
    mk = no(unreal.MaterialExpressionMakeMaterialAttributes, 200, 2000, 'EZ_Clima_Make')
    if not MEL.connect_material_expressions(orig, saida, brk, ''):
        r['erros'].append(caminho.split('/')[-1] + ': Break não ligou')
    ligados = 0
    for p in PINOS:
        if p in ('BaseColor', 'Roughness', 'Normal'):
            continue
        if MEL.connect_material_expressions(brk, p, mk, p):
            ligados += 1
    col = EAL.load_asset(MPC)
    par = {}
    for i, n in enumerate(['Wetness', 'SnowAmount']):
        p_ = no(unreal.MaterialExpressionCollectionParameter, -600, 2400 + i * 80)
        p_.set_editor_property('collection', col)
        p_.set_editor_property('parameter_name', n)
        par[n] = p_
    vn = no(unreal.MaterialExpressionVertexNormalWS, -600, 2600)
    for j, (k, pino) in enumerate((('Cor', 'BaseColor'), ('Asp', 'Roughness'), ('Nor', 'Normal'))):
        c = MEL.create_material_expression(mat, unreal.MaterialExpressionCustom, -300, 2300 + j * 220)
        c.set_editor_property('description', 'EZ_Clima_' + k)
        c.set_editor_property('code', CODIGO[k])
        c.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1 if k == 'Asp'
                              else unreal.CustomMaterialOutputType.CMOT_FLOAT3)
        ents = []
        for n in ['R' if k == 'Asp' else 'C', 'VN', 'Wet', 'Snow']:
            ci = unreal.CustomInput()
            ci.set_editor_property('input_name', n)
            ents.append(ci)
        c.set_editor_property('inputs', ents)
        ok = MEL.connect_material_expressions(brk, pino, c, 'R' if k == 'Asp' else 'C')
        ok = MEL.connect_material_expressions(vn, '', c, 'VN') and ok
        ok = MEL.connect_material_expressions(par['Wetness'], '', c, 'Wet') and ok
        ok = MEL.connect_material_expressions(par['SnowAmount'], '', c, 'Snow') and ok
        ok = MEL.connect_material_expressions(c, '', mk, pino) and ok
        if not ok:
            r['erros'].append('%s: ligação falhou em %s' % (caminho.split('/')[-1], k))
    MEL.connect_material_property(mk, '', MA)
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat, False)
    s = MEL.get_statistics(mat)
    return 'ok atributos (%d pinos passados; PS %d)' % (ligados, s.num_pixel_shader_instructions)


def aplicar(caminho):
    mat = EAL.load_asset(caminho)
    if not mat:
        return 'não carregou'
    if mat.get_editor_property('use_material_attributes'):
        return aplicar_atributos(mat, caminho)
    nos = MEL.get_material_expressions(mat)
    velhos = {str(e.get_editor_property('description')): e for e in nos if isinstance(e, unreal.MaterialExpressionCustom)
              and str(e.get_editor_property('description')).startswith('EZ_Clima_')}
    orig = {}
    for k, prop in SAIDA.items():
        v = velhos.get('EZ_Clima_' + k)
        if v:
            ent = MEL.get_inputs_for_material_expression(mat, v)
            no_ = ent[0] if ent else None
            saida = ''
            try:
                saida = str(MEL.get_input_node_output_name_for_material_expression(v, no_)) if no_ else ''
            except Exception:
                pass
            orig[k] = (no_, saida)
        else:
            orig[k] = (MEL.get_material_property_input_node(mat, prop), nome_saida(mat, prop))
    for e in nos:
        try:
            if e in velhos.values() or str(e.get_editor_property('desc')).startswith('EZ_Clima'):
                MEL.delete_material_expression(mat, e)
        except Exception:
            pass
    if desfazer:
        for k, prop in SAIDA.items():
            if orig[k][0] and not str(orig[k][0].get_editor_property('desc')).startswith('EZ_Clima'):
                MEL.connect_material_property(orig[k][0], orig[k][1], prop)
        MEL.recompile_material(mat)
        EAL.save_loaded_asset(mat, False)
        return 'desfeito'
    if not orig['Cor'][0]:
        return 'BaseColor sem ligação (pulado)'

    def no(classe, x, y):
        e = MEL.create_material_expression(mat, classe, x, y)
        e.set_editor_property('desc', 'EZ_Clima')
        return e
    col = EAL.load_asset(MPC)
    par = {}
    for i, n in enumerate(['Wetness', 'SnowAmount']):
        p = no(unreal.MaterialExpressionCollectionParameter, -600, 2000 + i * 80)
        p.set_editor_property('collection', col)
        p.set_editor_property('parameter_name', n)
        par[n] = p
    vn = no(unreal.MaterialExpressionVertexNormalWS, -600, 2200)
    if not orig['Asp'][0]:                         # aspereza sem ligação = 0,5 (padrão do material)
        k = no(unreal.MaterialExpressionConstant, -600, 2300)
        k.set_editor_property('r', 0.5)
        orig['Asp'] = (k, '')
    feitos = []
    for j, k in enumerate(['Cor', 'Asp', 'Nor']):
        if not orig[k][0]:
            continue
        c = MEL.create_material_expression(mat, unreal.MaterialExpressionCustom, -300, 2000 + j * 220)
        c.set_editor_property('description', 'EZ_Clima_' + k)
        c.set_editor_property('code', CODIGO[k])
        c.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1 if k == 'Asp'
                              else unreal.CustomMaterialOutputType.CMOT_FLOAT3)
        ents = []
        for n in ['R' if k == 'Asp' else 'C', 'VN', 'Wet', 'Snow']:
            ci = unreal.CustomInput()
            ci.set_editor_property('input_name', n)
            ents.append(ci)
        c.set_editor_property('inputs', ents)
        ok = MEL.connect_material_expressions(orig[k][0], orig[k][1], c, 'R' if k == 'Asp' else 'C')
        ok = MEL.connect_material_expressions(vn, '', c, 'VN') and ok
        ok = MEL.connect_material_expressions(par['Wetness'], '', c, 'Wet') and ok
        ok = MEL.connect_material_expressions(par['SnowAmount'], '', c, 'Snow') and ok
        ok = MEL.connect_material_property(c, '', SAIDA[k]) and ok
        if not ok:
            r['erros'].append('%s: ligação falhou em %s' % (caminho.split('/')[-1], k))
        feitos.append(k)
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat, False)
    s = MEL.get_statistics(mat)
    return 'ok %s (PS %d)' % ('+'.join(feitos), s.num_pixel_shader_instructions)


# Megaplants: cópia do mestre do plugin no projeto (o do plugin nunca é alterado)
alvos = list(MESTRES)
if not desfazer and not EAL.does_asset_exist(COPIA_ARVORES):
    EAL.duplicate_asset(PLUGIN_ARVORES, COPIA_ARVORES)
alvos.append(COPIA_ARVORES)
if so:
    alvos = [a for a in alvos if so in a]
for m in alvos:
    if m.startswith('/Game/') and EAL.does_asset_exist(m):
        backup(m)
    r['materiais'][m.split('/')[-1]] = aplicar(m)
# religar as instâncias das Megaplants à cópia (ou de volta ao plugin com 'desfazer')
if not so or 'Megaplant' in so or 'Foliage_Trees' in so:
    pai_novo = EAL.load_asset(PLUGIN_ARVORES if desfazer else COPIA_ARVORES)
    pai_velho = COPIA_ARVORES if desfazer else PLUGIN_ARVORES
    for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/Megaplant_Library', recursive=True):
        if str(a.asset_class_path.asset_name) != 'MaterialInstanceConstant':
            continue
        mi = a.get_asset()
        p = mi.get_editor_property('parent')
        if p and p.get_path_name().split('.')[0] == pai_velho:
            backup(str(a.package_name))
            MEL.set_material_instance_parent(mi, pai_novo)
            EAL.save_loaded_asset(mi, False)
            r['instancias_religadas'] += 1
print('CLIMA_VEGETACAO ' + json.dumps(r, ensure_ascii=False))
