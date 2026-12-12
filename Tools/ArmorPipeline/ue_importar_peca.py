"""Importa uma peça vestida (FBX de vestir_exportar.py) no esqueleto do MetaHuman do Kael v2 (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_importar_peca.py <slug> [corpo SkeletalMesh]
- FBX: Data/ArmorPipeline/Kael/<slug>/SKM_Kael_<slug>.fbx -> /Game/EclipseZero/Characters/Heroes/Kael/Armaduras/<slug>/
  (SkeletalMesh com o esqueleto do corpo; sem materiais/texturas do FBX).
- Texturas PNG da mesma pasta (cor sRGB; metal/rugosidade linear, compressão Masks).
- Material mestre M_EZ_ArmaduraMeshy (criado se faltar): cor, rugosidade = G, metal = B do mapa glTF; veias azuis
  emissivas = máscara do azul da textura de cor x CorVeias (#2A3FFF) x EmissiveIntensity. Instância MI_Kael_<slug>.
- Nanite ligado na malha com esqueleto (UE 5.8). Nenhum triângulo é reduzido; o LOD0 é a malha completa.
Imprime EZ_PECA {json}.
"""
import json
import os
import sys

import unreal

slug = sys.argv[1]
CORPO = sys.argv[2] if len(sys.argv) > 2 else \
    '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
FONTE = RAIZ + 'Data/ArmorPipeline/Kael/' + slug + '/'
BASE = '/Game/EclipseZero/Characters/Heroes/Kael/Armaduras'
DEST = BASE + '/' + slug
MESTRE = BASE + '/M_EZ_ArmaduraMeshy'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
r = {'slug': slug}
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if mundo:
    print('EZ_PECA ' + json.dumps({'erro': 'PIE rodando: pare antes de importar'}))
    raise SystemExit


