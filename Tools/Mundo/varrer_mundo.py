"""VARREDURA do mundo (SOMENTE LEITURA): cada ator × terreno, antes de qualquer correção
(Docs/prompts/TERRENO_VEGETACAO_ESTRUTURAS.md; recomendação do usuário: varrer antes de mexer).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/varrer_mundo.py [mapa=8k]
Para cada ator com malha:
- altura do TERRENO (traço só contra o colisor do Landscape) em 5 pontos da pegada (centro + 4 a 35% da meia-largura);
- APOIO: primeiro acerto abaixo da base ignorando o próprio ator (pode ser outra estrutura, ex.: a praça);
- base = fundo das caixas de limite das malhas.
Classes:
- flutuando: base acima do apoio (> 25 cm);
- apoio_parcial: encosta, base acima do terreno mais baixo da pegada (> 40 cm);
- enterrado: base abaixo do terreno; enterra mais de 20% da altura;
- subterraneo: Metrópole e interiores, de propósito;
- ok.
Também: árvores por malha (origem Web × pacote Fab), espalhadores de vegetação (EZVegetationScatter: espécies,
instâncias e amostra de instâncias flutuando), foliage da engine, material do Landscape e se ele tem grama
(LandscapeGrassType). Saída: Saved/auditoria_mundo/varredura[_8k].json (todos os atores: registro para backup) e um
resumo VARREDURA {json}."""
import collections
import json
import math
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V = unreal.Vector
mapa8k = 'mapa=8k' in sys.argv[1:]
MAPA = '/Game/EclipseZero/Maps/L_Eclipse_Mundo_8k' if mapa8k else '/Game/EclipseZero/Maps/L_Eclipse_Mundo'
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0] != MAPA:
    unreal.EditorLoadingAndSavingUtils.load_map(MAPA)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
unreal.WorldPartitionBlueprintLibrary.load_actors([d.get_editor_property('guid') for d in descs])
todos = ATORES.get_all_level_actors()
res = {'mapa': MAPA.split('/')[-1], 'atores': len(todos), 'erros': []}

# ---------------------------------------------------------------- terreno: componentes de colisão do Landscape
lands = [a for a in todos if isinstance(a, unreal.LandscapeProxy)]
cols = []
for L in lands:
    for c in L.get_components_by_class(unreal.LandscapeHeightfieldCollisionComponent):
        cols.append(c)
cb = []
for c in cols:
    try:
        org, ext, _ = unreal.SystemLibrary.get_component_bounds(c)
        cb.append((org.x - ext.x, org.y - ext.y, org.x + ext.x, org.y + ext.y, c))
    except Exception as e:
        res['erros'].append('bounds landscape: %s' % e)
res['landscape'] = {'proxies': len(lands), 'componentes_colisao': len(cb)}


def terreno(x, y):
    for x0, y0, x1, y1, c in cb:
        if x0 <= x <= x1 and y0 <= y <= y1:
            # a 5.8 devolve (local, normal, osso, HitResult) sem o bool: acerto = HitResult com bloqueio
            out = c.line_trace_component(V(x, y, 200000.0), V(x, y, -200000.0), True, False, False)
            hr = out[3].to_tuple() if len(out) > 3 else None
            if hr and hr[0]:
                return out[0].z
            if abs(out[0].z) > 1e-3 or abs(out[0].x) > 1e-3:
                return out[0].z
    return None


HLODS = [a for a in todos if 'HLOD' in type(a).__name__ or a.get_actor_label().startswith('HLOD')]


