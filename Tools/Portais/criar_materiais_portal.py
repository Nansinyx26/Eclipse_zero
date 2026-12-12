"""Materiais dos PORTAIS e do RETORNO À AURORA em /Game/EclipseZero/VFX/Portais (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Portais/criar_materiais_portal.py
Todos com um nó Custom (HLSL) e parâmetros que o C++ muda em tempo real (AEZPortal: Ativacao 0–1, Pulso, CorEnergia;
AEZLightColumn: Intensidade, CorEnergia):
  M_EZ_PortalSuperficie  superfície dimensional (aditiva): espiral que gira e afunila, núcleo claro, borda brilhante
  M_EZ_PortalRunas       anel no chão (aditivo): 2 aros e uma faixa de glifos; a energia circula pelos glifos
  M_EZ_PortalCristal     cristal (opaco, iluminado): brilho de borda (fresnel) que pulsa; cor própria CorCristal
  M_EZ_PortalParticula   partículas suspensas (aditivas, instanciadas): flutuam e piscam por instância (WPO)
  M_EZ_ColunaLuz         coluna do Retorno (aditiva): forte embaixo, some no alto, listras subindo
  M_EZ_AnelLuz           anéis do Retorno (aditivos)
Idempotente (recria o grafo). Imprime MATERIAIS_PORTAL {json}."""
import json

import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
PASTA = '/Game/EclipseZero/VFX/Portais'
F1, F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT3
r = {'erros': [], 'materiais': {}}

RUIDO = '''
float vn(float2 q) { float2 i = floor(q); float2 f = frac(q); f = f * f * (3.0 - 2.0 * f);
  float a = frac(sin(dot(i, float2(127.1, 311.7))) * 43758.5453); float b = frac(sin(dot(i + float2(1, 0), float2(127.1, 311.7))) * 43758.5453);
  float c = frac(sin(dot(i + float2(0, 1), float2(127.1, 311.7))) * 43758.5453); float d = frac(sin(dot(i + float2(1, 1), float2(127.1, 311.7))) * 43758.5453);
  return lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y); }
'''

SUPERFICIE_BASE = '''
float2 p = UV - 0.5;
// forma: 0 = elipse (arco de pedra), 1 = retângulo de cantos redondos (pórtico neon)
float2 qd = abs(p) * 2.0;
float r = lerp(length(p) * 2.0, max(max(qd.x, qd.y), length(max(qd - 0.7, 0.0)) + 0.7), Forma);
'''
SUPERFICIE = SUPERFICIE_BASE + '''
float a = atan2(p.y, p.x);
// redemoinho sem emenda: o ponto gira mais perto do centro e o ruído é amostrado em coordenadas cartesianas
float giro = T * 0.55 + (1.0 - saturate(r)) * 4.5;
float cs = cos(giro), sn = sin(giro);
float2 pr = float2(p.x * cs - p.y * sn, p.x * sn + p.y * cs) * 5.0;
float2 i = floor(pr); float2 f = frac(pr); f = f * f * (3.0 - 2.0 * f);
float n1 = lerp(lerp(frac(sin(dot(i, float2(127.1, 311.7))) * 43758.5453), frac(sin(dot(i + float2(1, 0), float2(127.1, 311.7))) * 43758.5453), f.x),
                lerp(frac(sin(dot(i + float2(0, 1), float2(127.1, 311.7))) * 43758.5453), frac(sin(dot(i + float2(1, 1), float2(127.1, 311.7))) * 43758.5453), f.x), f.y);
float2 pr2 = pr * 2.1 + float2(T * 0.3, -T * 0.2);
float2 i2 = floor(pr2); float2 f2 = frac(pr2); f2 = f2 * f2 * (3.0 - 2.0 * f2);
float n2 = lerp(lerp(frac(sin(dot(i2, float2(269.5, 183.3))) * 43758.5453), frac(sin(dot(i2 + float2(1, 0), float2(269.5, 183.3))) * 43758.5453), f2.x),
                lerp(frac(sin(dot(i2 + float2(0, 1), float2(269.5, 183.3))) * 43758.5453), frac(sin(dot(i2 + float2(1, 1), float2(269.5, 183.3))) * 43758.5453), f2.x), f2.y);
float faixas = 0.5 + 0.5 * sin(a * 3.0 + r * 12.0 - T * 1.8);   // contínuo em a (múltiplo inteiro)
float sw = pow(saturate(n1 * 0.65 + n2 * 0.35 + (faixas - 0.5) * 0.45 * saturate((r - 0.18) * 4.0)), 2.2);
float rim = saturate(1.0 - abs(r - 0.94) * 12.0);
float core = pow(saturate(1.0 - r * 2.2), 2.0);
float energia = (0.15 + 0.85 * Ativ) + Pul * 1.8;
float3 fundo = Cor.rgb * Cor.rgb * 0.12;                     // azul profundo (a superfície tapa o que está atrás)
float3 c = fundo + Cor.rgb * (sw * 1.6 + rim * 1.8) + float3(0.75, 0.88, 1.0) * core * 0.6;
return c * energia * Int;
'''
SUPERFICIE_OPAC = SUPERFICIE_BASE + '''
float mask = saturate((1.0 - r) * 7.0);
return mask * (0.5 + 0.38 * Ativ + 0.12 * saturate(Pul));
'''

