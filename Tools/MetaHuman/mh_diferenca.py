"""Diferença entre a cabeça Base e uma variação exportada (mesma topologia): deslocamento máximo e onde ele ocorre.
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_diferenca.py <personagem> <traço>"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
nome, traco = sys.argv[1], sys.argv[2]
R = '/Game/EclipseZero/Characters/MetaHumans/Presets/Geo/%s/' % nome


def posicoes(caminho):
    dm = unreal.DynamicMesh()
    req = unreal.GeometryScriptMeshReadLOD()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(EAL.load_asset(caminho), dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), req)
    lst = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, False)
    if isinstance(lst, tuple):
        lst = next(x for x in lst if hasattr(x, 'list') or isinstance(x, unreal.GeometryScriptVectorList))
    n = unreal.GeometryScript_List.get_vector_list_length(lst)
    return [(v.x, v.y, v.z) for v in (unreal.GeometryScript_List.get_vector_list_item(lst, i) for i in range(n))] if False else         [(v.x, v.y, v.z) for v in unreal.GeometryScript_List.convert_vector_list_to_array(lst)]


a, b = posicoes(R + 'Base/%s_Head' % nome), posicoes(R + '%s/%s_%s_Head' % (traco, nome, traco))   # a cópia esculpida dá o nome
r = {'traco': traco, 'vertices': [len(a), len(b)]}
if len(a) == len(b):
    ds = [((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2) ** 0.5 for p, q in zip(a, b)]
    i = max(range(len(ds)), key=lambda k: ds[k])
    movidos = [k for k, d in enumerate(ds) if d > 0.05]
    r.update({'max_cm': round(ds[i], 3), 'onde': [round(c, 1) for c in a[i]], 'movidos_>0.5mm': len(movidos)})
    if movidos:
        zs = [a[k][2] for k in movidos]
        r['faixa_z'] = [round(min(zs), 1), round(max(zs), 1)]
print('MH_DIF ' + json.dumps(r))
