"""Eclipse Zero · Assets do sistema orbital (roda no editor, PIE parado).

  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/criar_assets.py base        texturas, malhas, materiais, MIs
  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/criar_assets.py materiais   refaz SÓ o grafo dos 3 materiais
  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/criar_assets.py da          DA_EZ_OrbitalConfiguration (C++ compilado)
  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/criar_assets.py ator        põe o EZ_CeuOrbital no nível aberto
  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/criar_assets.py astros      4 astros novos (texturas, MIs, DA)
  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/criar_assets.py sol         prioridade 1 no sol do nível
  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/criar_assets.py anel        anel de gelo no Planeta01 + sombras

Destino /Game/EclipseZero/Celeste/. Fontes em SourceArt/Celeste/ (gerar_texturas.py, gerar_malhas_blender.py).
Nada existente é sobrescrito: texturas, malhas, MIs e o DA só são criados se faltarem. "materiais" refaz apenas o grafo
dos materiais deste sistema (M_EZ_Celeste_*), que são deste script.
Texturas: fonte 2048 x 1024 guardada; tamanho máximo no jogo 1024 (decisão do usuário: cenário = 1024).
Materiais (parâmetros escritos pelo AEZCelestialSystem: Noite, Visibilidade, BrilhoNoturno, DirecaoSol, RaioInterno):
  M_EZ_Celeste_Superficie  Default Lit, Masked (some por pontilhado com Visibilidade); nuvens deslizam pelo tempo; oceano
                           (alfa da cor) mais liso; à noite o lado virado para o sol brilha de leve (emissivo controlado).
  M_EZ_Celeste_Atmosfera   casca translúcida aditiva, unlit: halo na borda do planeta, tom de pôr do sol no terminador.
  M_EZ_Celeste_Anel        translúcido, dois lados: faixas procedurais, buraco interno (RaioInterno).
Imprime EZ_CELESTE {json}.
"""
import json
import os
import sys

import unreal

sys.stdout.reconfigure(encoding="utf-8")
MODO = sys.argv[1] if len(sys.argv) > 1 else 'base'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
FONTE = RAIZ + 'SourceArt/Celeste/'
DEST = '/Game/EclipseZero/Celeste'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
r = {'modo': MODO, 'criados': [], 'ja_existiam': []}

if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_CELESTE ' + json.dumps({'erro': 'PIE rodando: pare antes de criar assets'}))
    raise SystemExit


def existe(caminho):
    return EAL.does_asset_exist(caminho)


# ------------------------------------------------------------------ texturas
TEX = {
    'T_EZ_Planeta01_Albedo': 'cor',
    'T_EZ_Planeta01_Normal': 'normal',
    'T_EZ_Planeta01_Nuvens': 'cinza',
    'T_EZ_Lua01_Albedo': 'cor',
    'T_EZ_Lua01_Normal': 'normal',
}


def textura(nome, tipo):
    caminho = DEST + '/Texturas/' + nome
    if existe(caminho):
        r['ja_existiam'].append(caminho)
        return EAL.load_asset(caminho)
    t = unreal.AssetImportTask()
    t.filename = FONTE + nome + '.png'
    t.destination_path = DEST + '/Texturas'
    t.destination_name = nome
    t.automated = True
    t.replace_existing = False
    t.save = False
    AT.import_asset_tasks([t])
    tx = EAL.load_asset(caminho)
    if not tx:
        raise RuntimeError('textura não importou: ' + nome)
    if tipo == 'normal':
        tx.set_editor_property('srgb', False)
        tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
        tx.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
    elif tipo == 'cinza':
        tx.set_editor_property('srgb', False)
        tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_GRAYSCALE)
        tx.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD)
    else:
        tx.set_editor_property('srgb', True)
        tx.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD)
        if tipo == 'emissivo':
            # PNG em tons de cinza entra como G8/Grayscale; o parâmetro Emissivo usa amostrador de cor
            tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_DEFAULT)
    tx.set_editor_property('max_texture_size', 1024)
    EAL.save_loaded_asset(tx, False)
    r['criados'].append(caminho)
    return tx


# ------------------------------------------------------------------ malhas
MALHAS = ['SM_EZ_Celeste_Esfera', 'SM_EZ_Celeste_EsferaAlta', 'SM_EZ_Celeste_Anel']


