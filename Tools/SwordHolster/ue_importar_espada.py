"""Importa a espada nova (FBX de exportar_espada.py) como Static Mesh com Nanite (roda no editor, PIE PARADO):
    python -I Tools/UnrealRemote/ez_remote.py Tools/SwordHolster/ue_importar_espada.py
- /Game/EclipseZero/Weapons/Kael/SwordHolster/SM_Kael_Sword: malha completa (sem LOD manual, sem decimar, sem remover
  degenerados), normais do FBX, Nanite ligado, sem colisão simples; sockets Grip, GuardCenter, BladeBase, BladeTip, Pommel
  (de Data/SwordHolster/espada/sockets.json; Grip = pivô, +X = lâmina, ±Z = gumes).
- Texturas: T_Sword_BaseColor (sRGB), T_Sword_ORM (Masks, linear: R=AO, G=rugosidade, B=metal), T_Sword_GlowMask (Masks).
- Material mestre M_Frostmourne_Master (espada e coldre; criado se faltar, ver mestre()) + instância MI_Sword.
Não sobrescreve nada existente sem 'refazer' como argumento. Imprime EZ_ESPADA {json}.
"""
import json
import sys

import unreal

RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
FONTE = RAIZ + 'Data/SwordHolster/'
BASE = '/Game/EclipseZero/Weapons/Kael/SwordHolster'
MAT = BASE + '/Materials'
TEX = BASE + '/Textures'
MESTRE = MAT + '/M_Frostmourne_Master'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
REFAZER = 'refazer' in sys.argv[1:]
r = {}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_ESPADA ' + json.dumps({'erro': 'PIE rodando: pare antes de importar'}))
    raise SystemExit
if EAL.does_asset_exist(BASE + '/SM_Kael_Sword') and not REFAZER:
    print('EZ_ESPADA ' + json.dumps({'erro': 'SM_Kael_Sword já existe; use "refazer" para reimportar'}))
    raise SystemExit


def importar_textura(arquivo, nome, tipo):
    t = unreal.AssetImportTask()
    t.filename = arquivo
    t.destination_path = TEX
    t.destination_name = nome
    t.automated = True
    t.replace_existing = True
    t.save = True
    AT.import_asset_tasks([t])
    tx = EAL.load_asset(TEX + '/' + nome)
    if tipo != 'cor':
        tx.set_editor_property('srgb', False)
        tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS)
    EAL.save_loaded_asset(tx, False)
    return tx


def parametro_tex(m, nome, x, y, tipo, tex):
    n = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
    n.set_editor_property('parameter_name', nome)
    if tipo != 'cor':
        n.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    n.set_editor_property('texture', tex)   # padrão do tipo certo (a padrão da engine é cor e não compila em Masks)
    return n


def escalar(m, nome, valor, x, y):
    n = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
    n.set_editor_property('parameter_name', nome)
    n.set_editor_property('default_value', valor)
    return n


