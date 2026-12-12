"""Materiais das PARTÍCULAS dos poderes (Niagara) — magia AZUL do Kael (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Poderes/criar_materiais_particulas.py
Em /Game/EclipseZero/VFX/Poderes (nó Custom, cor vem da Particle Color do Niagara, sem textura):
  M_EZ_Particula      sprite aditivo: ponto de luz com núcleo branco e halo da cor (faíscas, energia atraída, poeira)
  M_EZ_ParticulaFita  fita aditiva (rastros das faíscas e da espada): miolo claro ao longo da fita, bordas que somem
  M_EZ_CristalArcano  estilhaço de cristal em malha (opaco, iluminado): corpo azul escuro, borda que brilha (fresnel)
Brilho controlado (parâmetro Brilho) para não estourar em branco. Imprime MATERIAIS_PARTICULAS {json}."""
import json

import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
PASTA = '/Game/EclipseZero/VFX/Poderes'
F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3
r = {'erros': [], 'materiais': {}}

PONTO = '''
float d = length(UV - 0.5) * 2.0;
float halo = saturate(1.0 - d);
halo = halo * halo;
float nucleo = pow(saturate(1.0 - d * 1.8), 6.0);
float3 c = Cor.rgb * halo + float3(0.85, 0.95, 1.0) * nucleo * 0.8;
return c * Alfa * Brilho;
'''
FITA = '''
float largura = saturate(1.0 - abs(UV.y - 0.5) * 2.0);
float miolo = pow(largura, 5.0);
float3 c = Cor.rgb * pow(largura, 1.6) + float3(0.85, 0.95, 1.0) * miolo * 0.6;
return c * Alfa * Brilho;
'''
CRISTAL = '''
float f = pow(1.0 - saturate(abs(dot(normalize(N), normalize(V)))), 2.5);
return Cor.rgb * (0.35 + f * 2.4) * Alfa * Brilho;
'''


def limpar_ou_criar(nome):
    cam = PASTA + '/' + nome
    if EAL.does_asset_exist(cam):
        mat = EAL.load_asset(cam)
        for _ in range(5):
            velhos = list(MEL.get_material_expressions(mat))
            if not velhos:
                break
            for e in velhos:
                MEL.delete_material_expression(mat, e)
        return mat
    return AT.create_asset(nome, PASTA, unreal.Material, unreal.MaterialFactoryNew())


def custom(mat, codigo, fontes, x=-400, y=0):
    c = MEL.create_material_expression(mat, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property('code', codigo)
    c.set_editor_property('output_type', F3)
    ins = []
    for n in fontes:
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', n)
        ins.append(ci)
    c.set_editor_property('inputs', ins)
    for n, f in fontes.items():
        expr, saida = f if isinstance(f, tuple) else (f, '')
        if not MEL.connect_material_expressions(expr, saida, c, n):
            r['erros'].append('ligação ' + n)
    return c


def escalar(mat, nome, valor, y):
    p = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -900, y)
    p.set_editor_property('parameter_name', nome)
    p.set_editor_property('default_value', valor)
    return p


def usos(mat):
    for prop in ('used_with_niagara_sprites', 'used_with_niagara_ribbons', 'used_with_niagara_mesh_particles', 'used_with_particle_sprites'):
        try:
            mat.set_editor_property(prop, True)
        except Exception:
            pass


def aditivo(nome, codigo, brilho):
    mat = limpar_ou_criar(nome)
    mat.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ADDITIVE)
    mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('two_sided', True)
    usos(mat)
    uv = MEL.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -900, -200)
    cor = MEL.create_material_expression(mat, unreal.MaterialExpressionParticleColor, -900, -100)
    b = escalar(mat, 'Brilho', brilho, 0)
    # a Particle Color entrega RGB no pino padrão: o alfa vem do pino 'A' (Cor.a não existe no shader)
    c = custom(mat, codigo, {'UV': uv, 'Cor': cor, 'Alfa': (cor, 'A'), 'Brilho': b})
    if not MEL.connect_material_property(c, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR):
        r['erros'].append(nome + ': emissivo')
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat, False)
    r['materiais'][nome] = MEL.get_statistics(mat).num_pixel_shader_instructions


def cristal():
    nome = 'M_EZ_CristalArcano'
    mat = limpar_ou_criar(nome)
    mat.set_editor_property('blend_mode', unreal.BlendMode.BLEND_OPAQUE)
    mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    usos(mat)
    base = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -900, -300)
    base.set_editor_property('parameter_name', 'CorBase')
    base.set_editor_property('default_value', unreal.LinearColor(0.02, 0.06, 0.18, 1.0))
    MEL.connect_material_property(base, '', unreal.MaterialProperty.MP_BASE_COLOR)
    rug = escalar(mat, 'Rugosidade', 0.12, -200)
    MEL.connect_material_property(rug, '', unreal.MaterialProperty.MP_ROUGHNESS)
    met = escalar(mat, 'Metalico', 0.3, -150)
    MEL.connect_material_property(met, '', unreal.MaterialProperty.MP_METALLIC)
    n = MEL.create_material_expression(mat, unreal.MaterialExpressionVertexNormalWS, -900, -60)
    v = MEL.create_material_expression(mat, unreal.MaterialExpressionCameraVectorWS, -900, 0)
    cor = MEL.create_material_expression(mat, unreal.MaterialExpressionParticleColor, -900, 60)
    b = escalar(mat, 'Brilho', 3.0, 120)
    c = custom(mat, CRISTAL, {'N': n, 'V': v, 'Cor': cor, 'Alfa': (cor, 'A'), 'Brilho': b})
    if not MEL.connect_material_property(c, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR):
        r['erros'].append(nome + ': emissivo')
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat, False)
    r['materiais'][nome] = MEL.get_statistics(mat).num_pixel_shader_instructions


for nome, cod, br in (('M_EZ_Particula', PONTO, 5.0), ('M_EZ_ParticulaFita', FITA, 3.5)):
    try:
        aditivo(nome, cod, br)
    except Exception as ex:
        r['erros'].append('%s: %s' % (nome, ex))
try:
    cristal()
except Exception as ex:
    r['erros'].append('cristal: %s' % ex)
print('MATERIAIS_PARTICULAS ' + json.dumps(r, ensure_ascii=False))