def malha(nome):
    caminho = DEST + '/Malhas/' + nome
    if existe(caminho):
        r['ja_existiam'].append(caminho)
        return EAL.load_asset(caminho)
    ui = unreal.FbxImportUI()
    ui.import_mesh = True
    ui.import_as_skeletal = False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    ui.import_materials = False
    ui.import_textures = False
    ui.import_animations = False
    sd = ui.static_mesh_import_data
    for k, v in (('combine_meshes', True), ('generate_lightmap_u_vs', False), ('auto_generate_collision', False),
                 ('build_nanite', False), ('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)):
        try:
            sd.set_editor_property(k, v)
        except Exception as e:
            r.setdefault('avisos', []).append('%s: %s' % (k, str(e)[:80]))
    t = unreal.AssetImportTask()
    t.filename = FONTE + nome + '.fbx'
    t.destination_path = DEST + '/Malhas'
    t.destination_name = nome
    t.automated = True
    t.replace_existing = False
    t.save = False
    t.options = ui
    AT.import_asset_tasks([t])
    sm = EAL.load_asset(caminho)
    if not isinstance(sm, unreal.StaticMesh):
        raise RuntimeError('malha não importou: ' + nome)
    try:
        ns = sm.get_editor_property('nanite_settings')
        if ns.get_editor_property('enabled'):
            ns.set_editor_property('enabled', False)
            sm.set_editor_property('nanite_settings', ns)
    except Exception as e:
        r.setdefault('avisos', []).append('nanite %s: %s' % (nome, str(e)[:80]))
    EAL.save_loaded_asset(sm, False)
    b = sm.get_bounds()
    r.setdefault('malhas', {})[nome] = {'caixa_cm': [round(b.box_extent.x * 2, 1), round(b.box_extent.y * 2, 1), round(b.box_extent.z * 2, 1)],
                                        'vertices': unreal.EditorStaticMeshLibrary.get_number_verts(sm, 0)}
    r['criados'].append(caminho)
    return sm


# ------------------------------------------------------------------ ajudantes de material
def esc(m, nome, val, x, y):
    e = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property('parameter_name', nome)
    e.set_editor_property('default_value', val)
    return e


def vet(m, nome, cor, x, y):
    e = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, x, y)
    e.set_editor_property('parameter_name', nome)
    e.set_editor_property('default_value', unreal.LinearColor(*cor))
    return e


def texp(m, nome, tex, amostrador, x, y):
    e = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
    e.set_editor_property('parameter_name', nome)
    e.set_editor_property('sampler_type', amostrador)
    e.set_editor_property('texture', tex)
    return e


def cus(m, descricao, codigo, entradas, tipo, x, y):
    e = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
    e.set_editor_property('description', descricao)
    e.set_editor_property('output_type', tipo)
    ins = []
    for n in entradas:
        i = unreal.CustomInput()
        i.set_editor_property('input_name', n)
        ins.append(i)
    e.set_editor_property('inputs', ins)
    e.set_editor_property('code', codigo)
    return e


def liga(a, saida, b, entrada):
    if not MEL.connect_material_expressions(a, saida, b, entrada):
        raise RuntimeError('ligação falhou: %s.%s -> %s.%s' % (a.get_name(), saida, b.get_name(), entrada))


def prop(a, saida, p):
    if not MEL.connect_material_property(a, saida, p):
        raise RuntimeError('ligação falhou: %s.%s -> %s' % (a.get_name(), saida, p))


F1, F2, F3 = (unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT2,
              unreal.CustomMaterialOutputType.CMOT_FLOAT3)
ST = unreal.MaterialSamplerType


def pontilhado(m, alfa, x, y):
    """Some por pontilhado temporal (o TSR suaviza). O Python da 5.8 não expõe MaterialExpressionDitherTemporalAA pelo
    nome: carrega a classe pelo caminho; se não der, nó Custom equivalente (fica se Alfa > ruído, com o corte padrão 1/3)."""
    try:
        cls = unreal.load_class(None, '/Script/Engine.MaterialExpressionDitherTemporalAA')
        if cls:
            e = MEL.create_material_expression(m, cls, x, y)
            liga(alfa, '', e, 'Alpha')
            r['pontilhado'] = 'DitherTemporalAA'
            return e
    except Exception as ex:
        r.setdefault('avisos', []).append('DitherTemporalAA: %s' % str(ex)[:120])
    e = cus(m, 'Pontilhado temporal',
            'float n = InterleavedGradientNoise(Parameters.SvPosition.xy, View.StateFrameIndexMod8);\n'
            'return Alfa - n + 0.3333;', ['Alfa'], F1, x, y)
    liga(alfa, '', e, 'Alfa')
    r['pontilhado'] = 'Custom'
    return e


def material(nome):
    caminho = DEST + '/Materiais/' + nome
    if existe(caminho):
        m = EAL.load_asset(caminho)
        if MODO not in ('materiais', 'anel'):   # 'anel' só chama m_anel e m_superficie
            r['ja_existiam'].append(caminho)
            return m, False
        MEL.delete_all_material_expressions(m)
        return m, True
    m = AT.create_asset(nome, DEST + '/Materiais', unreal.Material, unreal.MaterialFactoryNew())
    r['criados'].append(caminho)
    return m, True


def parametros_ceu(m, x, y):
    """Parâmetros que o AEZCelestialSystem escreve (valores padrão = dia claro, tudo visível)."""
    return (esc(m, 'Noite', 0.0, x, y), esc(m, 'Visibilidade', 1.0, x, y + 80), esc(m, 'BrilhoNoturno', 1.0, x, y + 160),
            vet(m, 'DirecaoSol', (0.0, 0.0, 1.0, 0.0), x, y + 240))


def m_superficie(tex):
    m, novo = material('M_EZ_Celeste_Superficie')
    if not novo:
        return m
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    # NÃO usar "Is Sky": exige Unlit e, com qualquer material de céu na cena, a SkyAtmosphere deixa de desenhar os
    # pixels de céu (SkyAtmosphereRendering.cpp: bRenderSkyPixel = !bSceneHasSkyMaterial). A perspectiva aérea que
    # desbota o disco de dia é compensada pelo BrilhoDia (realce do lado iluminado).
    m.set_editor_property('is_sky', False)
    cor = texp(m, 'Cor', tex['T_EZ_Planeta01_Albedo'], ST.SAMPLERTYPE_COLOR, -1400, -400)
    nrm = texp(m, 'Normal', tex['T_EZ_Planeta01_Normal'], ST.SAMPLERTYPE_NORMAL, -1400, 400)
    uv = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1900, 0)
    tempo = MEL.create_material_expression(m, unreal.MaterialExpressionTime, -1900, 100)
    vel = esc(m, 'VelocidadeNuvens', 0.0005, -1900, 200)
    uvn = cus(m, 'UV das nuvens', 'return UV + float2(frac(T * Vel), 0.0);', ['UV', 'T', 'Vel'], F2, -1650, 50)
    liga(uv, '', uvn, 'UV')
    liga(tempo, '', uvn, 'T')
    liga(vel, '', uvn, 'Vel')
    nuv = texp(m, 'Nuvens', tex['T_EZ_Planeta01_Nuvens'], ST.SAMPLERTYPE_LINEAR_GRAYSCALE, -1400, 0)
    liga(uvn, '', nuv, 'UVs')
    opn = esc(m, 'OpacidadeNuvens', 1.0, -1100, 150)
    cn = vet(m, 'CorNuvens', (0.86, 0.88, 0.92, 1.0), -1100, 230)
    rt = esc(m, 'RugosidadeTerra', 0.85, -1100, 330)
    ro = esc(m, 'RugosidadeOceano', 0.32, -1100, 410)
    kn = esc(m, 'IntensidadeNormal', 1.0, -1100, 490)
    knoite = esc(m, 'IntensidadeNoite', 1.0, -1100, 570)
    kdia = esc(m, 'BrilhoDia', 0.0, -1100, 650)          # realce do lado iluminado de dia (o céu claro apaga o disco)
    noite, vis, brilho, sol = parametros_ceu(m, -1100, 700)
    # Brilho próprio opcional (lava, fendas); padrão preto = nada brilha
    emt = texp(m, 'Emissivo', EAL.load_asset('/Engine/EngineResources/Black'), ST.SAMPLERTYPE_COLOR, -1400, 800)
    ce = vet(m, 'CorEmissiva', (1.0, 0.35, 0.08, 1.0), -1100, 1050)
    ke = esc(m, 'BrilhoEmissivo', 0.0, -1100, 1130)

    base = cus(m, 'Cor + nuvens', 'float c = saturate(N * Op);\nreturn lerp(Cor.rgb, CN.rgb, c);',
               ['Cor', 'N', 'Op', 'CN'], F3, -700, -300)
    for a, s, b in ((cor, 'RGBA', 'Cor'), (nuv, 'R', 'N'), (opn, '', 'Op'), (cn, '', 'CN')):
        liga(a, s, base, b)
    rug = cus(m, 'Rugosidade', 'float r = lerp(RT, RO, Cor.a);\nreturn lerp(r, 0.9, saturate(N * Op));',
              ['Cor', 'N', 'Op', 'RT', 'RO'], F1, -700, -100)
    for a, s, b in ((cor, 'RGBA', 'Cor'), (nuv, 'R', 'N'), (opn, '', 'Op'), (rt, '', 'RT'), (ro, '', 'RO')):
        liga(a, s, rug, b)
    nor = cus(m, 'Normal sob nuvens', 'float3 n = Nt;\nn.xy *= K * (1.0 - saturate(N * Op));\nreturn normalize(n);',
              ['Nt', 'N', 'Op', 'K'], F3, -700, 100)
    for a, s, b in ((nrm, 'RGB', 'Nt'), (nuv, 'R', 'N'), (opn, '', 'Op'), (kn, '', 'K')):
        liga(a, s, nor, b)
    nws = MEL.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -1000, 900)
    # Sombra do anel no planeta (2026-12-11): o anel fica no equador (Z local do planeta). Raios em raios do planeta;
    # AnelOpacidade 0 = planeta sem anel (padrão). Escurece a cor base: vale para o sol direto e para o brilho noturno.
    ai = esc(m, 'AnelInterno', 0.0, -1100, 1210)
    ae = esc(m, 'AnelExterno', 1.0, -1100, 1290)
    ao = esc(m, 'AnelOpacidade', 0.0, -1100, 1370)
    zc = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1100, 1450)
    zc.set_editor_property('constant', unreal.LinearColor(0.0, 0.0, 1.0, 0.0))
    eixo = MEL.create_material_expression(m, unreal.MaterialExpressionTransform, -900, 1450)
    eixo.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL)
    eixo.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    liga(zc, '', eixo, '')
    som = cus(m, 'Sombra do anel',
              'if (AO <= 0.0) return 1.0;\n'
              'float3 p = normalize(Nw);\nfloat3 z = normalize(Ax);\nfloat3 s = normalize(S.xyz);\n'
              'float sz = dot(s, z);\n'
              'if (abs(sz) < 1e-3) return 1.0;\n'
              'float t = -dot(p, z) / sz;\n'
              'if (t <= 0.0) return 1.0;\n'
              '// mesmas faixas do M_EZ_Celeste_Anel (r = raio / raio externo)\n'
              'float r = length(p + t * s) / AE;\n'
              'float ri = AI / AE;\n'
              'float b = saturate(0.55 + 0.22 * sin(r * 90.0) + 0.15 * sin(r * 233.0 + 1.3) + 0.08 * sin(r * 511.0 + 2.1));\n'
              'float lac = 1.0 - 0.85 * exp(-pow((r - lerp(ri, 1.0, 0.62)) / 0.012, 2.0));\n'
              'float msk = smoothstep(ri, ri + 0.03, r) * (1.0 - smoothstep(0.97, 1.0, r));\n'
              'return 1.0 - 0.85 * saturate(b * lac * msk * AO);',
              ['Nw', 'Ax', 'S', 'AI', 'AE', 'AO'], F1, -700, 1300)
    for a, b in ((nws, 'Nw'), (eixo, 'Ax'), (sol, 'S'), (ai, 'AI'), (ae, 'AE'), (ao, 'AO')):
        liga(a, '', som, b)
    base_s = cus(m, 'Cor com sombra do anel', 'return B * K;', ['B', 'K'], F3, -450, -300)
    liga(base, '', base_s, 'B')
    liga(som, '', base_s, 'K')
    base = base_s
    emi = cus(m, 'Brilho do lado do sol + brilho próprio',
              'float d = dot(normalize(Nw), normalize(S.xyz));\n'
              'float l = saturate(d) * smoothstep(-0.08, 0.12, d);\n'
              '// noite: só o lado do sol acende (fases); dia: realce leve do mesmo lado\n'
              'float3 luz = B * l * (Noite * Br * In + (1.0 - Noite) * Dia);\n'
              '// brilho próprio: mais forte no lado escuro e à noite, mais fraco sob o sol\n'
              'float3 brasa = E.rgb * CE.rgb * KE * lerp(0.35, 1.0, saturate(Noite + (1.0 - l)));\n'
              'return (luz + brasa) * Vis;',
              ['B', 'Nw', 'S', 'Noite', 'Vis', 'Br', 'In', 'Dia', 'E', 'CE', 'KE'], F3, -400, 300)
    for a, s, b in ((base, '', 'B'), (nws, '', 'Nw'), (sol, '', 'S'), (noite, '', 'Noite'), (vis, '', 'Vis'),
                    (brilho, '', 'Br'), (knoite, '', 'In'), (kdia, '', 'Dia'), (emt, 'RGB', 'E'), (ce, '', 'CE'),
                    (ke, '', 'KE')):
        liga(a, s, emi, b)
    dit = pontilhado(m, vis, -400, 550)
    # Astro no espaço não recebe a luz ambiente do céu (SkyLight/Lumen): sem isso o lado escuro fica azul-céu e
    # o disco some de dia (teste 2026-12-06). AO multiplica só a luz indireta; o sol direto continua.
    amb = esc(m, 'LuzAmbiente', 0.0, -400, 700)
    prop(amb, '', unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    prop(base, '', unreal.MaterialProperty.MP_BASE_COLOR)
    prop(rug, '', unreal.MaterialProperty.MP_ROUGHNESS)
    prop(nor, '', unreal.MaterialProperty.MP_NORMAL)
    prop(emi, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    prop(dit, '', unreal.MaterialProperty.MP_OPACITY_MASK)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    return m


def m_atmosfera():
    m, novo = material('M_EZ_Celeste_Atmosfera')
    if not novo:
        return m
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    for k in ('apply_cloud_fogging',):
        try:
            m.set_editor_property(k, True)
        except Exception as e:
            r.setdefault('avisos', []).append('%s: %s' % (k, str(e)[:80]))
    cd = vet(m, 'CorDia', (0.30, 0.55, 1.0, 1.0), -1100, -200)
    cp = vet(m, 'CorPorDoSol', (1.0, 0.45, 0.20, 1.0), -1100, -120)
    it = esc(m, 'Intensidade', 3.0, -1100, -40)
    itn = esc(m, 'IntensidadeNoite', 0.5, -1100, 40)     # 1.0 virava anel neon à noite (2026-12-06)
    itd = esc(m, 'IntensidadeDia', 0.15, -1100, 80)     # de dia o halo aditivo apagava o disco (teste 2026-12-06)
    es = esc(m, 'Escala', 1.06, -1100, 120)
    po = esc(m, 'Potencia', 4.0, -1100, 200)
    noite, vis, brilho, sol = parametros_ceu(m, -1100, 320)
    nws = MEL.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -1100, 700)
    cam = MEL.create_material_expression(m, unreal.MaterialExpressionCameraVectorWS, -1100, 780)
    emi = cus(m, 'Halo atmosférico',
              'float3 n = normalize(Nw);\nfloat3 v = normalize(V);\nfloat3 s = normalize(S.xyz);\n'
              'float d = saturate(dot(n, v));\n'
              'float d0 = sqrt(saturate(1.0 - 1.0 / (Esc * Esc)));\n'
              '// sobe do contorno externo da casca até a borda do planeta e cai para o centro do disco\n'
              'float rim = d < d0 ? pow(saturate(d / max(d0, 1e-3)), 2.0)\n'
              '                   : pow(saturate(1.0 - (d - d0) / max(1.0 - d0, 1e-3)), Pot);\n'
              'float ls = dot(n, s);\n'
              '// só o lado iluminado espalha luz; o lado escuro não tem halo (antes ficava um anel inteiro)\n'
              'float lado = saturate(ls * 0.85 + 0.2);\n'
              'float por = saturate(1.0 - abs(ls) * 3.0);\n'
              'float3 cor = lerp(CD.rgb, CP.rgb, por * 0.6);\n'
              'float k = (1.0 - Noite) * ItD + Noite * Br * ItN;\n'
              'return cor * rim * lado * It * k * Vis;',
              ['Nw', 'V', 'S', 'CD', 'CP', 'It', 'ItN', 'ItD', 'Esc', 'Pot', 'Noite', 'Vis', 'Br'], F3, -500, 200)
    for a, b in ((nws, 'Nw'), (cam, 'V'), (sol, 'S'), (cd, 'CD'), (cp, 'CP'), (it, 'It'), (itn, 'ItN'), (itd, 'ItD'),
                 (es, 'Esc'), (po, 'Pot'), (noite, 'Noite'), (vis, 'Vis'), (brilho, 'Br')):
        liga(a, '', emi, b)
    prop(emi, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    return m


def m_anel():
    m, novo = material('M_EZ_Celeste_Anel')
    if not novo:
        return m
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('two_sided', True)
    for k in ('apply_cloud_fogging',):
        try:
            m.set_editor_property(k, True)
        except Exception as e:
            r.setdefault('avisos', []).append('%s: %s' % (k, str(e)[:80]))
    uv = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1100, -300)
    ca = vet(m, 'CorAnel', (0.80, 0.72, 0.60, 1.0), -1100, -200)
    op = esc(m, 'OpacidadeAnel', 0.75, -1100, -120)
    it = esc(m, 'Intensidade', 1.5, -1100, -40)
    itn = esc(m, 'IntensidadeNoite', 1.0, -1100, 40)
    ri = esc(m, 'RaioInterno', 0.58, -1100, 120)
    noite, vis, brilho, sol = parametros_ceu(m, -1100, 240)
    nws = MEL.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -1100, 600)
    faixas = ('float r = UV.x;\n'
              'float b = saturate(0.55 + 0.22 * sin(r * 90.0) + 0.15 * sin(r * 233.0 + 1.3) + 0.08 * sin(r * 511.0 + 2.1));\n'
              'float lacuna = 1.0 - 0.85 * exp(-pow((r - lerp(RI, 1.0, 0.62)) / 0.012, 2.0));\n'
              'float m = smoothstep(RI, RI + 0.03, r) * (1.0 - smoothstep(0.97, 1.0, r));\n')
    opa = cus(m, 'Opacidade do anel', faixas + 'return b * lacuna * m * Op * Vis;', ['UV', 'RI', 'Op', 'Vis'], F1, -500, 0)
    for a, b in ((uv, 'UV'), (ri, 'RI'), (op, 'Op'), (vis, 'Vis')):
        liga(a, '', opa, b)
    # Sombra do planeta no anel (2026-12-11): o anel está centrado no planeta; UV.x = raio / raio externo e
    # RaioPlaneta = 1 / RingOuter (MI do anel de cada planeta; 0 = sem sombra)
    rp = esc(m, 'RaioPlaneta', 0.0, -1100, 680)
    wp = MEL.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1100, 760)
    op_ws = MEL.create_material_expression(m, unreal.MaterialExpressionObjectPositionWS, -1100, 840)
    rel = MEL.create_material_expression(m, unreal.MaterialExpressionSubtract, -850, 800)
    liga(wp, '', rel, 'A')
    liga(op_ws, '', rel, 'B')
    emi = cus(m, 'Cor do anel',
              'float3 s = normalize(S.xyz);\n'
              'float luz = 0.4 + 0.6 * abs(dot(normalize(Nw), s));\n'
              '// ponto do anel em raios externos; na sombra se o raio até o sol cruza o planeta\n'
              'float3 q = normalize(D) * UV.x;\n'
              'float b = dot(q, s);\n'
              'float perp = sqrt(max(dot(q, q) - b * b, 0.0));\n'
              'float sombra = (Rp > 0.0 && b < 0.0) ? 1.0 - smoothstep(Rp * 0.96, Rp * 1.02, perp) : 0.0;\n'
              'float k = (1.0 - Noite) * It + Noite * Br * ItN;\n'
              'return CA.rgb * luz * k * (1.0 - 0.92 * sombra);',
              ['CA', 'Nw', 'S', 'It', 'ItN', 'Noite', 'Br', 'D', 'UV', 'Rp'], F3, -500, 300)
    for a, b in ((ca, 'CA'), (nws, 'Nw'), (sol, 'S'), (it, 'It'), (itn, 'ItN'), (noite, 'Noite'), (brilho, 'Br'),
                 (rel, 'D'), (uv, 'UV'), (rp, 'Rp')):
        liga(a, '', emi, b)
    prop(emi, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    prop(opa, '', unreal.MaterialProperty.MP_OPACITY)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    return m


def instancia(nome, pai, texturas=None, escalares=None, vetores=None):
    caminho = DEST + '/Materiais/' + nome
    if existe(caminho):
        r['ja_existiam'].append(caminho)
        return EAL.load_asset(caminho)
    mi = AT.create_asset(nome, DEST + '/Materiais', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, pai)
    for k, v in (texturas or {}).items():
        MEL.set_material_instance_texture_parameter_value(mi, k, v)
    for k, v in (escalares or {}).items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vetores or {}).items():
        MEL.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v))
    MEL.update_material_instance(mi)
    EAL.save_loaded_asset(mi, False)
    r['criados'].append(caminho)
    return mi


