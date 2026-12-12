"""Analisa (só leitura) o Advanced Landscape Auto Material e o material atual do terreno do jogo.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Fab/analisar_auto_material.py
Imprime ANALISE_AUTO {json}: estado do editor (PIE, mapa), paisagens e materiais em uso, e para cada material:
número de nós, classes, camadas de paisagem, saída de grama, parâmetros, nós Custom EZ_*, flags de uso.
Não salva nem altera nada.
"""
import json
from collections import Counter

import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
r = {'erros': []}

try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    r['pie'] = bool(les.is_in_play_in_editor())
    mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    r['mapa'] = mundo.get_path_name() if mundo else None
    pais = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.LandscapeProxy):
        m = a.get_editor_property('landscape_material')
        pais.append({'ator': a.get_actor_label(), 'classe': a.get_class().get_name(),
                     'material': m.get_path_name() if m else None})
    r['paisagens'] = pais[:8]
    r['paisagens_total'] = len(pais)
except Exception as ex:  # noqa: BLE001
    r['erros'].append('estado: %s' % ex)


def base(mat):
    m = mat
    while isinstance(m, unreal.MaterialInstance):
        m = m.get_editor_property('parent')
    return m


def analisar(caminho):
    o = {'caminho': caminho}
    mat = unreal.load_asset(caminho)
    if not mat:
        o['erro'] = 'não carregou'
        return o
    o['classe'] = mat.get_class().get_name()
    if isinstance(mat, unreal.MaterialInstance):
        o['pai'] = mat.get_editor_property('parent').get_path_name()
        o['escalares'] = {str(p.parameter_info.name): round(p.parameter_value, 4)
                          for p in mat.get_editor_property('scalar_parameter_values')}
        o['vetores'] = {str(p.parameter_info.name): [round(p.parameter_value.r, 3), round(p.parameter_value.g, 3),
                                                     round(p.parameter_value.b, 3)]
                        for p in mat.get_editor_property('vector_parameter_values')}
        o['texturas'] = {str(p.parameter_info.name): (p.parameter_value.get_path_name() if p.parameter_value else None)
                         for p in mat.get_editor_property('texture_parameter_values')}
        return o
    nos = MEL.get_material_expressions(mat)
    o['nos'] = len(nos)
    o['classes'] = dict(Counter(e.get_class().get_name().replace('MaterialExpression', '') for e in nos).most_common(25))
    camadas, grama, custom, funcs = set(), [], [], Counter()
    for e in nos:
        if isinstance(e, unreal.MaterialExpressionLandscapeLayerBlend):
            for l in e.get_editor_property('layers'):
                camadas.add('blend:' + str(l.get_editor_property('layer_name')))
        for cls in ('MaterialExpressionLandscapeLayerSample', 'MaterialExpressionLandscapeLayerWeight',
                    'MaterialExpressionLandscapeLayerSwitch'):
            if e.get_class().get_name() == cls:
                camadas.add(cls.replace('MaterialExpressionLandscape', '') + ':' + str(e.get_editor_property('parameter_name')))
        if isinstance(e, unreal.MaterialExpressionLandscapeGrassOutput):
            tipos = []
            for g in e.get_editor_property('grass_types'):
                gt = g.get_editor_property('grass_type')
                tipos.append([str(g.get_editor_property('name')), gt.get_path_name() if gt else None])
            grama.append(tipos)
        if isinstance(e, unreal.MaterialExpressionCustom):
            custom.append(str(e.get_editor_property('description')))
        if isinstance(e, unreal.MaterialExpressionMaterialFunctionCall):
            f = e.get_editor_property('material_function')
            if f:
                funcs[f.get_path_name().split('.')[-1]] += 1
    o['camadas'] = sorted(camadas)
    o['grama'] = grama
    o['custom'] = custom[:30]
    o['funcoes'] = dict(funcs.most_common(30))
    for nome, fn in (('escalares', MEL.get_scalar_parameter_names), ('vetores', MEL.get_vector_parameter_names),
                     ('texturas', MEL.get_texture_parameter_names), ('switches', MEL.get_static_switch_parameter_names)):
        try:
            o[nome] = [str(x) for x in fn(mat)]
        except Exception as ex:  # noqa: BLE001
            o[nome] = 'erro %s' % ex
    for p in ('use_material_attributes', 'blend_mode', 'shading_model', 'used_with_virtual_heightfield_mesh',
              'two_sided'):
        try:
            o[p] = str(mat.get_editor_property(p))
        except Exception:  # noqa: BLE001
            pass
    try:
        o['texturas_usadas'] = len(MEL.get_used_textures(mat))
    except Exception:  # noqa: BLE001
        pass
    return o


ALVOS = [
    '/Game/Advanced_Auto_Material/Landscape_Materials_Masters/MM_Adv_MM_Landscape_30',
    '/Game/Advanced_Auto_Material/Landscape_Material_Instances/MI_Adv_MM_Landscape_28_Island_MultiGrass',
    '/Game/Advanced_Auto_Material/Landscape_Material_Instances/MI_Adv_MM_Landscape_25_Mountain_Snow_adv',
    '/Game/Advanced_Auto_Material/Landscape_Material_Instances/MI_Adv_MM_Landscape_28_Desert_Tutorial',
]
for p in r.get('paisagens', []):
    if p['material'] and p['material'].split('.')[0] not in ALVOS:
        ALVOS.append(p['material'].split('.')[0])
        mm = base(EAL.load_asset(p['material'].split('.')[0]))
        if mm and mm.get_path_name().split('.')[0] not in ALVOS:
            ALVOS.append(mm.get_path_name().split('.')[0])
r['materiais'] = [analisar(a) for a in ALVOS]
print('ANALISE_AUTO ' + json.dumps(r, ensure_ascii=False))
