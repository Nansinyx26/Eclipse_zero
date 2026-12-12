"""Onde cada malha de construção é usada no L_Eclipse_Mundo e com que escala (auditoria AAA; editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Auditoria/uso_malhas.py
Carrega (World Partition) os atores da Metrópole e de Carmesin que estiverem descarregados. Para cada malha de
/Game/EclipseZero/Buildings: região, quantidade, escala e altura no mundo, e densidade de textura (px por metro) da
maior textura do material. Grava Saved/auditoria_aaa/uso.json e imprime USO {resumo}."""
import collections
import json

import unreal

WPL = unreal.WorldPartitionBlueprintLibrary
ZONAS_CARMESIN = ('mercado', 'portoes', 'praca', 'coracao', 'avenida', 'vigia', 'galerias', 'laboratorio', 'fendas', 'carmesin')
r = {'carregados': 0}
try:
    descs = WPL.get_actor_descs()
    guias = []
    for d in descs:
        b = d.get_editor_property('bounds')
        c = b.get_center() if hasattr(b, 'get_center') else None
        rot = str(d.get_editor_property('label'))
        cx = (b.min.x + b.max.x) / 2 if c is None else c.x
        cy = (b.min.y + b.max.y) / 2 if c is None else c.y
        if (abs(cx + 272900) < 30000 and abs(cy - 120200) < 30000) or rot.split('_')[0] in ZONAS_CARMESIN:
            guias.append(d.get_editor_property('guid'))
    if guias:
        WPL.load_actors(guias)
        r['carregados'] = len(guias)
except Exception as ex:
    r['erro_carga'] = str(ex)[:160]

uso = collections.defaultdict(lambda: {'n': 0, 'regioes': collections.Counter(), 'escala_max': 0.0, 'altura_m_max': 0.0})
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    rot = a.get_actor_label()
    p = a.get_actor_location()
    if abs(p.x + 272900) < 30000 and abs(p.y - 120200) < 30000:
        reg = 'metropole'
    elif rot.split('_')[0] in ZONAS_CARMESIN:
        reg = 'carmesin'
    else:
        reg = rot.split('_')[0]
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m = c.static_mesh
        if not m or '/EclipseZero/Buildings/' not in m.get_path_name():
            continue
        u = uso[m.get_path_name().split('.')[0]]
        n = c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1
        u['n'] += n
        u['regioes'][reg] += n
        s = c.get_world_scale()
        u['escala_max'] = max(u['escala_max'], round(max(s.x, s.y, s.z), 2))
        o, e, _ = unreal.SystemLibrary.get_component_bounds(c)
        u['altura_m_max'] = max(u['altura_m_max'], round(e.z / 50, 1))
saida = {k: {'n': v['n'], 'regioes': dict(v['regioes']), 'escala_max': v['escala_max'], 'altura_m_max': v['altura_m_max']} for k, v in uso.items()}
json.dump({'info': r, 'uso': saida}, open(unreal.Paths.project_saved_dir() + 'auditoria_aaa/uso.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
reg = collections.Counter()
for v in saida.values():
    for k2, n in v['regioes'].items():
        reg[k2] += n
print('USO ' + json.dumps({'info': r, 'malhas_usadas': len(saida), 'por_regiao': reg.most_common(12)}, ensure_ascii=False))
