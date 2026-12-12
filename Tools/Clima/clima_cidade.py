"""Liga o clima (MPC_Weather) às superfícies das CIDADES e do chão do mapa de 2 km (DOCUMENTACAO_SISTEMA_CLIMATICO_E_CEU.md, F1):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Clima/clima_cidade.py <alvo> [desfazer]
Alvos:
  ezcor       M_EZCor (caixas dos distritos da Aurora, ruas, anéis da praça, salas dos interiores)
  floresta    M_Terreno_Floresta (chão do mapa de 2 km)
  gltf        cria/atualiza /Game/EclipseZero/Clima/M_GLTF_EZ = CÓPIA do mestre do plugin Interchange
              (/InterchangeAssets/gltf/Substrate/M_GLTF, que NÃO é tocado) com os nós do clima antes da função MF_GLTFPBR
  reparentar  as MIs (filhas diretas do M_GLTF) usadas pelas malhas COLOCADAS nos mapas L_Eclipse_Mundo e
              L_Eclipse_Mundo_8k passam a ter o M_GLTF_EZ como pai (personagens ficam no original). A lista com os pais
              originais vai para Saved/bak_clima/reparentar_gltf.json; 'reparentar desfazer' volta tudo.
  tudo        ezcor + floresta + gltf + reparentar
Efeitos (nós Custom EZ_Clima_Cor/_Asp/_Nor, mesmo critério do terreno, clima_terreno.py):
  Wetness  -> escurece (×0,6) e dá brilho; paredes molham em faixas que escorrem; faces de baixo (beirais) quase secas
  PuddleAmount -> poças só nas faces planas voltadas para cima (ruído T_Terreno_Alturas a cada 24 m): quase espelho
  SnowAmount   -> neve só por cima (telhados, chão), nada nas paredes
Rodar de novo não duplica; 'desfazer' religa as entradas originais. Backup dos .uasset na 1ª vez em Saved/bak_clima/.
Imprime CLIMA_CIDADE {json}."""
import json
import os
import shutil
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AR = unreal.AssetRegistryHelpers.get_asset_registry()
MP = unreal.MaterialProperty
MPC = '/Game/EclipseZero/Clima/MPC_Weather'
TEX = '/Game/EclipseZero/Mundo/Terreno/Texturas/T_Terreno_Alturas'
GLTF = '/InterchangeAssets/gltf/Substrate/M_GLTF'
GLTF_EZ = '/Game/EclipseZero/Clima/M_GLTF_EZ'
LISTA = RAIZ + 'Saved/bak_clima/reparentar_gltf.json'
MAPAS = ['L_Eclipse_Mundo', 'L_Eclipse_Mundo_8k']
args = sys.argv[1:]
alvo = args[0] if args else 'tudo'
desfazer = 'desfazer' in args
r = {'alvo': alvo, 'desfazer': desfazer, 'erros': []}

MASC = '''
float3 vn = normalize(VN);
float up = vn.z;
float H = Texture2DSample(Tex, TexSampler, WP.xy / 2400.0).r;
float S = Texture2DSample(Tex, TexSampler, float2((WP.x + WP.y) / 350.0, WP.z / 1800.0)).r;
float flat = saturate((up - 0.96) * 30.0);
float neve = saturate(Snow * 1.8 - (1.0 - up) * 5.0 + (H - 0.5) * 0.5) * saturate(up * 3.0 - 1.5) * saturate(Snow * 4.0);
float exposto = saturate(1.0 + up * 0.75);
float parede = lerp(0.45 + 0.5 * S, 1.0, saturate(up * 1.6));
float wet = Wet * exposto * parede * (1.0 - neve);
float pud = saturate((Pud * 0.55 - H) * 7.0) * flat * (1.0 - neve);
'''
CODIGO = {
    'Cor': MASC + '''
float3 c0 = C.rgb;
float3 c = c0 * lerp(1.0, 0.6, wet);
c = lerp(c, c0 * 0.32, pud);
return lerp(c, float3(0.80, 0.83, 0.88) * lerp(0.88, 1.04, H), neve);''',
    'Asp': MASC + '''
float r0 = C.r;
float a = lerp(r0, min(r0, lerp(0.38, 0.2, flat)), wet);
a = lerp(a, 0.05, pud);
return lerp(a, 0.65, neve);''',
    'Nor': MASC + '''
return normalize(lerp(C.rgb, float3(0, 0, 1), max(pud, neve * 0.5)));''',
}
TIPO = {'Cor': unreal.CustomMaterialOutputType.CMOT_FLOAT3, 'Asp': unreal.CustomMaterialOutputType.CMOT_FLOAT1,
        'Nor': unreal.CustomMaterialOutputType.CMOT_FLOAT3}


