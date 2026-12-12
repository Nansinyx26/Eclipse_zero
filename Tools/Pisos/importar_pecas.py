"""Importa as PEÇAS modulares (Data/Pisos/Pecas/<peca>/SM_<Nome>.glb, Tools/Blender/gerar_pecas.py) na Unreal
(editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Pisos/importar_pecas.py [pecas...]
-> /Game/EclipseZero/Environment/Ground/ModularMeshes/Pecas/<Nome>/ (o Interchange cria StaticMeshes/, Materials/,
Textures/). Nanite ligado. Colisão: degraus = a própria malha (complexa como simples: o personagem sobe degrau por
degrau); o resto = caixa simples. As instâncias de material (filhas do M_GLTF do plugin) passam a filhas do
/Game/EclipseZero/Clima/M_GLTF_EZ (molham, empoçam em cima, neve) — o M_GLTF original não muda.
Imprime IMPORT_PECAS {json}."""
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
DEST = '/Game/EclipseZero/Environment/Ground/ModularMeshes/Pecas'
GLTF = '/InterchangeAssets/gltf/Substrate/M_GLTF'
GLTF_EZ = '/Game/EclipseZero/Clima/M_GLTF_EZ'
base = RAIZ + 'Data/Pisos/Pecas/'
pecas = sys.argv[1:] or sorted(d for d in os.listdir(base) if os.path.exists(base + d + '/info.json'))
r = {'pecas': {}, 'erros': []}
for p in pecas:
    info = json.load(open(base + p + '/info.json', encoding='utf-8'))
    N = info['nome']
    destino = DEST + '/' + N
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', info['glb'].replace('\\', '/'))
    t.set_editor_property('destination_path', destino)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False)
    AT.import_asset_tasks([t])
    sm, mis = None, []
    for a in EAL.list_assets(destino, recursive=True):
        o = EAL.load_asset(a)
        if isinstance(o, unreal.StaticMesh):
            sm = o
        elif isinstance(o, unreal.MaterialInstanceConstant):
            mis.append(o)
    if not sm:
        r['erros'].append('sem malha: ' + p)
        continue
    # escadas SEM Nanite: com Nanite a colisão complexa sai da malha de reserva (simplificada) e os degraus viravam um
    # bloco (o herói ficava no topo, 50 cm, no meio da escada). As outras peças ficam com Nanite.
    ns = sm.get_editor_property('nanite_settings')
    ns.set_editor_property('enabled', not p.startswith('degraus'))
    sm.set_editor_property('nanite_settings', ns)
    unreal.EditorStaticMeshLibrary.remove_collisions(sm)
    bs = sm.get_editor_property('body_setup')
    if p.startswith('degraus'):
        bs.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        col = 'complexa'
    else:
        unreal.EditorStaticMeshLibrary.add_simple_collisions(sm, unreal.ScriptingCollisionShapeType.BOX)
        col = 'caixa'
    EAL.save_loaded_asset(sm, False)
    n_rep = 0
    for mi in mis:
        pai = mi.get_editor_property('parent')
        if pai and pai.get_path_name().split('.')[0] == GLTF:
            MEL.set_material_instance_parent(mi, EAL.load_asset(GLTF_EZ))
            n_rep += 1
        EAL.save_loaded_asset(mi, False)
    b = sm.get_bounds()
    r['pecas'][p] = {'malha': sm.get_path_name().split('.')[0], 'materiais': len(mis), 'com_clima': n_rep, 'colisao': col,
                     'cm': [round(b.box_extent.x * 2), round(b.box_extent.y * 2), round(b.box_extent.z * 2)]}
print('IMPORT_PECAS ' + json.dumps(r, ensure_ascii=False))