def mestre(tex):
    if EAL.does_asset_exist(MESTRE):
        return EAL.load_asset(MESTRE)
    m = AT.create_asset('M_EZ_ArmaduraMeshy', BASE, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('used_with_skeletal_mesh', True)
    cor = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -800, -200)
    cor.set_editor_property('parameter_name', 'Cor')
    if 'cor' in tex:
        cor.set_editor_property('texture', tex['cor'])
    mr = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -800, 150)
    mr.set_editor_property('parameter_name', 'MetalRugosidade')
    mr.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    if 'mr' in tex:   # padrão precisa ser textura linear (Masks); a padrão da engine é cor e o material não compila
        mr.set_editor_property('texture', tex['mr'])
    nrm = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -800, 500)
    nrm.set_editor_property('parameter_name', 'Normal')
    nrm.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    nrm.set_editor_property('texture', EAL.load_asset('/Engine/EngineMaterials/FlatNormal'))
    MEL.connect_material_property(nrm, 'RGB', unreal.MaterialProperty.MP_NORMAL)
    veia = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 450)
    veia.set_editor_property('parameter_name', 'CorVeias')
    veia.set_editor_property('default_value', unreal.LinearColor(0.0232, 0.0497, 1.0, 1))   # #2A3FFF linear
    inten = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 600)
    inten.set_editor_property('parameter_name', 'EmissiveIntensity')
    inten.set_editor_property('default_value', 4.0)
    limiar = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 700)
    limiar.set_editor_property('parameter_name', 'VeiasLimiar')
    limiar.set_editor_property('default_value', 0.06)
    cu = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, -250, 450)
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for n in ('Cor', 'Veia', 'Intensidade', 'Limiar'):
        i = unreal.CustomInput()
        i.set_editor_property('input_name', n)
        ins.append(i)
    cu.set_editor_property('inputs', ins)
    cu.set_editor_property('code', 'float azul = Cor.b - max(Cor.r, Cor.g);\n'
                                   'float m = saturate((azul - Limiar) * 6.0);\n'
                                   'return Veia * m * Intensidade;')
    MEL.connect_material_property(cor, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(mr, 'G', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(mr, 'B', unreal.MaterialProperty.MP_METALLIC)
    MEL.connect_material_expressions(cor, 'RGB', cu, 'Cor')
    MEL.connect_material_expressions(veia, '', cu, 'Veia')
    MEL.connect_material_expressions(inten, '', cu, 'Intensidade')
    MEL.connect_material_expressions(limiar, '', cu, 'Limiar')
    MEL.connect_material_property(cu, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    return m


# ---- malha ----
esqueleto = EAL.load_asset(CORPO).skeleton
ui = unreal.FbxImportUI()
ui.import_mesh = True
ui.import_as_skeletal = True
ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH
ui.skeleton = esqueleto
ui.import_animations = False
ui.create_physics_asset = False
ui.import_materials = False
ui.import_textures = False
sd = ui.skeletal_mesh_import_data
sd.set_editor_property('import_morph_targets', False)
sd.set_editor_property('update_skeleton_reference_pose', False)
sd.set_editor_property('use_t0_as_ref_pose', False)
t = unreal.AssetImportTask()
t.filename = FONTE + 'SKM_Kael_' + slug + '.fbx'
t.destination_path = DEST
t.automated = True
t.replace_existing = True
t.save = True
t.options = ui
AT.import_asset_tasks([t])
malha = None
for p in t.get_editor_property('imported_object_paths'):
    o = EAL.load_asset(p)
    if isinstance(o, unreal.SkeletalMesh):
        malha = o
if not malha:
    print('EZ_PECA ' + json.dumps({'erro': 'FBX não importou malha', 'arquivo': t.filename}))
    raise SystemExit
r['malha'] = malha.get_path_name()
r['mesmo_esqueleto'] = malha.skeleton == esqueleto

# ---- texturas ----
tex = {}
for f in sorted(os.listdir(FONTE)):
    if not f.lower().endswith('.png'):
        continue
    ti = unreal.AssetImportTask()
    ti.filename = FONTE + f
    ti.destination_path = DEST + '/Texturas'
    ti.automated = True
    ti.replace_existing = True
    ti.save = True
    AT.import_asset_tasks([ti])
    for p in ti.get_editor_property('imported_object_paths'):
        tx = EAL.load_asset(p)
        if 'metallic' in f.lower() or 'rough' in f.lower():
            tx.set_editor_property('srgb', False)
            tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS)
            tex['mr'] = tx
        elif 'normal' in f.lower():
            tx.set_editor_property('srgb', False)
            tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
            tex['n'] = tx
        else:
            tex['cor'] = tx
        EAL.save_loaded_asset(tx, False)
r['texturas'] = {k: v.get_name() for k, v in tex.items()}

# ---- material ----
m = mestre(tex)
mi_path = DEST + '/MI_Kael_' + slug
mi = EAL.load_asset(mi_path) if EAL.does_asset_exist(mi_path) else \
    AT.create_asset('MI_Kael_' + slug, DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
MEL.set_material_instance_parent(mi, m)
if 'cor' in tex:
    MEL.set_material_instance_texture_parameter_value(mi, 'Cor', tex['cor'])
if 'mr' in tex:
    MEL.set_material_instance_texture_parameter_value(mi, 'MetalRugosidade', tex['mr'])
if 'n' in tex:
    MEL.set_material_instance_texture_parameter_value(mi, 'Normal', tex['n'])
MEL.update_material_instance(mi)
EAL.save_loaded_asset(mi, False)
mats = list(malha.get_editor_property('materials'))
for s in mats:
    s.set_editor_property('material_interface', mi)
malha.set_editor_property('materials', mats)
r['material'] = mi.get_path_name()

# ---- Nanite ----
try:
    ns = malha.get_editor_property('nanite_settings')
    ns.set_editor_property('enabled', True)
    malha.set_editor_property('nanite_settings', ns)
    r['nanite'] = malha.get_editor_property('nanite_settings').get_editor_property('enabled')
except Exception as e:
    r['nanite_erro'] = str(e)[:200]
EAL.save_loaded_asset(malha, False)
b = malha.get_bounds()
r['caixa_cm'] = [round(b.box_extent.x * 2), round(b.box_extent.y * 2), round(b.box_extent.z * 2)]
try:
    r['tris_lod0'] = malha.get_num_triangles(0) if hasattr(malha, 'get_num_triangles') else None
except Exception:
    pass
print('EZ_PECA ' + json.dumps(r, ensure_ascii=False))