def backup(caminho):
    arq = RAIZ + 'Content/' + caminho[len('/Game/'):] + '.uasset'
    bak = RAIZ + 'Saved/bak_clima/' + os.path.basename(arq) + '.bak_antes_clima_cidade'
    if os.path.exists(arq) and not os.path.exists(bak):
        os.makedirs(os.path.dirname(bak), exist_ok=True)
        shutil.copy2(arq, bak)


def saida_nome(fn, *a):
    try:
        return str(fn(*a) or '')
    except Exception:
        return ''


def aplicar(mat, destinos):
    """destinos: {'Cor'|'Asp'|'Nor': (pegar_origem() -> (expr, saida), ligar(expr))}. Idempotente."""
    nos = MEL.get_material_expressions(mat)
    antigos = {str(e.get_editor_property('description')): e for e in nos
               if isinstance(e, unreal.MaterialExpressionCustom) and str(e.get_editor_property('description')).startswith('EZ_Clima_')}
    orig = {}
    for k, (pegar, _lig) in destinos.items():
        velho = antigos.get('EZ_Clima_' + k)
        if velho:
            ent = MEL.get_inputs_for_material_expression(mat, velho)[0]
            orig[k] = (ent, saida_nome(MEL.get_input_node_output_name_for_material_expression, velho, 'C'))
        else:
            orig[k] = pegar()
    for e in nos:
        try:
            if str(e.get_editor_property('desc')).startswith('EZ_Clima'):
                MEL.delete_material_expression(mat, e)
        except Exception:
            pass
    for e in antigos.values():
        MEL.delete_material_expression(mat, e)
    feitos = []
    if desfazer:
        for k, (_p, ligar) in destinos.items():
            if orig[k][0]:
                ligar(orig[k][0], orig[k][1])
                feitos.append(k)
    else:
        def no(classe, x, y):
            e = MEL.create_material_expression(mat, classe, x, y)
            e.set_editor_property('desc', 'EZ_Clima')
            return e
        col = EAL.load_asset(MPC)
        par = {}
        for i, n in enumerate(['Wetness', 'PuddleAmount', 'SnowAmount']):
            p = no(unreal.MaterialExpressionCollectionParameter, -900, 1800 + i * 80)
            p.set_editor_property('collection', col)
            p.set_editor_property('parameter_name', n)
            par[n] = p
        vn = no(unreal.MaterialExpressionVertexNormalWS, -900, 2050)
        wp = no(unreal.MaterialExpressionWorldPosition, -900, 2130)
        tex = no(unreal.MaterialExpressionTextureObject, -900, 2210)
        tex.set_editor_property('texture', EAL.load_asset(TEX))
        for j, (k, (_p, ligar)) in enumerate(destinos.items()):
            o, s = orig[k]
            if not o:
                r['erros'].append('%s: %s sem ligação original' % (mat.get_name(), k))
                continue
            c = MEL.create_material_expression(mat, unreal.MaterialExpressionCustom, -500, 1800 + j * 280)
            c.set_editor_property('description', 'EZ_Clima_' + k)
            c.set_editor_property('code', CODIGO[k])
            c.set_editor_property('output_type', TIPO[k])
            ents = []
            for n in ['C', 'VN', 'WP', 'Tex', 'Wet', 'Pud', 'Snow']:
                ci = unreal.CustomInput()
                ci.set_editor_property('input_name', n)
                ents.append(ci)
            c.set_editor_property('inputs', ents)
            ok = MEL.connect_material_expressions(o, s, c, 'C')
            for a_, n_ in ((vn, 'VN'), (wp, 'WP'), (tex, 'Tex'), (par['Wetness'], 'Wet'), (par['PuddleAmount'], 'Pud'), (par['SnowAmount'], 'Snow')):
                ok = MEL.connect_material_expressions(a_, '', c, n_) and ok
            if not ok:
                r['erros'].append('%s: ligação falhou em %s' % (mat.get_name(), k))
            ligar(c, '')
            feitos.append(k)
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat, False)
    return feitos


