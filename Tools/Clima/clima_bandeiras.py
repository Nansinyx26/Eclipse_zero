"""BANDEIRAS com vento (DOCUMENTACAO_SISTEMA_CLIMATICO_E_CEU.md, F3), editor com PIE parado:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Clima/clima_bandeiras.py materiais     (mestres + instâncias)
    python -I Tools/UnrealRemote/ez_remote.py Tools/Clima/clima_bandeiras.py aplicar       (mapa L_Eclipse_Mundo)
    python -I Tools/UnrealRemote/ez_remote.py Tools/Clima/clima_bandeiras.py desfazer      (tira dos atores)
materiais: chave estática 'Tecido' (padrão DESLIGADA = material igual ao de antes, sem WPO) no M_EZCor e no M_GLTF_EZ,
  com um nó Custom de tremular (EZ_Vento) lendo WindIntensity da MPC_Weather: o tecido fica preso em cima
  (TecidoAlto) e a ponta de baixo (TecidoBaixo) balança (estandarte solto: para fora do plano; bandeira de parede: ao longo da parede, sem entrar nela), em onda que desce, mais forte e mais
  rápida com o vento (brisa ~6–15 cm, tempestade ~75 cm). Instâncias:
    /Game/EclipseZero/Clima/MI_EZCor_Tecido            caixas-bandeira dos distritos da Aurora (cubo -50..50)
    /Game/EclipseZero/Clima/MI_estandarte_rubro_vento  estandarte do kit do original (tecido 1,33–3,05 m, mastro parado)
aplicar: as caixas-bandeira (88 × 6 × 176 cm, construir_cidade.py) dos blocos aurora_distrito_* ganham bCloth
  (FEZCityBox) e o bloco ganha ClothMaterial; os 2 estandartes de rua (aurora_bairro_estandarte_rubro_*) ganham a
  instância com vento. Os 4 estandartes dos interiores ficam parados (não há vento dentro).
Imprime BANDEIRAS {json}."""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
MPC = '/Game/EclipseZero/Clima/MPC_Weather'
EZCOR = '/Game/EclipseZero/Materials/M_EZCor'
GLTF_EZ = '/Game/EclipseZero/Clima/M_GLTF_EZ'
MI_CAIXA = '/Game/EclipseZero/Clima/MI_EZCor_Tecido'
MI_EST = '/Game/EclipseZero/Clima/MI_estandarte_rubro_vento'
EST_PAI = '/Game/EclipseZero/Buildings/Arquitetura/estandarte_rubro/estandarte_rubro/Materials/estandarte_rubro'
modo = sys.argv[1] if sys.argv[1:] else 'materiais'
r = {'modo': modo, 'erros': []}

CODIGO = '''
float h = saturate((Alto - LP.z) / max(Alto - Baixo, 1.0));
h *= step(Baixo - 1.0, LP.z);
float poste = Poste > 0.0 ? saturate((max(abs(LP.x), abs(LP.y)) - Poste) / 4.0) : 1.0;
float3 dirB = (OB.x < OB.y) ? float3(0, 1, 0) : float3(1, 0, 0);   // bandeira de parede: balança ao longo da parede (não entra nela)
float3 dir = Eixo > 0.5 ? normalize(float3(AY.x, AY.y, 0.0) + 1e-4) : dirB;
float w = saturate(Wind / 5.0);
float fase = dot(WP.xy, float2(0.0021, 0.0017));
float onda = sin(T * (1.6 + 2.4 * w) + fase - h * 2.2) * 0.7 + sin(T * (4.1 + 3.0 * w) + fase * 1.7 - h * 4.0) * 0.3;
float amp = (6.0 + 70.0 * w) * pow(h, 1.4) * poste * (Eixo > 0.5 ? 1.0 : 0.55);
float3 o = dir * (Eixo > 0.5 ? onda + 0.5 * w : onda) * amp;   // solta: empurrada pelo vento; de parede: vai e volta
o.z += abs(onda) * amp * 0.25;
return o;'''


