"""Recursos dos PODERES DO KAEL (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Poderes/criar_recursos_poderes.py
Sons: as GRAVAÇÕES do jogo original (assets/sfx/gerados/*.mp3, ElevenLabs no projeto web), convertidas para WAV por
ffmpeg em Data/Audio/Poderes/ e importadas em /Game/EclipseZero/Audio/Poderes:
  SW_Poder_ArcoVoltaico (Corte Arcano) · SW_Poder_TempestadeLaminas (Lâmina Dimensional) · SW_Poder_RupturaPlasma
  (Explosão Arcana) · SW_Poder_SaltoDimensional (Avanço Dimensional) · SW_Poder_Impacto (zap) · SW_Retorno_Carga
  (specialCharge) · SW_Retorno_Partida (dash) · SW_Portal_Viagem (cristais)
Materiais (/Game/EclipseZero/VFX/Poderes, nó Custom, parâmetros mudados pelo C++):
  M_EZ_OndaArcana    crescente de energia (aditivo): faixa em arco com núcleo claro, pontas que somem, estrias
                     (UV trocado: no Plane o U é o X local, que no plano de pé vira a altura)
                     correndo; CorEnergia, Intensidade, Vida (1 -> 0 no fim do alcance)
  M_EZ_EsferaArcana  distorção do Avanço (aditivo): borda brilhante (fresnel) e centro quase vazio
Imprime RECURSOS_PODERES {json}."""
import json
import os

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
r = {'erros': [], 'sons': [], 'materiais': {}}

# ---------------------------------------------------------------- sons
PASTA_S = '/Game/EclipseZero/Audio/Poderes'
for f in sorted(os.listdir(RAIZ + 'Data/Audio/Poderes')):
    if not f.endswith('.wav'):
        continue
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', RAIZ + 'Data/Audio/Poderes/' + f)
    t.set_editor_property('destination_path', PASTA_S)
    t.set_editor_property('destination_name', f[:-4])
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', True)
    AT.import_asset_tasks([t])
    if EAL.does_asset_exist(PASTA_S + '/' + f[:-4]):
        r['sons'].append(f[:-4])
    else:
        r['erros'].append('som não importado: ' + f)

# ---------------------------------------------------------------- materiais
PASTA = '/Game/EclipseZero/VFX/Poderes'
F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3
ONDA = '''
// no Plane da Unreal o U corre ao longo do X local (no plano de pé = altura, no deitado = para a frente) e o V é a
// largura: p.x = largura, p.y = 0 no ápice (cima / frente) -> o arco fica centrado, em forma de lua crescente
float2 p = float2(UV.y, 1.0 - UV.x);
float2 c = float2(0.5, 1.15);
float d = length(p - c);
float band = saturate(1.0 - abs(d - 0.8) / 0.14);
float ends = saturate(1.0 - abs(p.x - 0.5) * 2.3);
float core = pow(band, 4.0);
float estria = 0.75 + 0.25 * sin(p.x * 46.0 - T * 28.0) * sin(d * 60.0 + T * 9.0);
float3 cor = Cor.rgb * (band * 0.9 * estria + core * 2.2) + float3(1.0, 0.85, 0.8) * core * 0.7;
return cor * ends * ends * Int * saturate(Vida * 1.2);
'''
ESFERA = '''
float f = pow(1.0 - saturate(abs(dot(normalize(N), normalize(V)))), 2.4);
float onda = 0.8 + 0.2 * sin(T * 24.0 + f * 12.0);
return Cor.rgb * (f * 1.8 * onda + 0.05) * Int;
'''
DEFS = {
    'M_EZ_OndaArcana': (ONDA, ['UV', 'T', ('Cor', 'v', 'CorEnergia', (1.0, 0.1, 0.06, 1.0)), ('Int', 's', 'Intensidade', 2.5), ('Vida', 's', 'Vida', 1.0)]),
    'M_EZ_EsferaArcana': (ESFERA, ['N', 'V', 'T', ('Cor', 'v', 'CorEnergia', (1.0, 0.1, 0.06, 1.0)), ('Int', 's', 'Intensidade', 2.0)]),
}


def construir(nome, codigo, ent):
    cam = PASTA + '/' + nome
    if EAL.does_asset_exist(cam):
        mat = EAL.load_asset(cam)
        for _ in range(5):
            velhos = list(MEL.get_material_expressions(mat))
            if not velhos:
                break
            for e in velhos:
                MEL.delete_material_expression(mat, e)
    else:
        mat = AT.create_asset(nome, PASTA, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ADDITIVE)
    mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('two_sided', True)
    fontes = {}
    for k, e in enumerate(ent):
        y = -300 + k * 90
        if e == 'UV':
            fontes['UV'] = MEL.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -900, y)
        elif e == 'T':
            fontes['T'] = MEL.create_material_expression(mat, unreal.MaterialExpressionTime, -900, y)
        elif e == 'N':
            fontes['N'] = MEL.create_material_expression(mat, unreal.MaterialExpressionVertexNormalWS, -900, y)
        elif e == 'V':
            fontes['V'] = MEL.create_material_expression(mat, unreal.MaterialExpressionCameraVectorWS, -900, y)
        else:
            nm, tipo, pnome, padrao = e
            if tipo == 's':
                p = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -900, y)
                p.set_editor_property('default_value', padrao)
            else:
                p = MEL.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -900, y)
                p.set_editor_property('default_value', unreal.LinearColor(*padrao))
            p.set_editor_property('parameter_name', pnome)
            fontes[nm] = p
    nomes = [e if isinstance(e, str) else e[0] for e in ent]
    c = MEL.create_material_expression(mat, unreal.MaterialExpressionCustom, -400, 0)
    c.set_editor_property('code', codigo)
    c.set_editor_property('output_type', F3)
    ins = []
    for n in nomes:
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', n)
        ins.append(ci)
    c.set_editor_property('inputs', ins)
    for n in nomes:
        if not MEL.connect_material_expressions(fontes[n], '', c, n):
            r['erros'].append('%s: ligação %s' % (nome, n))
    if not MEL.connect_material_property(c, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR):
        r['erros'].append(nome + ': emissivo')
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat, False)
    r['materiais'][nome] = MEL.get_statistics(mat).num_pixel_shader_instructions


for nome, (codigo, ent) in DEFS.items():
    try:
        construir(nome, codigo, ent)
    except Exception as ex:
        r['erros'].append('%s: %s' % (nome, ex))
print('RECURSOS_PODERES ' + json.dumps(r, ensure_ascii=False))
