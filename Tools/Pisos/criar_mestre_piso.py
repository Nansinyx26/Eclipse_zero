"""Material-mestre dos PISOS das cidades: /Game/EclipseZero/Environment/Ground/MasterMaterials/M_EZ_Piso
(Docs/sistemas/PAVIMENTACAO_CIDADES.md, etapa P1). Editor com PIE parado:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Pisos/criar_mestre_piso.py
Entradas (instâncias trocam): Cor (BC sRGB), Normal (DirectX), ARH (R AO, G aspereza, B altura) gerados por
Tools/Blender/gerar_pisos.py; TamanhoLadrilho (cm), Tom, VariacaoTom, Sujeira, Musgo, CorMusgo, AsperezaMult,
ForcaNormal, Relevo (fração do deslocamento máximo de 8 cm; = relevo_cm do info.json ÷ 8).
- Coordenada de MUNDO (o piso continua entre peças e não depende do UV da malha); normal em espaço de mundo
  (o mapa DirectX amostrado com U = X, V = Y já dá a normal no mundo para piso horizontal).
- Variação macro (value noise procedural de mundo, 9 m e 2,6 m) e tom por objeto; sujeira e musgo nas juntas (altura baixa).
- Clima pela MPC_Weather (não troca material): umidade com secagem desigual (pedras altas secam antes; pedra clara
  escurece mais que a escura), água nas JUNTAS e poças rasas nas DEPRESSÕES (manchas suaves do ruído macro, borda que
  não segue as pedras), ondulação da chuva nas poças (anéis animados),
  neve que enche as juntas e cobre.
- Nanite Tessellation: Displacement = altura (a água da poça nivela a superfície); magnitude 8 cm, centro 0,5.
Idempotente (recria o grafo). Imprime MESTRE_PISO {json}."""
import json

import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
PASTA = '/Game/EclipseZero/Environment/Ground/MasterMaterials'
NOME = 'M_EZ_Piso'
MPC = '/Game/EclipseZero/Clima/MPC_Weather'
RUIDO = '/Game/EclipseZero/Mundo/Terreno/Texturas/T_Terreno_Alturas'
r = {'erros': []}