def por_propriedade(mat, k_prop):
    d = {}
    for k, prop in k_prop.items():
        d[k] = ((lambda p=prop: (MEL.get_material_property_input_node(mat, p),
                                 saida_nome(MEL.get_material_property_input_node_output_name, mat, p))),
                (lambda e, s, p=prop: MEL.connect_material_property(e, s, p)))
    return d


def material_simples(caminho):
    backup(caminho)
    mat = EAL.load_asset(caminho)
    r[caminho.split('/')[-1]] = aplicar(mat, por_propriedade(mat, {'Cor': MP.MP_BASE_COLOR, 'Asp': MP.MP_ROUGHNESS}))


def gltf():
    if not EAL.does_asset_exist(GLTF_EZ):
        EAL.duplicate_asset(GLTF, GLTF_EZ)
        r['copia_criada'] = True
    mat = EAL.load_asset(GLTF_EZ)
    mat.set_editor_property('used_with_instanced_static_meshes', True)
    fc = MEL.get_material_property_input_node(mat, MP.MP_FRONT_MATERIAL)
    nomes = list(MEL.get_material_expression_input_names(fc))
    ents = MEL.get_inputs_for_material_expression(mat, fc)
    alvo_in = {'Cor': 'base_color', 'Asp': 'roughness', 'Nor': 'normal'}
    d = {}
    for k, n in alvo_in.items():
        e = ents[nomes.index(n)]
        d[k] = ((lambda e=e, n=n: (e, saida_nome(MEL.get_input_node_output_name_for_material_expression, fc, n))),
                (lambda ex, s, n=n: MEL.connect_material_expressions(ex, s, fc, n)))
    r['M_GLTF_EZ'] = aplicar(mat, d)


def reparentar():
    if desfazer:
        lista = json.load(open(LISTA, encoding='utf-8')) if os.path.exists(LISTA) else {}
        n = 0
        for mi, pai in lista.items():
            m = EAL.load_asset(mi)
            if m and m.get_editor_property('parent') and m.get_editor_property('parent').get_path_name().split('.')[0] == GLTF_EZ:
                MEL.set_material_instance_parent(m, EAL.load_asset(pai))
                EAL.save_loaded_asset(m, False)
                n += 1
        r['reparentadas_de_volta'] = n
        return
    opt = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True)
    mis, malhas = set(), set()
    for mapa in MAPAS:
        for a in AR.get_assets_by_path('/Game/__ExternalActors__/EclipseZero/Maps/' + mapa, recursive=True):
            for d in AR.get_dependencies(a.package_name, opt) or []:
                for ad in AR.get_assets_by_package_name(d):
                    c = str(ad.asset_class_path.asset_name)
                    if c == 'StaticMesh':
                        malhas.add(str(d))
                    elif c == 'MaterialInstanceConstant':
                        mis.add(str(d))
    for m in malhas:
        for s in EAL.load_asset(m).get_editor_property('static_materials'):
            mi = s.get_editor_property('material_interface')
            if isinstance(mi, unreal.MaterialInstance):
                mis.add(mi.get_path_name().split('.')[0])
    lista = json.load(open(LISTA, encoding='utf-8')) if os.path.exists(LISTA) else {}
    novo = EAL.load_asset(GLTF_EZ)
    n = 0
    for p in sorted(mis):
        m = EAL.load_asset(p)
        pai = m.get_editor_property('parent') if m else None
        if pai and pai.get_path_name().split('.')[0] == GLTF:
            lista[p] = GLTF
            MEL.set_material_instance_parent(m, novo)
            EAL.save_loaded_asset(m, False)
            n += 1
    os.makedirs(os.path.dirname(LISTA), exist_ok=True)
    json.dump(lista, open(LISTA, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    r.update({'malhas_nos_mapas': len(malhas), 'mis_vistas': len(mis), 'reparentadas': n, 'lista': LISTA})


if alvo in ('ezcor', 'tudo'):
    material_simples('/Game/EclipseZero/Materials/M_EZCor')
if alvo in ('floresta', 'tudo'):
    material_simples('/Game/EclipseZero/Materials/M_Terreno_Floresta')
if alvo in ('gltf', 'tudo') and not (desfazer and alvo == 'tudo'):
    gltf()
if alvo in ('reparentar', 'tudo'):
    reparentar()
print('CLIMA_CIDADE ' + json.dumps(r, ensure_ascii=False))
