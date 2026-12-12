"""TEXTURA no chão do mundo do jogo (M_Terreno_Floresta, Landscape do L_Eclipse_Mundo), no lugar das 2 cores
procedurais (Docs/prompts/TERRENO_VEGETACAO_ESTRUTURAS.md, itens 1 e 7: material de terreno com textura, PBR):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/textura_terreno.py [desfazer]
Cor (nó Custom EZ_Terreno_Cor, entra no EZ_Clima_Cor.C no lugar do lerp musgo × solo; o clima continua por cima):
  grama  T_Ground_Grass_D (A_Surface_Footstep) em 2 escalas (2,6 m e 8,3 m, anti-repetição), puxada para o verde do
         projeto (constante Musgo)
  terra  T_Terra_BC (nossa, Tools/Blender/gerar_pisos.py) em manchas onde a grama é rala (mesmo ruído do EZ_Grama_Pesos)
  rocha  T_TerraPedras_BC (nossa; as superfícies Megascans do Quarry são texturas virtuais) nas encostas acima de ~37°
Normal (nó Custom EZ_Terreno_Normal -> Normal do material): os mapas normais das mesmas 3 texturas, misturados igual.
Nos nós Custom usar Texture2DSample(T, TSampler, uv), não T.Sample(): o projeto tem ray tracing e Sample() com
derivadas não compila nos shaders de raio ("Opcode Sample not valid in shader model lib_6_6(closesthit)").
Nós novos com desc 'EZ_Textura'. 'desfazer' apaga esses nós e religa o lerp antigo no EZ_Clima_Cor.C.
Backup antes: asset /Game/EclipseZero/Materials/Backup/M_Terreno_Floresta_antes_textura (salvo) +
Saved/bak_grama/M_Terreno_Floresta.uasset.antes_textura. Imprime TEXTURA_TERRENO {json}."""
import json
import os
import shutil
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
MAT = '/Game/EclipseZero/Materials/M_Terreno_Floresta'
TEX = {
    'Grama': '/Game/A_Surface_Footstep/Environment_Assets/Textures/T_Ground_Grass_D',
    'GramaN': '/Game/A_Surface_Footstep/Environment_Assets/Textures/T_Ground_Grass_N',
    'Terra': '/Game/EclipseZero/Environment/Ground/Textures/Medieval/Terra/T_Terra_BC',
    'TerraN': '/Game/EclipseZero/Environment/Ground/Textures/Medieval/Terra/T_Terra_N',
    # as superfícies Megascans do Quarry são TEXTURAS VIRTUAIS: o nó Custom não aceita ("Bad type TextureVirtual") e o
    # Landscape caía no material padrão (xadrez). Encosta = a nossa terra com pedras (2K, geometria real).
    'Rocha': '/Game/EclipseZero/Environment/Ground/Textures/Medieval/TerraPedras/T_TerraPedras_BC',
    'RochaN': '/Game/EclipseZero/Environment/Ground/Textures/Medieval/TerraPedras/T_TerraPedras_N',
    # máscara da grama (Tools/Mundo/criar_grama_mundo.py): caminho = 0,67 vira terra batida
    'Mask': '/Game/EclipseZero/Mundo/Vegetacao/Grama/T_EZ_MascaraGrama',
}
desfazer = 'desfazer' in sys.argv[1:]
r = {'erros': [], 'desfazer': desfazer}
m = EAL.load_asset(MAT)
ex = list(MEL.get_material_expressions(m))
clima = next((e for e in ex if type(e).__name__ == 'MaterialExpressionCustom' and e.get_editor_property('description') == 'EZ_Clima_Cor'), None)
lerp = next((e for e in ex if type(e).__name__ == 'MaterialExpressionLinearInterpolate'), None)
consts = [e for e in ex if type(e).__name__ == 'MaterialExpressionConstant3Vector']
# musgo = a constante mais verde (G maior que R)
musgo = max(consts, key=lambda e: e.get_editor_property('constant').g - e.get_editor_property('constant').r) if consts else None
solo = min(consts, key=lambda e: e.get_editor_property('constant').g - e.get_editor_property('constant').r) if consts else None
wp0 = next((e for e in ex if type(e).__name__ == 'MaterialExpressionWorldPosition'), None)
if not clima or not lerp:
    r['erros'].append('grafo inesperado: EZ_Clima_Cor=%s lerp=%s' % (bool(clima), bool(lerp)))