def fase_base():
    tex = {n: textura(n, t) for n, t in TEX.items()}
    for n in MALHAS:
        malha(n)
    sup, atm, anel = m_superficie(tex), m_atmosfera(), m_anel()
    instancia('MI_EZ_Celeste_Planeta01', sup,
              {'Cor': tex['T_EZ_Planeta01_Albedo'], 'Normal': tex['T_EZ_Planeta01_Normal'], 'Nuvens': tex['T_EZ_Planeta01_Nuvens']},
              {'VelocidadeNuvens': 0.0005, 'OpacidadeNuvens': 1.0})
    instancia('MI_EZ_Celeste_Lua01', sup,
              {'Cor': tex['T_EZ_Lua01_Albedo'], 'Normal': tex['T_EZ_Lua01_Normal'], 'Nuvens': tex['T_EZ_Planeta01_Nuvens']},
              {'OpacidadeNuvens': 0.0, 'RugosidadeTerra': 0.92, 'RugosidadeOceano': 0.92, 'IntensidadeNormal': 1.5})
    instancia('MI_EZ_Celeste_Planeta01_Atmosfera', atm, None, {'Escala': 1.06})
    instancia('MI_EZ_Celeste_Anel01', anel)
    for p in (sup, atm, anel):
        r.setdefault('materiais', {})[p.get_name()] = {
            'instrucoes_ps': MEL.get_statistics(p).get_editor_property('num_pixel_shader_instructions')
            if hasattr(MEL, 'get_statistics') else None}