RUNAS = '''
float2 p = UV - 0.5; float r = length(p) * 2.0; float a = atan2(p.y, p.x); float u = a / 6.2831853 + 0.5;
float aro1 = saturate(1.0 - abs(r - 0.95) * 90.0);
float aro2 = saturate(1.0 - abs(r - 0.70) * 90.0);
float aro3 = saturate(1.0 - abs(r - 0.66) * 160.0) * 0.6;
// faixa de runas entre os aros: traços finos (verticais, horizontais e diagonais) por célula, não blocos
float banda = step(0.74, r) * step(r, 0.91);
float seg = frac(u + T * 0.004) * 56.0;
float cel = floor(seg); float fs = frac(seg);
float fr = saturate((r - 0.74) / 0.17);
float h1 = frac(sin(cel * 12.9898) * 43758.5453), h2 = frac(sin(cel * 78.233) * 43758.5453), h3 = frac(sin(cel * 37.719) * 43758.5453);
float lw = 0.07;
float traco = 0.0;
traco = max(traco, step(abs(fs - 0.5), lw) * step(0.15, fr) * step(fr, 0.85));                       // haste
traco = max(traco, step(abs(fr - lerp(0.25, 0.75, h1)), lw * 1.2) * step(0.25, fs) * step(fs, 0.75)); // travessa
traco = max(traco, step(0.5, h2) * step(abs((fs - 0.5) - (fr - 0.5) * lerp(-1.0, 1.0, h3)), lw)
                 * step(abs(fs - 0.5), 0.3) * step(abs(fr - 0.5), 0.35));                             // diagonal
traco *= step(0.12, frac(cel * 0.6180339));                                                            // alguns vãos
float pulso = 0.55 + 0.45 * sin(T * 2.2 - u * 6.2831853 * 3.0);
float lit = (0.22 + 0.78 * Ativ) + Pul * 1.6;
float3 c = Cor.rgb * (aro1 * 1.4 + aro2 * 1.0 + aro3 + banda * traco * pulso * 1.3);
return c * lit * Int * step(r, 1.0);
'''

CRISTAL = '''
float f = pow(1.0 - saturate(abs(dot(normalize(N), normalize(V)))), 1.5);
float pulso = 0.82 + 0.18 * sin(T * 1.7);
return Cor.rgb * Cor.rgb * (0.35 + f * 1.8) * ((0.2 + 0.8 * Ativ) + Pul * 2.0) * pulso * Int;
'''

PARTICULA = '''
float pisca = 0.55 + 0.45 * sin(T * 3.1 + R * 40.0);
return Cor.rgb * pisca * ((0.25 + 0.75 * Ativ) + Pul * 1.5) * Int;
'''
PARTICULA_WPO = '''
float fase = R * 6.2831853;
return float3(cos(T * 0.45 + fase) * 18.0, sin(T * 0.45 + fase) * 18.0, sin(T * 0.8 + fase * 2.0) * 30.0);
'''

COLUNA = '''
float t = saturate(LP.z / 100.0 + 0.5);
float fade = pow(1.0 - t, 1.3) * saturate(t * 10.0);
float core = pow(saturate(abs(dot(normalize(N), normalize(V)))), 1.5);
float listras = 0.7 + 0.3 * sin(t * 30.0 - T * 7.0);
return Cor.rgb * fade * core * listras * Int * 3.0;
'''