# apaga uma versão anterior (idempotente)
for e in ex:
    try:
        if e.get_editor_property('desc') == 'EZ_Textura':
            MEL.delete_material_expression(m, e)
    except Exception:
        pass

if desfazer:
    if clima and lerp:
        MEL.connect_material_expressions(lerp, '', clima, 'C')
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)
elif clima and lerp:
    bk = '/Game/EclipseZero/Materials/Backup/M_Terreno_Floresta_antes_textura'
    if not EAL.does_asset_exist(bk):
        d = EAL.duplicate_asset(MAT, bk)
        if d:
            EAL.save_loaded_asset(d, False)
        r['backup_asset'] = bk
    arq = RAIZ + 'Content/EclipseZero/Materials/M_Terreno_Floresta.uasset'
    os.makedirs(RAIZ + 'Saved/bak_grama', exist_ok=True)
    shutil.copy2(arq, RAIZ + 'Saved/bak_grama/M_Terreno_Floresta.uasset.antes_textura')

    def no(classe, x, y):
        n = MEL.create_material_expression(m, classe, x, y)
        n.set_editor_property('desc', 'EZ_Textura')
        return n

    objs = {}
    for k, (nome, cam) in enumerate(TEX.items()):
        t = EAL.load_asset(cam)
        if not t:
            r['erros'].append('textura ausente: ' + cam)
            continue
        o = no(unreal.MaterialExpressionTextureObject, -1700, -600 + k * 90)
        o.set_editor_property('texture', t)
        if nome.endswith('N') and nome != 'Mask':
            o.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        objs[nome] = o
    wp = no(unreal.MaterialExpressionWorldPosition, -1700, -700)
    nr = no(unreal.MaterialExpressionVertexNormalWS, -1700, -760)
    PESOS = '''
float2 p = WP.xy;
float2 q1 = p / 1200.0; float2 i1 = floor(q1); float2 f1 = frac(q1); f1 = f1 * f1 * (3.0 - 2.0 * f1);
float m1 = lerp(lerp(frac(sin(dot(i1, float2(127.1, 311.7))) * 43758.5453), frac(sin(dot(i1 + float2(1, 0), float2(127.1, 311.7))) * 43758.5453), f1.x),
                lerp(frac(sin(dot(i1 + float2(0, 1), float2(127.1, 311.7))) * 43758.5453), frac(sin(dot(i1 + float2(1, 1), float2(127.1, 311.7))) * 43758.5453), f1.x), f1.y);
float2 q2 = p / 350.0 + 9.7; float2 i2 = floor(q2); float2 f2 = frac(q2); f2 = f2 * f2 * (3.0 - 2.0 * f2);
float m2 = lerp(lerp(frac(sin(dot(i2, float2(269.5, 183.3))) * 43758.5453), frac(sin(dot(i2 + float2(1, 0), float2(269.5, 183.3))) * 43758.5453), f2.x),
                lerp(frac(sin(dot(i2 + float2(0, 1), float2(269.5, 183.3))) * 43758.5453), frac(sin(dot(i2 + float2(1, 1), float2(269.5, 183.3))) * 43758.5453), f2.x), f2.y);
float wTerra = saturate((0.38 - m2) * 3.5) * (0.55 + 0.45 * m1);   // terra onde a grama é rala (mesmo ruído da grama)
float wRocha = saturate((0.80 - normalize(N).z) / 0.12);          // encosta acima de ~37 graus
'''
    COR = PESOS + '''
float3 L = float3(0.3, 0.59, 0.11);
float3 g1 = Texture2DSample(Grama, GramaSampler, p / 260.0).rgb;
float3 g2 = Texture2DSample(Grama, GramaSampler, p / 830.0 + 0.37).rgb;
float3 g = lerp(g1, g2, 0.3 + 0.3 * m1);
float lg = dot(g, L);
// detalhe da textura com a cor do projeto (Musgo): o capim 3D e o chão continuam da mesma família de verde
g = lerp(g * (dot(Musgo.rgb, L) / 0.22), Musgo.rgb * (lg / 0.22), 0.5);
float3 t = Texture2DSample(Terra, TerraSampler, p / 380.0).rgb * (dot(Solo.rgb, L) / 0.24);
float3 rk = Texture2DSample(Rocha, RochaSampler, p / 520.0).rgb;
// pedra cinza neutra: marrom pouco saturado sob o céu azul (Lumen) virava lilás nas encostas das montanhas
rk = dot(rk, L).xxx * float3(0.82, 0.81, 0.75) * 1.1;
float3 c = lerp(g, t, wTerra);
c = lerp(c, rk, wRocha);
// caminhos de terra batida (máscara 0,67 no núcleo; 1,0 = estrutura, já coberta pelo prédio): terra mais escura e lisa
float2 uvm = (p - float2(-100800.0, -100800.0)) / 201600.0;
float mk = Texture2DSampleLevel(Mask, MaskSampler, uvm, 0).r;
float wCam = saturate(mk * 1.5);
return lerp(c, t * 0.8 + float3(0.012, 0.009, 0.005), wCam);
'''
    NORMAL = PESOS + '''
float2 a = Texture2DSample(GramaN, GramaNSampler, p / 260.0).rg * 2.0 - 1.0;
float2 b = Texture2DSample(TerraN, TerraNSampler, p / 380.0).rg * 2.0 - 1.0;
float2 c = Texture2DSample(RochaN, RochaNSampler, p / 520.0).rg * 2.0 - 1.0;
float2 xy = lerp(lerp(a * 0.7, b, wTerra), c, wRocha);
return normalize(float3(xy, sqrt(saturate(1.0 - dot(xy, xy)))));
'''

    def custom(desc, codigo, entradas, tipo, y):
        c = no(unreal.MaterialExpressionCustom, -1250, y)
        c.set_editor_property('description', desc)
        c.set_editor_property('code', codigo)
        c.set_editor_property('output_type', tipo)
        ci_l = []
        for n_ in entradas:
            ci = unreal.CustomInput()
            ci.set_editor_property('input_name', n_)
            ci_l.append(ci)
        c.set_editor_property('inputs', ci_l)
        fontes = {'WP': wp, 'N': nr, 'Musgo': musgo, 'Solo': solo}
        fontes.update(objs)
        for n_ in entradas:
            if not MEL.connect_material_expressions(fontes[n_], '', c, n_):
                r['erros'].append('%s: ligação %s' % (desc, n_))
        return c

    cor = custom('EZ_Terreno_Cor', COR, ['WP', 'N', 'Musgo', 'Solo', 'Grama', 'Terra', 'Rocha', 'Mask'], unreal.CustomMaterialOutputType.CMOT_FLOAT3, -650)
    nrm = custom('EZ_Terreno_Normal', NORMAL, ['WP', 'N', 'GramaN', 'TerraN', 'RochaN'], unreal.CustomMaterialOutputType.CMOT_FLOAT3, -450)
    if not MEL.connect_material_expressions(cor, '', clima, 'C'):
        r['erros'].append('ligar cor no EZ_Clima_Cor.C')
    if not MEL.connect_material_property(nrm, '', unreal.MaterialProperty.MP_NORMAL):
        r['erros'].append('ligar normal')
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    st = MEL.get_statistics(m)
    r['instrucoes_pixel'] = st.num_pixel_shader_instructions
    r['amostras_textura'] = st.num_pixel_texture_samples
print('TEXTURA_TERRENO ' + json.dumps(r, ensure_ascii=False))