def fase_materiais():
    tex = {n: EAL.load_asset(DEST + '/Texturas/' + n) for n in TEX}
    m_superficie(tex)
    m_atmosfera()
    m_anel()


def corpo(**kw):
    b = unreal.EZCelestialBodyDef()
    for k, v in kw.items():
        b.set_editor_property(k, v)
    return b


def fase_da():
    caminho = DEST + '/DA_EZ_OrbitalConfiguration'
    if existe(caminho):
        r['ja_existiam'].append(caminho)
        return
    f = unreal.DataAssetFactory()
    f.set_editor_property('data_asset_class', unreal.EZOrbitalConfig)
    da = AT.create_asset('DA_EZ_OrbitalConfiguration', DEST, unreal.EZOrbitalConfig, f)
    mat = lambda n: EAL.load_asset(DEST + '/Materiais/' + n)
    # Protótipo (nomes técnicos PROVISÓRIOS): um planeta oceânico grande e uma lua rochosa
    planeta = corpo(id='Planeta01', kind=unreal.EZCelestialKind.OCEAN, semi_major_axis=10.0, eccentricity=0.05,
                    inclination_deg=8.0, ascending_node_deg=0.0, periapsis_deg=0.0, orbit_period_hours=480.0,
                    start_anomaly_deg=0.0, radius_km=18.0, axial_tilt_deg=23.0, rotation_period_hours=30.0,
                    high_detail_mesh=True, surface_material=mat('MI_EZ_Celeste_Planeta01'),
                    atmosphere_material=mat('MI_EZ_Celeste_Planeta01_Atmosfera'), atmosphere_scale=1.06,
                    night_glow=1.0, lights_the_night=True)
    lua = corpo(id='Lua01', kind=unreal.EZCelestialKind.MOON, parent='Planeta01', semi_major_axis=3.0, eccentricity=0.04,
                inclination_deg=12.0, ascending_node_deg=40.0, periapsis_deg=0.0, orbit_period_hours=36.0,
                start_anomaly_deg=120.0, radius_km=3.5, axial_tilt_deg=5.0, rotation_period_hours=36.0,
                surface_material=mat('MI_EZ_Celeste_Lua01'), night_glow=1.0)
    da.set_editor_property('bodies', [planeta, lua])
    da.set_editor_property('sphere_mesh', EAL.load_asset(DEST + '/Malhas/SM_EZ_Celeste_Esfera'))
    da.set_editor_property('sphere_mesh_high', EAL.load_asset(DEST + '/Malhas/SM_EZ_Celeste_EsferaAlta'))
    da.set_editor_property('ring_mesh', EAL.load_asset(DEST + '/Malhas/SM_EZ_Celeste_Anel'))
    da.set_editor_property('night_light_intensity', 0.3)   # o sol do L_Eclipse_Mundo tem 2,7 lx (auditar_ceu.py)
    EAL.save_loaded_asset(da, False)
    r['criados'].append(caminho)