ANEL = '''
float r = length(UV - 0.5) * 2.0;
float aro = saturate(1.0 - abs(r - 0.86) * 16.0);
float halo = saturate(1.0 - abs(r - 0.86) * 4.0) * 0.3;
return Cor.rgb * (aro + halo) * Int * 2.5 * step(r, 1.0);
'''

AZUL = (0.2, 0.55, 1.0, 1.0)
DEFS = {
    'M_EZ_PortalSuperficie': dict(blend='TRANSL', lit=False, isms=False, codigo=SUPERFICIE, opac=SUPERFICIE_OPAC,
                                 ent=['UV', 'T', ('Ativ', 's', 'Ativacao', 0.0), ('Pul', 's', 'Pulso', 0.0), ('Cor', 'v', 'CorEnergia', AZUL), ('Int', 's', 'Intensidade', 1.4), ('Forma', 's', 'Forma', 0.0)]),
    'M_EZ_PortalRunas': dict(blend='ADD', lit=False, isms=False, codigo=RUNAS,
                            ent=['UV', 'T', ('Ativ', 's', 'Ativacao', 0.0), ('Pul', 's', 'Pulso', 0.0), ('Cor', 'v', 'CorEnergia', AZUL), ('Int', 's', 'Intensidade', 2.6)]),
    'M_EZ_PortalCristal': dict(blend='OPACO', lit=True, isms=True, codigo=CRISTAL,
                              ent=['N', 'V', 'T', ('Ativ', 's', 'Ativacao', 0.0), ('Pul', 's', 'Pulso', 0.0), ('Cor', 'v', 'CorCristal', (0.3, 0.65, 1.0, 1.0)), ('Int', 's', 'Intensidade', 2.2)]),
    'M_EZ_PortalParticula': dict(blend='ADD', lit=False, isms=True, codigo=PARTICULA, wpo=PARTICULA_WPO,
                                ent=['T', 'R', ('Ativ', 's', 'Ativacao', 0.0), ('Pul', 's', 'Pulso', 0.0), ('Cor', 'v', 'CorEnergia', AZUL), ('Int', 's', 'Intensidade', 10.0)]),
    'M_EZ_ColunaLuz': dict(blend='ADD', lit=False, isms=False, codigo=COLUNA,
                          ent=['LP', 'N', 'V', 'T', ('Cor', 'v', 'CorEnergia', (1.0, 0.7, 0.35, 1.0)), ('Int', 's', 'Intensidade', 1.0)]),
    'M_EZ_AnelLuz': dict(blend='ADD', lit=False, isms=False, codigo=ANEL,
                        ent=['UV', 'T', ('Cor', 'v', 'CorEnergia', (1.0, 0.7, 0.35, 1.0)), ('Int', 's', 'Intensidade', 1.0)]),
}


