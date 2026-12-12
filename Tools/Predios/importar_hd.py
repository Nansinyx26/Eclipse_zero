"""Importa a versão HD (fonte inteira, sem redução) de estruturas do jogo web como malhas NOVAS, com Nanite
(refinamento AAA P3/P4). Roda no editor com o PIE PARADO:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Predios/importar_hd.py <id> [<id> ...]
Entrada: SourceArt/Estruturas_HD/<id>.glb (gerado por Tools/Blender/estruturas_hd.py: mesmo espaço da reduzida).
Saída:   /Game/EclipseZero/Buildings/Estruturas_HD/<id>/SM_<id>_HD (+ materiais/texturas do GLB na mesma pasta).
Não toca na malha reduzida (/Game/EclipseZero/Buildings/Estruturas/<id>/SM_<id>) nem nos atores do mundo; se a HD já
existe, não reimporta. Compara a caixa da HD com a da reduzida (para trocar a malha nos atores sem reposicionar).
Imprime HD_IMPORT {json}.
"""
import json
import os
import sys

import unreal

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
GLTF_EZ = '/Game/EclipseZero/Clima/M_GLTF_EZ'
GLTF_PLUGIN = '/InterchangeAssets/gltf/Substrate/M_GLTF'
r = {'erros': [], 'pecas': {}}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('HD_IMPORT ' + json.dumps({'erros': ['PIE rodando: pare o Play antes de importar']}))
    raise SystemExit


def caixa(sm):
    b = sm.get_bounding_box()
    return [[round(b.min.x, 1), round(b.min.y, 1), round(b.min.z, 1)], [round(b.max.x, 1), round(b.max.y, 1), round(b.max.z, 1)]]


def materiais(sm):
    out = []
    for s in sm.get_editor_property('static_materials'):
        mi = s.get_editor_property('material_interface')
        if not mi:
            out.append([str(s.get_editor_property('material_slot_name')), None])
            continue
        tex = {}
        if isinstance(mi, unreal.MaterialInstance):
            for n in MEL.get_texture_parameter_names(mi):
                t = MEL.get_material_instance_texture_parameter_value(mi, n)
                if t:
                    tex[str(n)] = [t.get_path_name().split('.')[0], t.blueprint_get_size_x(),
                                   t.get_editor_property('max_texture_size')]
        base = mi.get_base_material()
        out.append([str(s.get_editor_property('material_slot_name')), mi.get_path_name().split('.')[0],
                    base.get_path_name().split('.')[0] if base else None, tex])
    return out


for eid in sys.argv[1:]:
    pasta = '/Game/EclipseZero/Buildings/Estruturas_HD/' + eid
    final = pasta + '/SM_' + eid + '_HD'
    glb = RAIZ + 'SourceArt/Estruturas_HD/' + eid + '.glb'
    p = {'glb': glb}
    if not EAL.does_asset_exist(final):
        if not os.path.exists(glb):
            r['erros'].append('sem GLB: ' + glb)
            continue
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', glb)
        t.set_editor_property('destination_path', pasta)
        t.set_editor_property('automated', True)
        t.set_editor_property('replace_existing', False)
        t.set_editor_property('save', True)
        AT.import_asset_tasks([t])
        for c in EAL.list_assets(pasta, recursive=True):
            if isinstance(EAL.load_asset(c), unreal.StaticMesh):
                EAL.rename_asset(c, final)
                break
        p['importou'] = True
    sm = EAL.load_asset(final) if EAL.does_asset_exist(final) else None
    if not sm:
        r['erros'].append('importação sem StaticMesh: ' + eid)
        continue
    ns = sm.get_editor_property('nanite_settings')
    if not ns.get_editor_property('enabled'):
        ns.set_editor_property('enabled', True)
        ns.set_editor_property('keep_percent_triangles', 1.0)   # todos os triângulos da fonte
        sm.set_editor_property('nanite_settings', ns)
        p['nanite_ligado_agora'] = True
    # como as reduzidas (Tools/Clima/clima_cidade.py reparentar): MIs filhas do M_GLTF do plugin passam a ter o
    # M_GLTF_EZ (cópia com o clima: molha, empoça, neva) como pai
    ez = EAL.load_asset(GLTF_EZ)
    for s in sm.get_editor_property('static_materials'):
        mi = s.get_editor_property('material_interface')
        pai = mi.get_editor_property('parent') if isinstance(mi, unreal.MaterialInstanceConstant) else None
        if ez and pai and pai.get_path_name().split('.')[0] == GLTF_PLUGIN:
            MEL.set_material_instance_parent(mi, ez)
            EAL.save_loaded_asset(mi, False)
            p.setdefault('reparentadas', []).append(mi.get_name())
    p['salvo'] = EAL.save_loaded_asset(sm, False)
    p['hd'] = {'malha': final, 'caixa_cm': caixa(sm), 'tri_lod0_fallback': sm.get_num_triangles(0),
               'nanite': sm.get_editor_property('nanite_settings').get_editor_property('enabled'),
               'materiais': materiais(sm)}
    red = '/Game/EclipseZero/Buildings/Estruturas/%s/SM_%s' % (eid, eid)
    rm = EAL.load_asset(red) if EAL.does_asset_exist(red) else None
    if rm:
        p['reduzida'] = {'malha': red, 'caixa_cm': caixa(rm), 'tri': rm.get_num_triangles(0), 'materiais': materiais(rm)}
        a, b = p['hd']['caixa_cm'], p['reduzida']['caixa_cm']
        p['dif_caixa_cm'] = [[round(a[i][k] - b[i][k], 1) for k in range(3)] for i in range(2)]
    r['pecas'][eid] = p
print('HD_IMPORT ' + json.dumps(r, ensure_ascii=False))