def fase_ator():
    """Põe UM AEZCelestialSystem no nível aberto (L_Eclipse_Mundo), com o DA; não mexe em mais nada do mapa.
    Salva só o pacote do ator (World Partition: ator em arquivo próprio) e o do mapa. PIE precisa estar parado."""
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_game_world():
        raise RuntimeError('PIE rodando: pare antes')
    mundo = ues.get_editor_world()
    r['nivel'] = mundo.get_path_name()
    ceus = list(unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.EZCelestialSystem))
    da = EAL.load_asset(DEST + '/DA_EZ_OrbitalConfiguration')
    if not da:
        raise RuntimeError('DA_EZ_OrbitalConfiguration não existe (rodar a fase da antes)')
    if ceus:
        ceu = ceus[0]
        r['ator'] = 'já existia: ' + ceu.get_actor_label()
    else:
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        ceu = eas.spawn_actor_from_class(unreal.EZCelestialSystem, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
        ceu.set_actor_label('EZ_CeuOrbital')
        r['ator'] = 'criado: EZ_CeuOrbital'
    if ceu.get_editor_property('config') != da:
        ceu.set_editor_property('config', da)
    ceu.rebuild()
    pacotes = [ceu.get_outermost(), mundo.get_outermost()]
    r['salvo'] = unreal.EditorLoadingAndSavingUtils.save_packages(pacotes, True)
    r['pacotes_salvos'] = [str(x.get_name()) for x in pacotes]
    r['descricao'] = ceu.describe_sky().splitlines()[:12]


TEX_ASTROS = {
    'T_EZ_Planeta02_Albedo': 'cor', 'T_EZ_Planeta02_Normal': 'normal',
    'T_EZ_Planeta03_Albedo': 'cor', 'T_EZ_Planeta03_Normal': 'normal', 'T_EZ_Planeta03_Emissivo': 'emissivo',
    'T_EZ_Planeta04_Albedo': 'cor', 'T_EZ_Planeta04_Nuvens': 'cinza',
    'T_EZ_Lua02_Albedo': 'cor', 'T_EZ_Lua02_Normal': 'normal',
}
BRILHO_DIA = 0.3   # realce do lado iluminado de dia (teste no PIE 2026-12-06, clima limpo 13h)


def fase_astros():
    """Os 4 astros novos da referência aprovada em 2026-12-06 (gelo, lava, gasoso roxo, lua dourada), nomes técnicos
    PROVISÓRIOS. Texturas de gerar_texturas_astros.py. Órbitas em faixas de distância que não se cruzam (simulado
    1000 h fora da Unreal: nenhum encontro, elevação mínima 13,8°). Só cria o que falta; o DA ganha só os corpos
    que ainda não tem (backup do .uasset antes)."""
    import shutil
    tx = {n: textura(n, t) for n, t in TEX_ASTROS.items()}
    tx['T_EZ_Planeta01_Normal'] = EAL.load_asset(DEST + '/Texturas/T_EZ_Planeta01_Normal')
    tx['T_EZ_Planeta01_Nuvens'] = EAL.load_asset(DEST + '/Texturas/T_EZ_Planeta01_Nuvens')
    sup = EAL.load_asset(DEST + '/Materiais/M_EZ_Celeste_Superficie')
    atm = EAL.load_asset(DEST + '/Materiais/M_EZ_Celeste_Atmosfera')
    sem_nuvem = {'OpacidadeNuvens': 0.0, 'BrilhoDia': BRILHO_DIA}
    instancia('MI_EZ_Celeste_Planeta02', sup,
              {'Cor': tx['T_EZ_Planeta02_Albedo'], 'Normal': tx['T_EZ_Planeta02_Normal'], 'Nuvens': tx['T_EZ_Planeta01_Nuvens']},
              dict(sem_nuvem, RugosidadeTerra=0.45, IntensidadeNormal=1.2))
    instancia('MI_EZ_Celeste_Planeta03', sup,
              {'Cor': tx['T_EZ_Planeta03_Albedo'], 'Normal': tx['T_EZ_Planeta03_Normal'], 'Nuvens': tx['T_EZ_Planeta01_Nuvens'],
               'Emissivo': tx['T_EZ_Planeta03_Emissivo']},
              dict(sem_nuvem, RugosidadeTerra=0.8, IntensidadeNormal=1.3, BrilhoEmissivo=3.0),
              {'CorEmissiva': (1.0, 0.38, 0.08, 1.0)})
    instancia('MI_EZ_Celeste_Planeta04', sup,
              {'Cor': tx['T_EZ_Planeta04_Albedo'], 'Normal': tx['T_EZ_Planeta01_Normal'], 'Nuvens': tx['T_EZ_Planeta04_Nuvens']},
              {'OpacidadeNuvens': 0.55, 'VelocidadeNuvens': 0.0012, 'IntensidadeNormal': 0.0, 'RugosidadeTerra': 0.9,
               'BrilhoDia': BRILHO_DIA}, {'CorNuvens': (0.86, 0.82, 0.96, 1.0)})
    instancia('MI_EZ_Celeste_Lua02', sup,
              {'Cor': tx['T_EZ_Lua02_Albedo'], 'Normal': tx['T_EZ_Lua02_Normal'], 'Nuvens': tx['T_EZ_Planeta01_Nuvens']},
              dict(sem_nuvem, RugosidadeTerra=0.9, RugosidadeOceano=0.9, IntensidadeNormal=1.5))
    instancia('MI_EZ_Celeste_Planeta02_Atmosfera', atm, None, {'Escala': 1.04, 'Intensidade': 2.0},
              {'CorDia': (0.55, 0.80, 1.0, 1.0)})
    instancia('MI_EZ_Celeste_Planeta03_Atmosfera', atm, None, {'Escala': 1.05, 'Intensidade': 2.0},
              {'CorDia': (1.0, 0.42, 0.12, 1.0), 'CorPorDoSol': (1.0, 0.25, 0.05, 1.0)})
    instancia('MI_EZ_Celeste_Planeta04_Atmosfera', atm, None, {'Escala': 1.04, 'Intensidade': 2.5},
              {'CorDia': (0.62, 0.45, 1.0, 1.0), 'CorPorDoSol': (1.0, 0.50, 0.60, 1.0)})
    # protótipo: o mesmo realce de dia (só o parâmetro novo; o resto da MI fica igual)
    for n in ('MI_EZ_Celeste_Planeta01', 'MI_EZ_Celeste_Lua01'):
        mi = EAL.load_asset(DEST + '/Materiais/' + n)
        if abs(MEL.get_material_instance_scalar_parameter_value(mi, 'BrilhoDia') - BRILHO_DIA) > 1e-4:
            MEL.set_material_instance_scalar_parameter_value(mi, 'BrilhoDia', BRILHO_DIA)
            MEL.update_material_instance(mi)
            EAL.save_loaded_asset(mi, False)
            r.setdefault('mi_atualizadas', []).append(n)

    caminho = DEST + '/DA_EZ_OrbitalConfiguration'
    da = EAL.load_asset(caminho)
    if not da:
        raise RuntimeError('DA_EZ_OrbitalConfiguration não existe (fase da)')
    corpos = list(da.get_editor_property('bodies'))
    ids = {str(b.get_editor_property('id')) for b in corpos}
    mat = lambda n: EAL.load_asset(DEST + '/Materiais/' + n)  # noqa: E731
    novos = [
        corpo(id='Planeta02', kind=unreal.EZCelestialKind.ROCKY, semi_major_axis=78.0, eccentricity=0.02,
              inclination_deg=9.0, ascending_node_deg=70.0, periapsis_deg=0.0, orbit_period_hours=310.0,
              start_anomaly_deg=210.0, radius_km=6.5, axial_tilt_deg=15.0, rotation_period_hours=20.0,
              surface_material=mat('MI_EZ_Celeste_Planeta02'), atmosphere_material=mat('MI_EZ_Celeste_Planeta02_Atmosfera'),
              atmosphere_scale=1.04, night_glow=1.0),
        corpo(id='Planeta03', kind=unreal.EZCelestialKind.ROCKY, semi_major_axis=95.0, eccentricity=0.02,
              inclination_deg=11.0, ascending_node_deg=190.0, periapsis_deg=0.0, orbit_period_hours=640.0,
              start_anomaly_deg=40.0, radius_km=5.5, axial_tilt_deg=10.0, rotation_period_hours=14.0,
              surface_material=mat('MI_EZ_Celeste_Planeta03'), atmosphere_material=mat('MI_EZ_Celeste_Planeta03_Atmosfera'),
              atmosphere_scale=1.05, night_glow=1.0),
        corpo(id='Planeta04', kind=unreal.EZCelestialKind.GAS_GIANT, semi_major_axis=128.0, eccentricity=0.015,
              inclination_deg=5.0, ascending_node_deg=300.0, periapsis_deg=0.0, orbit_period_hours=900.0,
              start_anomaly_deg=310.0, radius_km=10.0, axial_tilt_deg=8.0, rotation_period_hours=10.0,
              high_detail_mesh=True, surface_material=mat('MI_EZ_Celeste_Planeta04'),
              atmosphere_material=mat('MI_EZ_Celeste_Planeta04_Atmosfera'), atmosphere_scale=1.04, night_glow=1.0),
        corpo(id='Lua02', kind=unreal.EZCelestialKind.MOON, parent='Planeta04', semi_major_axis=2.0, eccentricity=0.03,
              inclination_deg=6.0, ascending_node_deg=20.0, periapsis_deg=0.0, orbit_period_hours=52.0,
              start_anomaly_deg=200.0, radius_km=2.0, axial_tilt_deg=4.0, rotation_period_hours=52.0,
              surface_material=mat('MI_EZ_Celeste_Lua02'), night_glow=1.0),
    ]
    faltam = [b for b in novos if str(b.get_editor_property('id')) not in ids]
    r['da_corpos_antes'] = sorted(ids)
    if not faltam:
        r['da'] = 'já tinha os 4'
        return
    arq = RAIZ + 'Content/EclipseZero/Celeste/DA_EZ_OrbitalConfiguration.uasset'
    dest = RAIZ + 'Saved/Backups/celeste_astros/'
    os.makedirs(dest, exist_ok=True)
    shutil.copy2(arq, dest)
    r['da_backup'] = dest + 'DA_EZ_OrbitalConfiguration.uasset'
    da.set_editor_property('bodies', corpos + faltam)
    EAL.save_loaded_asset(da, False)
    r['da_corpos'] = [str(b.get_editor_property('id')) for b in da.get_editor_property('bodies')]


def fase_sol():
    """O sol do nível (AtmosphereSunLightIndex 0) ganha ForwardShadingPriority 1: a luz noturna do AEZCelestialSystem
    (prioridade 0, clamp mínimo 0) deixava o aviso 'duas luzes direcionais competindo' no PIE (2026-12-06).
    Backup do pacote do ator em Saved/Backups/celeste_sol/ antes de salvar. PIE precisa estar parado."""
    import shutil
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_game_world():
        raise RuntimeError('PIE rodando: pare antes')
    mundo = ues.get_editor_world()
    sois = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.DirectionalLight):
        c = a.light_component
        if c.get_editor_property('atmosphere_sun_light') and c.get_editor_property('atmosphere_sun_light_index') == 0:
            sois.append(a)
    if len(sois) != 1:
        raise RuntimeError('esperava 1 sol (índice 0), achei %d' % len(sois))
    sol = sois[0]
    c = sol.light_component
    r['sol'] = {'rotulo': sol.get_actor_label(), 'prioridade_antes': c.get_editor_property('forward_shading_priority')}
    if r['sol']['prioridade_antes'] >= 1:
        r['sol']['nada_a_fazer'] = True
        return
    pkg = sol.get_outermost()
    arq = unreal.Paths.convert_relative_path_to_full(unreal.PackageTools.package_name_to_filename(pkg.get_name()) + '.uasset') \
        if hasattr(unreal, 'PackageTools') else None
    if arq and os.path.exists(arq):
        dest = os.path.join(unreal.Paths.project_saved_dir(), 'Backups', 'celeste_sol')
        os.makedirs(dest, exist_ok=True)
        shutil.copy2(arq, dest)
        r['sol']['backup'] = os.path.join(dest, os.path.basename(arq))
    else:
        raise RuntimeError('não achei o arquivo do ator do sol para backup: %s' % arq)
    c.set_forward_shading_priority(1)
    r['sol']['prioridade'] = c.get_editor_property('forward_shading_priority')
    r['sol']['salvo'] = unreal.EditorLoadingAndSavingUtils.save_packages([pkg], True)
    r['sol']['pacote'] = pkg.get_name()