def mestre(tex):
    """BaseColor = cor; ORM: R -> AO, G -> rugosidade, B -> metal; sem normal map (detalhe na geometria).
    Emissive = cor * máscara * GlowIntensity * GlowColorTint * (1 + PulseAmount * sin(Time * PulseSpeed * 2pi))
               * lerp(SheathedGlowScale, 1, DrawnBlend)   (DrawnBlend 0 = embainhada, 1 = empunhada)."""
    if EAL.does_asset_exist(MESTRE):
        return EAL.load_asset(MESTRE)
    m = AT.create_asset('M_Frostmourne_Master', MAT, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('used_with_skeletal_mesh', True)     # o coldre é Skeletal Mesh
    m.set_editor_property('two_sided', False)
    try:
        m.set_editor_property('used_with_nanite', True)
    except Exception:
        pass
    cor = parametro_tex(m, 'BaseColor', -900, -300, 'cor', tex['cor'])
    orm = parametro_tex(m, 'ORM', -900, 50, 'orm', tex['orm'])
    msk = parametro_tex(m, 'GlowMask', -900, 400, 'msk', tex['msk'])
    tint = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -600, 500)
    tint.set_editor_property('parameter_name', 'GlowColorTint')
    tint.set_editor_property('default_value', unreal.LinearColor(0.45, 0.75, 1.0, 1.0))
    inten = escalar(m, 'GlowIntensity', 6.0, -600, 650)
    vel = escalar(m, 'PulseSpeed', 0.6, -600, 720)
    amp = escalar(m, 'PulseAmount', 0.2, -600, 790)
    saca = escalar(m, 'DrawnBlend', 0.0, -600, 860)
    guard = escalar(m, 'SheathedGlowScale', 0.35, -600, 930)
    tempo = MEL.create_material_expression(m, unreal.MaterialExpressionTime, -600, 1000)
    cu = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, -300, 500)
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    nomes = ['Cor', 'Mascara', 'Tint', 'Intensidade', 'Velocidade', 'Amplitude', 'Sacada', 'Guardada', 'Tempo']
    ins = []
    for n in nomes:
        i = unreal.CustomInput()
        i.set_editor_property('input_name', n)
        ins.append(i)
    cu.set_editor_property('inputs', ins)
    cu.set_editor_property('code', 'float p = 1.0 + Amplitude * sin(Tempo * Velocidade * 6.2831853);\n'
                                   'float d = lerp(Guardada, 1.0, saturate(Sacada));\n'
                                   'return Cor * Mascara * Tint * Intensidade * p * d;')
    MEL.connect_material_property(cor, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(orm, 'R', unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    MEL.connect_material_property(orm, 'G', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(orm, 'B', unreal.MaterialProperty.MP_METALLIC)
    for no, saida, entrada in ((cor, 'RGB', 'Cor'), (msk, 'R', 'Mascara'), (tint, '', 'Tint'), (inten, '', 'Intensidade'),
                               (vel, '', 'Velocidade'), (amp, '', 'Amplitude'), (saca, '', 'Sacada'),
                               (guard, '', 'Guardada'), (tempo, '', 'Tempo')):
        MEL.connect_material_expressions(no, saida, cu, entrada)
    MEL.connect_material_property(cu, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    r['mestre_criado'] = True
    return m


# ---- texturas ----
tex = {'cor': importar_textura(FONTE + 'espada/T_espada_cor.png', 'T_Sword_BaseColor', 'cor'),
       'orm': importar_textura(FONTE + 'espada/T_espada_orm.png', 'T_Sword_ORM', 'orm'),
       'msk': importar_textura(FONTE + 'espada/T_Sword_GlowMask.png', 'T_Sword_GlowMask', 'msk')}
r['texturas'] = {k: [v.get_name(), v.blueprint_get_size_x()] for k, v in tex.items()}

# ---- malha ----
ui = unreal.FbxImportUI()
ui.import_mesh = True
ui.import_as_skeletal = False
ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
ui.import_materials = False
ui.import_textures = False
ui.import_animations = False
sd = ui.static_mesh_import_data
for prop, val in (('combine_meshes', True), ('auto_generate_collision', False), ('remove_degenerates', False),
                  ('generate_lightmap_u_vs', False), ('build_nanite', True),
                  ('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)):
    try:
        sd.set_editor_property(prop, val)
    except Exception as e:
        r.setdefault('opcoes_falharam', []).append('%s: %s' % (prop, str(e)[:80]))
t = unreal.AssetImportTask()
t.filename = FONTE + 'espada/SM_Kael_Sword.fbx'
t.destination_path = BASE
t.destination_name = 'SM_Kael_Sword'
t.automated = True
t.replace_existing = True
t.save = True
t.options = ui
AT.import_asset_tasks([t])
sm = EAL.load_asset(BASE + '/SM_Kael_Sword')
if not isinstance(sm, unreal.StaticMesh):
    print('EZ_ESPADA ' + json.dumps({'erro': 'FBX não importou Static Mesh', **r}))
    raise SystemExit

# Nanite ligado, sem colisão simples
ns = sm.get_editor_property('nanite_settings')
ns.set_editor_property('enabled', True)
sm.set_editor_property('nanite_settings', ns)
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
try:
    sme.remove_collisions(sm)
except Exception as e:
    r['colisao_erro'] = str(e)[:120]

# sockets
cfg = json.load(open(FONTE + 'espada/sockets.json', encoding='utf-8'))
for nome in cfg['sockets_cm']:            # a lista 'sockets' é protegida no Python: um por um pelo nome
    velho = sm.find_socket(nome)
    if velho:
        sm.remove_socket(velho)
for nome, p in cfg['sockets_cm'].items():
    s = unreal.StaticMeshSocket(sm)
    s.set_editor_property('socket_name', nome)
    s.set_editor_property('relative_location', unreal.Vector(*p))
    s.set_editor_property('relative_rotation', unreal.Rotator(0, 0, 0))
    sm.add_socket(s)
r['sockets'] = {n: [round(v, 2) for v in (lambda l: (l.x, l.y, l.z))(sm.find_socket(n).get_editor_property('relative_location'))]
                for n in cfg['sockets_cm'] if sm.find_socket(n)}

# material
m = mestre(tex)
mi_path = MAT + '/MI_Sword'
mi = EAL.load_asset(mi_path) if EAL.does_asset_exist(mi_path) else \
    AT.create_asset('MI_Sword', MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
MEL.set_material_instance_parent(mi, m)
MEL.set_material_instance_texture_parameter_value(mi, 'BaseColor', tex['cor'])
MEL.set_material_instance_texture_parameter_value(mi, 'ORM', tex['orm'])
MEL.set_material_instance_texture_parameter_value(mi, 'GlowMask', tex['msk'])
MEL.set_material_instance_scalar_parameter_value(mi, 'GlowIntensity', 6.0)     # a espada brilha mais que o coldre
MEL.update_material_instance(mi)
EAL.save_loaded_asset(mi, False)
for i in range(len(sm.get_editor_property('static_materials'))):
    sm.set_material(i, mi)
EAL.save_loaded_asset(sm, False)

b = sm.get_bounding_box()
r.update({'malha': sm.get_path_name(), 'material': mi.get_path_name(),
          'nanite': sm.get_editor_property('nanite_settings').get_editor_property('enabled'),
          'tris_fonte_fbx': cfg['tris'],
          'caixa_cm': [[round(b.min.x, 2), round(b.min.y, 2), round(b.min.z, 2)], [round(b.max.x, 2), round(b.max.y, 2), round(b.max.z, 2)]],
          'colisao_simples': sme.get_simple_collision_count(sm) if hasattr(sme, 'get_simple_collision_count') else None})
print('EZ_ESPADA ' + json.dumps(r, ensure_ascii=False))