COMUM = '''
float ao = A.r; float rough = A.g; float h = A.b;
// ruído macro procedural (value noise suave, 9 m e 2,6 m). O T_Terreno_Alturas usado antes é o relevo da ilha
// inteira: espremido em 15 m virava manchas duras de meio metro (camuflagem com a chuva).
float2 q1 = WP.xy / 900.0; float2 i1 = floor(q1); float2 f1 = frac(q1); f1 = f1 * f1 * (3.0 - 2.0 * f1);
float m1 = lerp(lerp(frac(sin(dot(i1, float2(127.1, 311.7))) * 43758.5453), frac(sin(dot(i1 + float2(1, 0), float2(127.1, 311.7))) * 43758.5453), f1.x),
                lerp(frac(sin(dot(i1 + float2(0, 1), float2(127.1, 311.7))) * 43758.5453), frac(sin(dot(i1 + float2(1, 1), float2(127.1, 311.7))) * 43758.5453), f1.x), f1.y);
float2 q2 = WP.xy / 260.0 + 17.3; float2 i2 = floor(q2); float2 f2 = frac(q2); f2 = f2 * f2 * (3.0 - 2.0 * f2);
float m2 = lerp(lerp(frac(sin(dot(i2, float2(269.5, 183.3))) * 43758.5453), frac(sin(dot(i2 + float2(1, 0), float2(269.5, 183.3))) * 43758.5453), f2.x),
                lerp(frac(sin(dot(i2 + float2(0, 1), float2(269.5, 183.3))) * 43758.5453), frac(sin(dot(i2 + float2(1, 1), float2(269.5, 183.3))) * 43758.5453), f2.x), f2.y);
float macro = saturate(m1 * 0.6 + m2 * 0.4);
float rnd = frac(sin(dot(floor(OP.xy / 37.0), float2(12.9898, 78.233))) * 43758.5453);
float junta = saturate((0.42 - h) * 4.0);
float neve = saturate(Snow * 2.2 - h * 0.6 - (m2 - 0.5) * 0.4) * saturate(Snow * 4.0);
float musgo = saturate(Moss * 1.6 - (1.0 - junta) * 1.2 - (m2 - 0.5) * 1.5) * (1.0 - neve);
float sujeira = saturate(Dirt * (junta * 0.8 + (1.0 - m1) * 0.5));
float seca = saturate(h * 0.45 + (m2 - 0.5) * 0.5);
float wet = saturate(Wet * 1.35 - seca * (1.0 - Wet) * 1.2) * (1.0 - neve);
float lum = dot(C.rgb, float3(0.3, 0.59, 0.11));
float aguaJunta = saturate((Pud * 0.5 - h) * 10.0);   // só nas juntas: acima de 0,5 é o topo da pedra (antes alagava as ondulações do topo)
float depressao = saturate((Pud * 1.1 - 0.62 - (m1 - 0.35) * 2.2) * 3.0);   // só nas partes mais baixas (ruído macro)
float pud = max(aguaJunta, depressao) * (1.0 - neve);
'''
CODIGO = {
    'Cor': COMUM + '''
float3 c = C.rgb * Tint.rgb * lerp(1.0 - Var, 1.0 + Var, rnd) * lerp(0.86, 1.12, macro);
c = lerp(c, c * float3(0.72, 0.66, 0.58), sujeira);
c = lerp(c, MossC.rgb * (0.6 + 0.4 * m2), musgo);
c *= lerp(1.0, lerp(0.8, 0.55, saturate(lum * 5.0)), wet * (1.0 - pud));
c = lerp(c, c * 0.35, pud);
return lerp(c, float3(0.80, 0.83, 0.88), neve);''',
    'Asp': COMUM + '''
float a = saturate(rough * RoughMul * lerp(0.92, 1.08, macro));
a = lerp(a, 0.95, musgo * 0.7);
a = lerp(a, min(a, 0.22), wet);
a = lerp(a, 0.03, pud);
return lerp(a, 0.7, neve);''',
    'Nor': COMUM + '''
float3 n = normalize(float3(N.xy * NStr, N.z));
float2 rip = 0;
[unroll] for (int k = 0; k < 2; k++)
{
    float2 gg = WP.xy / (20.0 + k * 7.0) + k * 0.43;
    float2 id = floor(gg);
    float hs = frac(sin(dot(id, float2(127.1, 311.7))) * 43758.5453);
    float2 f = frac(gg) - 0.5 - (float2(frac(hs * 13.1), frac(hs * 7.7)) * 0.6 - 0.3);
    float ph = frac(T * 1.2 + hs);
    float d = length(f);
    float x = d - ph * 0.45;
    rip += (f / max(d, 1e-3)) * sin(x * 55.0) * exp(-abs(x) * 30.0) * (1.0 - ph);
}
n = normalize(lerp(n, float3(0, 0, 1), max(pud * 0.9, neve * 0.6)));
return normalize(n + float3(rip * Rain * saturate(pud + wet * 0.15) * 0.35, 0.0));''',
    'Desl': COMUM + '''
float hd = max(h, Pud * 0.5 * saturate(aguaJunta * 3.0));
hd = lerp(hd, max(hd, 0.62), depressao);
hd = lerp(hd, max(hd, 0.55), neve);
return saturate(0.5 + (hd - 0.5) * Relevo);''',
}
TIPO = {'Cor': unreal.CustomMaterialOutputType.CMOT_FLOAT3, 'Asp': unreal.CustomMaterialOutputType.CMOT_FLOAT1,
        'Nor': unreal.CustomMaterialOutputType.CMOT_FLOAT3, 'Desl': unreal.CustomMaterialOutputType.CMOT_FLOAT1}
ENTRADAS = ['C', 'N', 'A', 'WP', 'OP', 'Tex', 'T', 'Wet', 'Pud', 'Snow', 'Rain', 'Tint', 'Var', 'Moss', 'MossC', 'Dirt',
            'RoughMul', 'NStr', 'Relevo']

caminho = PASTA + '/' + NOME
if EAL.does_asset_exist(caminho):
    mat = EAL.load_asset(caminho)
    # delete_all_material_expressions deixava nós soltos das versões anteriores (parâmetros duplicados): apaga um a um
    for _ in range(5):
        nos_velhos = list(MEL.get_material_expressions(mat))
        if not nos_velhos:
            break
        for e in nos_velhos:
            MEL.delete_material_expression(mat, e)
else:
    mat = AT.create_asset(NOME, PASTA, unreal.Material, unreal.MaterialFactoryNew())
mat.set_editor_property('tangent_space_normal', False)
mat.set_editor_property('used_with_instanced_static_meshes', True)
mat.set_editor_property('used_with_nanite', True)
for prop, val in (('enable_tessellation', True),):
    try:
        mat.set_editor_property(prop, val)
        r[prop] = True
    except Exception as e:
        r['erros'].append('%s: %s' % (prop, e))
try:
    ds = mat.get_editor_property('displacement_scaling')
    ds.set_editor_property('magnitude', 8.0)
    ds.set_editor_property('center', 0.5)
    mat.set_editor_property('displacement_scaling', ds)
    r['deslocamento_cm'] = 8.0
except Exception as e:
    r['erros'].append('displacement_scaling: %s' % e)