def srgb_linear(c):
    return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92


# Anel do Planeta01: opção "A - gelo" escolhida pelo usuário em 2026-12-11 (prévia Tools/Celeste/previa_anel.py)
ANEL_P01 = {'interno': 1.4, 'externo': 2.4, 'opacidade': 0.75, 'cor_srgb': (0.82, 0.88, 0.96)}


def fase_anel():
    """Anel de gelo no Planeta01 (o maior do céu) + sombra do planeta no anel e do anel no planeta.
    Backup dos .uasset tocados em Saved/Backups/celeste_anel/. Refaz só o grafo de M_EZ_Celeste_Anel e
    M_EZ_Celeste_Superficie (deste script); cria MI_EZ_Celeste_Planeta01_Anel; ajusta MI_EZ_Celeste_Planeta01 (só os
    parâmetros do anel) e o Planeta01 no DA. Reconstrói o EZ_CeuOrbital do nível aberto sem salvar o mapa."""
    import shutil
    import time
    dest = RAIZ + 'Saved/Backups/celeste_anel/' + time.strftime('%Y%m%d_%H%M%S') + '/'
    os.makedirs(dest, exist_ok=True)
    pasta = RAIZ + 'Content/EclipseZero/Celeste/'
    for rel in ('Materiais/M_EZ_Celeste_Anel.uasset', 'Materiais/M_EZ_Celeste_Superficie.uasset',
                'Materiais/MI_EZ_Celeste_Planeta01.uasset', 'DA_EZ_OrbitalConfiguration.uasset'):
        shutil.copy2(pasta + rel, dest)
    r['backup'] = dest
    tex = {n: EAL.load_asset(DEST + '/Texturas/' + n) for n in TEX}
    sup = m_superficie(tex)
    anel = m_anel()
    a = ANEL_P01
    cor = tuple(srgb_linear(c) for c in a['cor_srgb']) + (1.0,)
    mi_anel = instancia('MI_EZ_Celeste_Planeta01_Anel', anel, None,
                        {'OpacidadeAnel': a['opacidade'], 'RaioPlaneta': 1.0 / a['externo']}, {'CorAnel': cor})
    mi = EAL.load_asset(DEST + '/Materiais/MI_EZ_Celeste_Planeta01')
    for k, v in (('AnelInterno', a['interno']), ('AnelExterno', a['externo']), ('AnelOpacidade', a['opacidade'])):
        MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    MEL.update_material_instance(mi)
    EAL.save_loaded_asset(mi, False)
    da = EAL.load_asset(DEST + '/DA_EZ_OrbitalConfiguration')
    corpos = list(da.get_editor_property('bodies'))
    achou = False
    for b in corpos:
        if str(b.get_editor_property('id')) == 'Planeta01':
            b.set_editor_property('ring_material', mi_anel)
            b.set_editor_property('ring_inner', a['interno'])
            b.set_editor_property('ring_outer', a['externo'])
            achou = True
    if not achou:
        raise RuntimeError('Planeta01 não está no DA')
    da.set_editor_property('bodies', corpos)
    EAL.save_loaded_asset(da, False)
    r['da_aneis'] = {str(b.get_editor_property('id')): str(b.get_editor_property('ring_material').get_name())
                     for b in da.get_editor_property('bodies') if b.get_editor_property('ring_material')}
    mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for ceu in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.EZCelestialSystem):
        ceu.rebuild()
        r['ceu_reconstruido'] = ceu.get_actor_label()
    r['superficie'] = sup.get_path_name()


try:
    {'base': fase_base, 'materiais': fase_materiais, 'da': fase_da, 'ator': fase_ator, 'sol': fase_sol, 'astros': fase_astros,
     'anel': fase_anel}[MODO]()
    r['ok'] = True
except Exception as e:
    r['ok'] = False
    r['erro'] = str(e)[:400]
print('EZ_CELESTE ' + json.dumps(r, ensure_ascii=False))