def chave_tecido(caminho, padroes):
    """Cria/atualiza a chave 'Tecido' -> WPO no material (idempotente: apaga os nós EZ_Vento antes)."""
    mat = EAL.load_asset(caminho)
    for e in MEL.get_material_expressions(mat):
        try:
            if str(e.get_editor_property('desc')).startswith('EZ_Vento'):
                MEL.delete_material_expression(mat, e)
        except Exception:
            pass

    def no(classe, x, y):
        e = MEL.create_material_expression(mat, classe, x, y)
        e.set_editor_property('desc', 'EZ_Vento')
        return e
    lp = no(unreal.MaterialExpressionPreSkinnedPosition, -1500, 2700)
    wp = no(unreal.MaterialExpressionWorldPosition, -1500, 2780)
    ob = no(unreal.MaterialExpressionObjectBounds, -1500, 2860)
    eixo_y = no(unreal.MaterialExpressionConstant3Vector, -1700, 2940)
    eixo_y.set_editor_property('constant', unreal.LinearColor(0.0, 1.0, 0.0, 0.0))
    tr = no(unreal.MaterialExpressionTransform, -1500, 2940)
    tr.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL)
    tr.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    MEL.connect_material_expressions(eixo_y, '', tr, '')
    tempo = no(unreal.MaterialExpressionTime, -1500, 3020)
    vento = no(unreal.MaterialExpressionCollectionParameter, -1500, 3100)
    vento.set_editor_property('collection', EAL.load_asset(MPC))
    vento.set_editor_property('parameter_name', 'WindIntensity')
    par = {}
    for i, (n, v) in enumerate(padroes.items()):
        p = no(unreal.MaterialExpressionScalarParameter, -1500, 3180 + i * 80)
        p.set_editor_property('parameter_name', n)
        p.set_editor_property('default_value', v)
        p.set_editor_property('group', 'Tecido')
        par[n] = p
    c = no(unreal.MaterialExpressionCustom, -1100, 2900)
    c.set_editor_property('description', 'EZ_Vento_Tecido')
    c.set_editor_property('code', CODIGO)
    c.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    nomes = ['LP', 'WP', 'OB', 'AY', 'T', 'Wind', 'Baixo', 'Alto', 'Poste', 'Eixo']
    ents = []
    for n in nomes:
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', n)
        ents.append(ci)
    c.set_editor_property('inputs', ents)
    fontes = {'LP': lp, 'WP': wp, 'OB': ob, 'AY': tr, 'T': tempo, 'Wind': vento, 'Baixo': par['TecidoBaixo'],
              'Alto': par['TecidoAlto'], 'Poste': par['TecidoPoste'], 'Eixo': par['TecidoEixo']}
    ok = all(MEL.connect_material_expressions(fontes[n], '', c, n) for n in nomes)
    zero = no(unreal.MaterialExpressionConstant3Vector, -1100, 3150)
    sw = no(unreal.MaterialExpressionStaticSwitchParameter, -800, 2950)
    sw.set_editor_property('parameter_name', 'Tecido')
    sw.set_editor_property('default_value', False)
    sw.set_editor_property('group', 'Tecido')
    ok = MEL.connect_material_expressions(c, '', sw, 'True') and ok
    ok = MEL.connect_material_expressions(zero, '', sw, 'False') and ok
    ok = MEL.connect_material_property(sw, '', unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET) and ok
    if not ok:
        r['erros'].append('ligação falhou em ' + caminho)
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat, False)
    return mat


def instancia(caminho, pai, escalares):
    pasta, nome = caminho.rsplit('/', 1)
    mi = EAL.load_asset(caminho) if EAL.does_asset_exist(caminho) else \
        AT.create_asset(nome, pasta, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, EAL.load_asset(pai))
    MEL.set_material_instance_static_switch_parameter_value(mi, 'Tecido', True)
    for k, v in escalares.items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    MEL.update_material_instance(mi)
    EAL.save_loaded_asset(mi, False)
    return mi


def carregar(prefixos):
    """Carrega no editor (World Partition) os atores cujo rótulo começa com um dos prefixos; devolve os atores."""
    guids = [d.get_editor_property('guid') for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
             if any(str(d.get_editor_property('label')).startswith(p) for p in prefixos)]
    unreal.WorldPartitionBlueprintLibrary.load_actors(guids)
    atores = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    return [a for a in atores if any(a.get_actor_label().startswith(p) for p in prefixos)]


if modo == 'materiais':
    padrao = {'TecidoBaixo': -50.0, 'TecidoAlto': 50.0, 'TecidoPoste': 0.0, 'TecidoEixo': 0.0}
    chave_tecido(EZCOR, padrao)
    chave_tecido(GLTF_EZ, padrao)
    instancia(MI_CAIXA, EZCOR, {})
    instancia(MI_EST, EST_PAI, {'TecidoBaixo': 133.0, 'TecidoAlto': 305.0, 'TecidoPoste': 7.0, 'TecidoEixo': 1.0})
    r['instancias'] = [MI_CAIXA, MI_EST]
else:
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if w.get_name() != 'L_Eclipse_Mundo':
        unreal.EditorLoadingAndSavingUtils.load_map('/Game/EclipseZero/Maps/L_Eclipse_Mundo')
    pano = EAL.load_asset(MI_CAIXA)
    n_caixas = 0
    for bl in carregar(['aurora_distrito_']):
        caixas = list(bl.get_editor_property('boxes'))
        mudou = False
        for b in caixas:
            s = b.get_editor_property('size')
            e_bandeira = abs(s.z - 176.5) < 2 and sorted([round(s.x), round(s.y)]) == [6, 88] and not b.get_editor_property('collision')
            if e_bandeira and b.get_editor_property('cloth') != (modo == 'aplicar'):
                b.set_editor_property('cloth', modo == 'aplicar')
                mudou = True
            n_caixas += 1 if (e_bandeira and modo == 'aplicar') else 0
        if mudou:
            bl.set_editor_property('boxes', caixas)
            bl.set_editor_property('cloth_material', pano if modo == 'aplicar' else None)
            bl.rebuild()
    mi = EAL.load_asset(MI_EST)
    n_est = 0
    for a in carregar(['aurora_bairro_estandarte_rubro_']):
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        # set_editor_property marca o ator como modificado (set_material não marca e o save pulava)
        a.modify()      # marca o pacote do ator (World Partition) para o save gravar; sem isto o PIE carregava o antigo
        smc.modify()
        smc.set_editor_property('override_materials', [mi] if modo == 'aplicar' else [])
        n_est += 1
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    r.update({'caixas_bandeira': n_caixas, 'estandartes_rua': n_est})
print('BANDEIRAS ' + json.dumps(r, ensure_ascii=False))