# o relevo real custa ~1,3 ms de GPU com 720 m² na tela (custo_pisos.sh): some quando cobre poucos pixels
# (DisplacementFadeRange é em PIXELS de tela, não em distância: começa a sumir abaixo de 8 px, some em 2 px)
try:
    mat.set_editor_property('enable_displacement_fade', True)
    fr = mat.get_editor_property('displacement_fade_range')
    for k, v in (('start_size_pixels', 8.0), ('end_size_pixels', 2.0)):
        try:
            fr.set_editor_property(k, v)
        except Exception as e:
            r['erros'].append('fade %s: %s' % (k, e))
    mat.set_editor_property('displacement_fade_range', fr)
    r['fade_px'] = [8, 2]
except Exception as e:
    r['erros'].append('displacement_fade: %s' % e)


def no(classe, x, y):
    return MEL.create_material_expression(mat, classe, x, y)


def escalar(nome, valor, x, y, grupo='Piso'):
    p = no(unreal.MaterialExpressionScalarParameter, x, y)
    p.set_editor_property('parameter_name', nome)
    p.set_editor_property('default_value', valor)
    p.set_editor_property('group', grupo)
    return p


def vetor(nome, cor, x, y, grupo='Piso'):
    p = no(unreal.MaterialExpressionVectorParameter, x, y)
    p.set_editor_property('parameter_name', nome)
    p.set_editor_property('default_value', unreal.LinearColor(*cor))
    p.set_editor_property('group', grupo)
    return p


wp = no(unreal.MaterialExpressionWorldPosition, -1800, 0)
mask = no(unreal.MaterialExpressionComponentMask, -1600, 0)
mask.set_editor_property('r', True)
mask.set_editor_property('g', True)
mask.set_editor_property('b', False)
mask.set_editor_property('a', False)
MEL.connect_material_expressions(wp, '', mask, '')
tam = escalar('TamanhoLadrilho', 200.0, -1800, 120, 'Textura')
uv = no(unreal.MaterialExpressionDivide, -1400, 40)
MEL.connect_material_expressions(mask, '', uv, 'A')
MEL.connect_material_expressions(tam, '', uv, 'B')
amostras = {}
BASE = '/Game/EclipseZero/Environment/Ground/Textures/Medieval/Paralelepipedo/T_Paralelepipedo_'
for i, (nome, tipo, padrao) in enumerate((('Cor', unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, BASE + 'BC'),
                                           ('Normal', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, BASE + 'N'),
                                           ('ARH', unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, BASE + 'ARH'))):
    t = no(unreal.MaterialExpressionTextureSampleParameter2D, -1100, -300 + i * 300)
    t.set_editor_property('parameter_name', nome)
    t.set_editor_property('group', 'Textura')
    tex = EAL.load_asset(padrao)
    if tex:
        t.set_editor_property('texture', tex)
    t.set_editor_property('sampler_type', tipo)
    MEL.connect_material_expressions(uv, '', t, 'UVs')
    amostras[nome] = t
op = no(unreal.MaterialExpressionObjectPositionWS, -1100, 650)
texr = no(unreal.MaterialExpressionTextureObject, -1100, 730)
texr.set_editor_property('texture', EAL.load_asset(RUIDO))
tempo = no(unreal.MaterialExpressionTime, -1100, 810)
col = EAL.load_asset(MPC)
mpc = {}
for i, n in enumerate(['Wetness', 'PuddleAmount', 'SnowAmount', 'RainIntensity']):
    p = no(unreal.MaterialExpressionCollectionParameter, -1100, 890 + i * 70)
    p.set_editor_property('collection', col)
    p.set_editor_property('parameter_name', n)
    mpc[n] = p
par = {
    'Tint': vetor('Tom', (1, 1, 1, 1), -1100, 1200), 'Var': escalar('VariacaoTom', 0.08, -1100, 1280),
    'Moss': escalar('Musgo', 0.0, -1100, 1350), 'MossC': vetor('CorMusgo', (0.06, 0.08, 0.025, 1), -1100, 1420),
    'Dirt': escalar('Sujeira', 0.35, -1100, 1500), 'RoughMul': escalar('AsperezaMult', 1.0, -1100, 1570),
    'NStr': escalar('ForcaNormal', 1.0, -1100, 1640), 'Relevo': escalar('Relevo', 0.5, -1100, 1710),
}
# umidade e poças mínimas por instância (subsolo abrigado: a MPC manda 0 lá dentro, mas o chão da caverna é úmido)
base_u = escalar('UmidadeBase', 0.0, -1100, 1780, 'Clima')
base_p = escalar('PocasBase', 0.0, -1100, 1850, 'Clima')
wet_m = no(unreal.MaterialExpressionMax, -900, 890)
MEL.connect_material_expressions(mpc['Wetness'], '', wet_m, 'A')
MEL.connect_material_expressions(base_u, '', wet_m, 'B')
pud_m = no(unreal.MaterialExpressionMax, -900, 960)
MEL.connect_material_expressions(mpc['PuddleAmount'], '', pud_m, 'A')
MEL.connect_material_expressions(base_p, '', pud_m, 'B')
fontes = {'C': (amostras['Cor'], 'RGB'), 'N': (amostras['Normal'], 'RGB'), 'A': (amostras['ARH'], 'RGB'), 'WP': (wp, ''),
          'OP': (op, ''), 'Tex': (texr, ''), 'T': (tempo, ''), 'Wet': (wet_m, ''), 'Pud': (pud_m, ''),
          'Snow': (mpc['SnowAmount'], ''), 'Rain': (mpc['RainIntensity'], '')}
