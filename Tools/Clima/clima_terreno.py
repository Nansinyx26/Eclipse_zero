"""Liga o clima (MPC_Weather) ao material do terreno M_Terreno_8k, sem refazer o resto (grama, parallax, camadas):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Clima/clima_terreno.py [desfazer]
Insere 3 nós Custom (EZ_Clima_Cor / _Asp / _Nor) entre as misturas de camadas e as saídas BaseColor, Roughness e
Normal. Efeitos (todos lidos da MPC_Weather, escrita pelo UEZWeatherSubsystem):
  Wetness      -> escurece a cor (solo encharcado) e baixa a aspereza (brilho molhado)
  PuddleAmount -> poças nas partes baixas e planas (ruído = T_Terreno_Alturas em escala de 24 m): quase espelho,
                  normal lisa
  SnowAmount   -> neve por cima nas faces voltadas para cima (pouca em encostas), branca e fosca
Rodar de novo não duplica (reaproveita as entradas originais). 'desfazer' volta às ligações originais.
Backup do asset antes da 1ª vez: Saved/bak_clima/M_Terreno_8k.uasset.bak_antes_clima. Imprime CLIMA_TERRENO {json}.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
MAT = '/Game/EclipseZero/Mundo/Terreno/M_Terreno_8k'
MPC = '/Game/EclipseZero/Clima/MPC_Weather'
TEX = '/Game/EclipseZero/Mundo/Terreno/Texturas/T_Terreno_Alturas'
r = {'erros': []}

MASCARAS = '''
float flat = saturate((VN.z - 0.975) * 40.0);
float pud = saturate((Pud * 0.5 - H) * 7.0) * flat;
float neve = saturate(Snow * 1.7 - (1.0 - VN.z) * 4.0 + (H - 0.5) * 0.6) * saturate(Snow * 4.0);   // sem neve = 0 (o ruído sozinho fazia manchas)
float wet = Wet * (1.0 - neve);
float wetPlano = wet * lerp(0.55, 1.0, saturate((VN.z - 0.85) * 7.0));   // encosta escorre: brilha menos
'''
CODIGO = {
    'Cor': MASCARAS + '''
float3 c = C * lerp(1.0, 0.6, wet);
c = lerp(c, C * 0.3, pud * (1.0 - neve));
float3 branco = float3(0.80, 0.83, 0.88) * lerp(0.86, 1.04, H);   // neve com variação (montes e sombras)
return lerp(c, branco, neve);''',
    'Asp': MASCARAS + '''
float a = lerp(R, 0.42, wetPlano);
a = lerp(a, 0.04, pud * (1.0 - neve));
return lerp(a, lerp(0.5, 0.7, H), neve);''',
    'Nor': MASCARAS + '''
float k = max(pud * (1.0 - neve), neve * 0.55);
return normalize(lerp(C, float3(0, 0, 1), k));''',
}
SAIDA = {'Cor': MP.MP_BASE_COLOR, 'Asp': MP.MP_ROUGHNESS, 'Nor': MP.MP_NORMAL}

mat = EAL.load_asset(MAT)
nos = MEL.get_material_expressions(mat)
antigos = {e.get_editor_property('description'): e for e in nos if isinstance(e, unreal.MaterialExpressionCustom)
           and str(e.get_editor_property('description')).startswith('EZ_Clima_')}
# entrada original de cada saída (se já tem os nós, é a 1ª entrada "C" do nó)
orig = {}
for k, prop in SAIDA.items():
    velho = antigos.get('EZ_Clima_' + k)
    if velho:
        orig[k] = MEL.get_inputs_for_material_expression(mat, velho)[0]
    else:
        orig[k] = MEL.get_material_property_input_node(mat, prop)
    if not orig[k]:
        r['erros'].append('saída sem ligação: ' + k)
# apaga o que este script criou antes (nós com descrição EZ_Clima_*)
for e in nos:
    try:
        if str(e.get_editor_property('desc')).startswith('EZ_Clima'):
            MEL.delete_material_expression(mat, e)
    except Exception:
        pass
for e in antigos.values():
    MEL.delete_material_expression(mat, e)

if len(sys.argv) > 1 and sys.argv[1] == 'desfazer':
    for k, prop in SAIDA.items():
        MEL.connect_material_property(orig[k], '', prop)
    r['desfeito'] = True
elif not r['erros']:
    def no(classe, x, y):
        e = MEL.create_material_expression(mat, classe, x, y)
        e.set_editor_property('desc', 'EZ_Clima')
        return e

    def ligar(a, sa, b, sb):
        if not MEL.connect_material_expressions(a, sa, b, sb):
            r['erros'].append('ligação falhou: %s.%s -> %s' % (a.get_name(), sa, sb))

    colecao = EAL.load_asset(MPC)
    params = {}
    for i, n in enumerate(['Wetness', 'PuddleAmount', 'SnowAmount']):
        p = no(unreal.MaterialExpressionCollectionParameter, 200, 1600 + i * 80)
        p.set_editor_property('collection', colecao)
        p.set_editor_property('parameter_name', n)
        params[n] = p
    vn = no(unreal.MaterialExpressionVertexNormalWS, 200, 1850)
    coords = no(unreal.MaterialExpressionLandscapeLayerCoords, 0, 1950)
    coords.set_editor_property('mapping_scale', 12.0)       # 12 quads de 2 m = ruído a cada 24 m
    alt = no(unreal.MaterialExpressionTextureSample, 200, 1950)
    alt.set_editor_property('texture', EAL.load_asset(TEX))
    alt.set_editor_property('sampler_source', unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
    ligar(coords, '', alt, 'UVs')
    for j, k in enumerate(['Cor', 'Asp', 'Nor']):
        c = MEL.create_material_expression(mat, unreal.MaterialExpressionCustom, 600, 1500 + j * 260)
        c.set_editor_property('description', 'EZ_Clima_' + k)
        c.set_editor_property('code', CODIGO[k])
        c.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1 if k == 'Asp'
                              else unreal.CustomMaterialOutputType.CMOT_FLOAT3)
        ents = []
        for n in ['C' if k != 'Asp' else 'R', 'H', 'VN', 'Wet', 'Pud', 'Snow']:
            ci = unreal.CustomInput()
            ci.set_editor_property('input_name', n)
            ents.append(ci)
        c.set_editor_property('inputs', ents)
        ligar(orig[k], '', c, 'C' if k != 'Asp' else 'R')
        ligar(alt, 'R', c, 'H')
        ligar(vn, '', c, 'VN')
        ligar(params['Wetness'], '', c, 'Wet')
        ligar(params['PuddleAmount'], '', c, 'Pud')
        ligar(params['SnowAmount'], '', c, 'Snow')
        MEL.connect_material_property(c, '', SAIDA[k])
    r['nos_clima'] = 3
MEL.recompile_material(mat)
EAL.save_loaded_asset(mat, False)
r['nos_total'] = MEL.get_num_material_expressions(mat)
r['saidas'] = {k: (MEL.get_material_property_input_node(mat, p).get_name() if MEL.get_material_property_input_node(mat, p) else None)
               for k, p in SAIDA.items()}
print('CLIMA_TERRENO ' + json.dumps(r, ensure_ascii=False))