def apoio(x, y, z, ignorar):
    hit = unreal.SystemLibrary.line_trace_single(w, V(x, y, z), V(x, y, z - 3000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True,
                                                 [ignorar] + HLODS, unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return None, None
    t = hit.to_tuple()
    if not t[0]:
        return None, None
    return t[4].z, (t[9].get_actor_label() if t[9] else '?')


# ---------------------------------------------------------------- material e grama do Landscape
mat = None
try:
    mat = lands[0].get_editor_property('landscape_material') if lands else None
except Exception as e:
    res['erros'].append('landscape_material: %s' % e)
info_mat = {'material': mat.get_path_name() if mat else None, 'grama_no_material': False, 'tipos_grama': []}
if mat:
    base = mat
    while isinstance(base, unreal.MaterialInstance):
        base = base.get_editor_property('parent')
    try:
        for e in unreal.MaterialEditingLibrary.get_material_expressions(base) if isinstance(base, unreal.Material) else []:
            if 'GrassOutput' in type(e).__name__:
                info_mat['grama_no_material'] = True
                for g in e.get_editor_property('grass_types'):
                    gt = g.get_editor_property('grass_type')
                    info_mat['tipos_grama'].append(gt.get_path_name() if gt else None)
    except Exception as e:
        res['erros'].append('grama material: %s' % e)
sem_mat = [L.get_actor_label() for L in lands if not L.get_editor_property('landscape_material')]
info_mat['proxies_sem_material'] = len(sem_mat)
res['material_terreno'] = info_mat


# ---------------------------------------------------------------- atores
def malhas(a):
    out = []
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        sm = c.get_editor_property('static_mesh')
        if sm and c.is_visible():
            out.append(sm.get_path_name().split('.')[0])
    return out


def regiao(label):
    l = label.lower()
    for p, r_ in (('aurora', 'aurora'), ('piso_aurora', 'aurora'), ('velmora', 'velmora'), ('metro', 'metropole'), ('metropole', 'metropole'),
                  ('pecasmetro', 'metropole'), ('piso_metro', 'metropole')):
        if l.startswith(p):
            return r_
    if l.split('_')[0] in ('mercado', 'portoes', 'coracao', 'praca', 'avenida', 'galerias', 'laboratorio', 'vigia', 'fendas'):
        return 'carmesin'
    return 'outros'


def eh_arvore(label, paths):
    t = (label + ' ' + ' '.join(paths)).lower()
    return any(k in t for k in ('arvore', 'tree', 'pinheiro', 'pine', 'oak', 'alder', 'hazel', 'cypress', 'salgueiro', 'palmeira', 'figueira'))


registro = []
classes = collections.Counter()
por_regiao = collections.defaultdict(collections.Counter)
arvores = collections.Counter()
problemas = collections.defaultdict(list)
espalhadores = []
for a in todos:
    tipo = type(a).__name__
    if isinstance(a, (unreal.LandscapeProxy, unreal.Light, unreal.Volume)) or tipo in ('WorldPartitionHLOD', 'Info', 'SkyAtmosphere', 'ExponentialHeightFog'):
        continue
    label = a.get_actor_label()
    if tipo == 'EZVegetationScatter':
        espalhadores.append(a)
        continue
    ps = malhas(a)
    if not ps and not isinstance(a, unreal.Character):
        continue
    try:
        o, e = a.get_actor_bounds(False)
    except Exception:
        continue
    if e.x <= 0 and e.y <= 0:
        continue
    base = o.z - e.z
    altura = 2 * e.z
    reg = regiao(label)
    pts = [(o.x, o.y)] + [(o.x + sx * e.x * 0.35, o.y + sy * e.y * 0.35) for sx in (-1, 1) for sy in (-1, 1)]
    hs = [h for h in (terreno(x, y) for x, y in pts) if h is not None]
    sup_z, sup_ator = apoio(o.x, o.y, base + 30.0, a)
    item = {'ator': label, 'classe': tipo, 'regiao': reg, 'loc_cm': [round(o.x), round(o.y), round(base)], 'tam_cm': [round(2 * e.x), round(2 * e.y), round(altura)],
            'malha': ps[0] if ps else None, 'escala': [round(v, 3) for v in (a.get_actor_scale3d().x, a.get_actor_scale3d().y, a.get_actor_scale3d().z)]}
    cl = 'ok'
    if hs:
        hmin, hmax, hmed = min(hs), max(hs), sorted(hs)[len(hs) // 2]
        item.update({'terreno_cm': [round(hmin), round(hmed), round(hmax)]})
        gap_sup = (base - sup_z) if sup_z is not None else None
        item['apoio'] = [round(sup_z) if sup_z is not None else None, sup_ator]
        if base < hmin - 1000:
            cl = 'subterraneo'
        elif gap_sup is not None and gap_sup > 25 and base > hmax + 25:
            cl = 'flutuando'
            item['vao_cm'] = round(min(gap_sup, base - hmax))
        elif base > hmin + 40 and (sup_ator is None or sup_ator.startswith('Landscape') or gap_sup is None or gap_sup > 25):
            cl = 'apoio_parcial'
            item['vao_cm'] = round(base - hmin)
        elif altura > 50 and (hmed - base) > max(40.0, 0.2 * altura):
            cl = 'enterrado'
            item['enterrado_cm'] = round(hmed - base)
    else:
        cl = 'sem_terreno'
    item['classe_apoio'] = cl
    # assinatura do erro de colocação: Z do ator = altura da malha (pivô na base, chão antigo em 0)
    loc = a.get_actor_location()
    item['z_igual_altura'] = bool(altura > 100 and abs(loc.z - altura) < 0.02 * altura + 5)
    classes[cl] += 1
    por_regiao[reg][cl] += 1
    if eh_arvore(label, ps):
        arvores[(ps[0] if ps else tipo)] += 1
    if cl in ('flutuando', 'apoio_parcial', 'enterrado'):
        problemas[reg].append(item)
    registro.append(item)

# ---------------------------------------------------------------- espalhadores (vegetação instanciada)
info_esp = []
for s in espalhadores:
    o, e = s.get_actor_bounds(False)
    d = {'ator': s.get_actor_label(), 'centro_m': [round(o.x / 100), round(o.y / 100)], 'lado_m': [round(2 * e.x / 100), round(2 * e.y / 100)], 'especies': {}}
    amostra, fl = 0, 0
    for c in s.get_components_by_class(unreal.InstancedStaticMeshComponent) + s.get_components_by_class(unreal.InstancedSkinnedMeshComponent):
        try:
            n = c.get_instance_count()
        except Exception:
            n = -1
        m = None
        for prop in ('static_mesh', 'skinned_asset'):
            try:
                m = c.get_editor_property(prop)
                break
            except Exception:
                pass
        nome = m.get_path_name().split('.')[0] if m else type(c).__name__
        d['especies'][nome] = d['especies'].get(nome, 0) + n
        if isinstance(c, unreal.InstancedStaticMeshComponent) and n > 0:
            passo = max(1, n // 40)
            for i in range(0, n, passo):
                t = c.get_instance_transform(i, True)
                h = terreno(t.translation.x, t.translation.y)
                if h is not None:
                    amostra += 1
                    if t.translation.z > h + 40:
                        fl += 1
    d['amostra_instancias'] = amostra
    d['instancias_flutuando'] = fl
    info_esp.append(d)
res['espalhadores'] = info_esp
fol = [a for a in todos if 'InstancedFoliageActor' in type(a).__name__]
res['foliage_engine'] = {'atores': len(fol), 'instancias': sum(sum(c.get_instance_count() for c in f.get_components_by_class(unreal.InstancedStaticMeshComponent)) for f in fol)}
res['classes_apoio'] = dict(classes)
res['por_regiao'] = {k: dict(v) for k, v in por_regiao.items()}
res['arvores_por_malha'] = dict(arvores.most_common(40))
res['problemas_por_regiao'] = {k: len(v) for k, v in problemas.items()}
res['z_igual_altura'] = collections.Counter(i['regiao'] for i in registro if i.get('z_igual_altura'))
res['flutuando_com_assinatura'] = sum(1 for i in registro if i.get('z_igual_altura') and i['classe_apoio'] == 'flutuando')
res['piores'] = {k: sorted(v, key=lambda i: -(i.get('vao_cm') or i.get('enterrado_cm') or 0))[:12] for k, v in problemas.items()}
os.makedirs(RAIZ + 'Saved/auditoria_mundo', exist_ok=True)
saida = RAIZ + 'Saved/auditoria_mundo/varredura%s.json' % ('_8k' if mapa8k else '')
json.dump({'resumo': res, 'registro': registro, 'problemas': problemas}, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
res['arquivo'] = saida
resumo = {k: v for k, v in res.items() if k != 'piores'}
print('VARREDURA ' + json.dumps(resumo, ensure_ascii=False))