def construir(nome, d):
    caminho = PASTA + '/' + nome
    if EAL.does_asset_exist(caminho):
        mat = EAL.load_asset(caminho)
        for _ in range(5):
            velhos = list(MEL.get_material_expressions(mat))
            if not velhos:
                break
            for e in velhos:
                MEL.delete_material_expression(mat, e)
    else:
        mat = AT.create_asset(nome, PASTA, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property('blend_mode', {'ADD': unreal.BlendMode.BLEND_ADDITIVE, 'TRANSL': unreal.BlendMode.BLEND_TRANSLUCENT}.get(d['blend'], unreal.BlendMode.BLEND_OPAQUE))
    mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_DEFAULT_LIT if d['lit'] else unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('two_sided', d['blend'] != 'OPACO')
    if d['isms']:
        mat.set_editor_property('used_with_instanced_static_meshes', True)

    def no(classe, x, y):
        return MEL.create_material_expression(mat, classe, x, y)

    fontes = {}
    for k, e in enumerate(d['ent']):
        y = -300 + k * 90
        if e == 'UV':
            fontes['UV'] = no(unreal.MaterialExpressionTextureCoordinate, -900, y)
        elif e == 'T':
            fontes['T'] = no(unreal.MaterialExpressionTime, -900, y)
        elif e == 'N':
            fontes['N'] = no(unreal.MaterialExpressionVertexNormalWS, -900, y)
        elif e == 'V':
            fontes['V'] = no(unreal.MaterialExpressionCameraVectorWS, -900, y)
        elif e == 'LP':
            fontes['LP'] = no(unreal.MaterialExpressionLocalPosition, -900, y)
        elif e == 'R':
            fontes['R'] = no(unreal.MaterialExpressionPerInstanceRandom, -900, y)
        else:
            nm, tipo, pnome, padrao = e
            if tipo == 's':
                p = no(unreal.MaterialExpressionScalarParameter, -900, y)
                p.set_editor_property('default_value', padrao)
            else:
                p = no(unreal.MaterialExpressionVectorParameter, -900, y)
                p.set_editor_property('default_value', unreal.LinearColor(*padrao))
            p.set_editor_property('parameter_name', pnome)
            p.set_editor_property('group', 'Portal')
            fontes[nm] = p
    nomes = [e if isinstance(e, str) else e[0] for e in d['ent']]

    def custom(codigo, tipo, x, y):
        c = no(unreal.MaterialExpressionCustom, x, y)
        c.set_editor_property('code', codigo)
        c.set_editor_property('output_type', tipo)
        ents = []
        for n in nomes:
            ci = unreal.CustomInput()
            ci.set_editor_property('input_name', n)
            ents.append(ci)
        c.set_editor_property('inputs', ents)
        for n in nomes:
            if not MEL.connect_material_expressions(fontes[n], '', c, n):
                r['erros'].append('%s: ligação %s' % (nome, n))
        return c

    emi = custom(d['codigo'], F3, -400, 0)
    if not MEL.connect_material_property(emi, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR):
        r['erros'].append(nome + ': emissivo')
    if d.get('opac'):
        o = custom(d['opac'], F1, -400, 450)
        if not MEL.connect_material_property(o, '', unreal.MaterialProperty.MP_OPACITY):
            r['erros'].append(nome + ': opacidade')
    if d.get('wpo'):
        w = custom(d['wpo'], F3, -400, 300)
        if not MEL.connect_material_property(w, '', unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET):
            r['erros'].append(nome + ': wpo')
    if d['lit']:
        bc = no(unreal.MaterialExpressionConstant3Vector, -400, -250)
        bc.set_editor_property('constant', unreal.LinearColor(0.03, 0.08, 0.2, 1.0))
        MEL.connect_material_property(bc, '', unreal.MaterialProperty.MP_BASE_COLOR)
        rg = no(unreal.MaterialExpressionConstant, -400, -150)
        rg.set_editor_property('r', 0.12)
        MEL.connect_material_property(rg, '', unreal.MaterialProperty.MP_ROUGHNESS)
        sp = no(unreal.MaterialExpressionConstant, -400, -100)
        sp.set_editor_property('r', 0.8)
        MEL.connect_material_property(sp, '', unreal.MaterialProperty.MP_SPECULAR)
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat, False)
    st = MEL.get_statistics(mat)
    r['materiais'][nome] = {'instr_pixel': st.num_pixel_shader_instructions, 'nos': MEL.get_num_material_expressions(mat)}


for nome, d in DEFS.items():
    try:
        construir(nome, d)
    except Exception as e:
        r['erros'].append('%s: %s' % (nome, e))

# cristal dourado da Aurora (portal especial da cidade principal)
cam = PASTA + '/MI_EZ_PortalCristal_Aurora'
mi = EAL.load_asset(cam) if EAL.does_asset_exist(cam) else \
    AT.create_asset('MI_EZ_PortalCristal_Aurora', PASTA, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
MEL.set_material_instance_parent(mi, EAL.load_asset(PASTA + '/M_EZ_PortalCristal'))
MEL.set_material_instance_vector_parameter_value(mi, 'CorCristal', unreal.LinearColor(1.0, 0.72, 0.3, 1.0))
MEL.update_material_instance(mi)
EAL.save_loaded_asset(mi, False)
cam = PASTA + '/MI_EZ_PortalSuperficie_Neon'
mi = EAL.load_asset(cam) if EAL.does_asset_exist(cam) else     AT.create_asset('MI_EZ_PortalSuperficie_Neon', PASTA, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
MEL.set_material_instance_parent(mi, EAL.load_asset(PASTA + '/M_EZ_PortalSuperficie'))
MEL.set_material_instance_scalar_parameter_value(mi, 'Forma', 1.0)
MEL.update_material_instance(mi)
EAL.save_loaded_asset(mi, False)
print('MATERIAIS_PORTAL ' + json.dumps(r, ensure_ascii=False))