for k, v in par.items():
    fontes[k] = (v, '')
# saídas por MakeMaterialAttributes: o enum MaterialProperty do Python não tem MP_DISPLACEMENT (5.8.4)
mat.set_editor_property('use_material_attributes', True)
mma = no(unreal.MaterialExpressionMakeMaterialAttributes, 0, 200)
saidas = {'Cor': 'BaseColor', 'Asp': 'Roughness', 'Nor': 'Normal', 'Desl': 'Displacement'}
for j, k in enumerate(['Cor', 'Asp', 'Nor', 'Desl']):
    c = no(unreal.MaterialExpressionCustom, -500, -200 + j * 320)
    c.set_editor_property('description', 'EZ_Piso_' + k)
    c.set_editor_property('code', CODIGO[k])
    c.set_editor_property('output_type', TIPO[k])
    ents = []
    for n in ENTRADAS:
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', n)
        ents.append(ci)
    c.set_editor_property('inputs', ents)
    for n in ENTRADAS:
        e, s = fontes[n]
        if not MEL.connect_material_expressions(e, s, c, n):
            r['erros'].append('ligação %s -> %s.%s' % (e.get_name(), k, n))
    if not MEL.connect_material_expressions(c, '', mma, saidas[k]):
        r['erros'].append('saída %s' % k)
MEL.connect_material_expressions(amostras['ARH'], 'R', mma, 'AmbientOcclusion')
# metal (chapa, painel, grade, industrial): parâmetro único; o resto continua 0
metal = escalar('Metalico', 0.0, -500, 1100)
MEL.connect_material_expressions(metal, '', mma, 'Metallic')
# emissão (linhas de guia dos painéis cyberpunk): só quem liga a chave 'TemEmissao' paga a amostra a mais
emi_t = no(unreal.MaterialExpressionTextureSampleParameter2D, -1100, 2100)
emi_t.set_editor_property('parameter_name', 'Emissao')
emi_t.set_editor_property('group', 'Emissao')
emi_t.set_editor_property('texture', EAL.load_asset(BASE + 'ARH'))
emi_t.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
MEL.connect_material_expressions(uv, '', emi_t, 'UVs')
emi_cor = vetor('CorEmissiva', (0.1, 0.8, 1.0, 1), -1100, 2400, 'Emissao')
emi_int = escalar('IntensidadeEmissiva', 8.0, -1100, 2480, 'Emissao')
e1 = no(unreal.MaterialExpressionMultiply, -800, 2200)
MEL.connect_material_expressions(emi_t, 'R', e1, 'A')
MEL.connect_material_expressions(emi_cor, '', e1, 'B')
e2 = no(unreal.MaterialExpressionMultiply, -650, 2250)
MEL.connect_material_expressions(e1, '', e2, 'A')
MEL.connect_material_expressions(emi_int, '', e2, 'B')
zero = no(unreal.MaterialExpressionConstant3Vector, -650, 2400)
chave = no(unreal.MaterialExpressionStaticSwitchParameter, -450, 2300)
chave.set_editor_property('parameter_name', 'TemEmissao')
chave.set_editor_property('default_value', False)
chave.set_editor_property('group', 'Emissao')
MEL.connect_material_expressions(e2, '', chave, 'True')
MEL.connect_material_expressions(zero, '', chave, 'False')
MEL.connect_material_expressions(chave, '', mma, 'EmissiveColor')
if not MEL.connect_material_property(mma, '', unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES):
    r['erros'].append('MaterialAttributes')
MEL.recompile_material(mat)
EAL.save_loaded_asset(mat, False)
st = MEL.get_statistics(mat)
r.update({'material': caminho, 'instr_pixel': st.num_pixel_shader_instructions, 'instr_vertice': st.num_vertex_shader_instructions,
          'amostras': st.num_pixel_texture_samples, 'nos': MEL.get_num_material_expressions(mat)})
print('MESTRE_PISO ' + json.dumps(r, ensure_ascii=False))
