"""Auditoria técnica das malhas de construção (refinamento visual AAA; editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Auditoria/auditar_malhas.py [/Game/pasta ...]
Padrão: /Game/EclipseZero/Buildings. Para cada StaticMesh: triângulos e vértices do LOD0, vértices/triângulo
(≈ 3 = cada triângulo com vértices próprios = sombreado FACETADO; ≤ 1 = vértices compartilhados = liso), LODs, Nanite,
canais de UV, normais recalculadas na importação, tamanho (m), materiais e texturas (resolução, tipo) ou cor chapada.
Grava Saved/auditoria_aaa/malhas.json e imprime MALHAS {resumo}."""
import json
import os
import sys

import unreal

SAIDA = unreal.Paths.project_saved_dir() + 'auditoria_aaa/'
os.makedirs(SAIDA, exist_ok=True)
PASTAS = sys.argv[1:] or ['/Game/EclipseZero/Buildings']
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
AR = unreal.AssetRegistryHelpers.get_asset_registry()
MEL = unreal.MaterialEditingLibrary


def triangulos(m):
    for f in (lambda: m.get_num_triangles(0), lambda: SMS.get_number_triangles(m, 0) if hasattr(SMS, 'get_number_triangles') else None):
        try:
            v = f()
            if v:
                return int(v)
        except Exception:
            pass
    try:
        _v, tri, _n, _uv, _t = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(m, 0, 0)
        tot = len(tri) // 3
        for s in range(1, m.get_num_sections(0)):
            _v, tri, _n, _uv, _t = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(m, 0, s)
            tot += len(tri) // 3
        return tot
    except Exception:
        return None


def material_info(mi):
    if mi is None:
        return {'nome': None}
    d = {'nome': mi.get_name(), 'classe': mi.get_class().get_name()}
    base = mi
    if isinstance(mi, unreal.MaterialInstance):
        pai = mi.get_editor_property('parent')
        d['pai'] = pai.get_name() if pai else None
        cores = {}
        for p in mi.get_editor_property('vector_parameter_values'):
            c = p.parameter_value
            cores[str(p.parameter_info.name)] = [round(c.r, 2), round(c.g, 2), round(c.b, 2)]
        if cores:
            d['cores'] = cores
        tex = {}
        for p in mi.get_editor_property('texture_parameter_values'):
            t = p.parameter_value
            if t:
                tex[str(p.parameter_info.name)] = [t.get_name(), t.blueprint_get_size_x(), t.blueprint_get_size_y()]
        if tex:
            d['texturas_param'] = tex
    try:
        usadas = MEL.get_used_textures(base)
        d['texturas'] = sorted(set('%s %dx%d' % (t.get_name(), t.blueprint_get_size_x(), t.blueprint_get_size_y()) for t in usadas))
    except Exception as ex:
        d['texturas_erro'] = str(ex)[:80]
    return d


malhas = []
for pasta in PASTAS:
    for ad in AR.get_assets_by_path(pasta, recursive=True):
        if str(ad.asset_class_path.asset_name) != 'StaticMesh':
            continue
        m = unreal.load_asset(str(ad.package_name))
        if not m:
            continue
        tri = triangulos(m)
        verts = SMS.get_number_verts(m, 0)
        b = m.get_bounds()
        ns = m.get_editor_property('nanite_settings')
        bs = None
        try:
            s = SMS.get_lod_build_settings(m, 0)
            bs = {'recalc_normais': s.get_editor_property('recompute_normals'), 'recalc_tangentes': s.get_editor_property('recompute_tangents')}
        except Exception:
            pass
        mats = []
        for i, sm in enumerate(m.get_editor_property('static_materials')):
            mats.append(material_info(sm.get_editor_property('material_interface')))
        malhas.append({'malha': str(ad.package_name), 'tri': tri, 'verts': verts,
                       'v_por_tri': round(verts / tri, 2) if tri else None, 'lods': SMS.get_lod_count(m),
                       'nanite': bool(ns.get_editor_property('enabled')) if ns else None,
                       'uvs': SMS.get_num_uv_channels(m, 0), 'build': bs,
                       'tam_m': [round(b.box_extent.x / 50, 1), round(b.box_extent.y / 50, 1), round(b.box_extent.z / 50, 1)],
                       'materiais': mats})
json.dump(malhas, open(SAIDA + 'malhas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
facetadas = [x for x in malhas if x['v_por_tri'] and x['v_por_tri'] >= 2.2]
sem_tex = [x for x in malhas if all(not mm.get('texturas') and not mm.get('texturas_param') for mm in x['materiais'])]
print('MALHAS ' + json.dumps({'total': len(malhas), 'facetadas_v_por_tri>=2.2': len(facetadas), 'sem_textura': len(sem_tex),
                              'nanite': sum(1 for x in malhas if x['nanite']), 'tri_mediana': sorted(x['tri'] or 0 for x in malhas)[len(malhas) // 2] if malhas else 0}))
