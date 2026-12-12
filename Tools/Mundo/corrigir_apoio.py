"""Corrige estruturas FLUTUANDO e ENTERRADAS no mapa do jogo (L_Eclipse_Mundo), objeto por objeto, pelo terreno real
sob a pegada (Docs/prompts/TERRENO_VEGETACAO_ESTRUTURAS.md, item 4; varredura antes: Tools/Mundo/varrer_mundo.py):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/corrigir_apoio.py simular   (não muda nada)
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/corrigir_apoio.py aplicar   (backup + correção)
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/corrigir_apoio.py desfazer  (volta o último backup)
Origem do problema (varredura 2026-11-29): os objetos foram colocados com Z = altura da própria malha (pivô na base,
chão antigo em 0: erro de caixa de limite desatualizada no script de montagem); depois o relevo mudou. 200 objetos têm
essa assinatura. Abaixar tudo enterraria casas: cada objeto vai para o terreno sob a SUA pegada:
- pequeno (pegada < 3 m) e árvores: base no terreno do centro, afundada 5% da altura (máx. 15 cm);
- grande: base no ponto MAIS BAIXO da pegada − 5 cm (nenhum canto fica no ar). Encosta forte (desnível > 1 m e
  > 15% da altura) entra na lista de ajuste manual.
Se o objeto está sobre outra estrutura que NÃO vai mexer (praça, bloco da cidade, piso), apoia nela.
Fora: Metrópole e interiores (subsolo), portais (EZ_Portais), NPCs, blocos da cidade (EZCityBlock), pisos (Piso_*),
espalhadores de vegetação (corrigidos por instância à parte), peças (PecasMetro).
Backup: Saved/auditoria_mundo/backup_apoio_<data>.json (ator, caminho, local/rotação/escala antes e depois).
Imprime APOIO {json}."""
import datetime
import glob
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V = unreal.Vector
acao = sys.argv[1] if len(sys.argv) > 1 else 'simular'
MAPA = '/Game/EclipseZero/Maps/L_Eclipse_Mundo'
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0] != MAPA:
    unreal.EditorLoadingAndSavingUtils.load_map(MAPA)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
unreal.WorldPartitionBlueprintLibrary.load_actors([d.get_editor_property('guid') for d in descs])
todos = ATORES.get_all_level_actors()
r = {'acao': acao, 'erros': []}
PASTA = RAIZ + 'Saved/auditoria_mundo/'
os.makedirs(PASTA, exist_ok=True)

if acao == 'desfazer':
    arqs = sorted(glob.glob(PASTA + 'backup_apoio_*.json'))
    if not arqs:
        r['erros'].append('sem backup')
    else:
        b = json.load(open(arqs[-1], encoding='utf-8'))
        por_caminho = {a.get_path_name(): a for a in todos}
        n = 0
        for it in b['itens']:
            a = por_caminho.get(it['caminho'])
            if a:
                a.modify()
                a.set_actor_location(V(*it['antes']['loc']), False, False)
                n += 1
        r['restaurados'] = n
        r['backup'] = arqs[-1]
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print('APOIO ' + json.dumps(r, ensure_ascii=False))

else:
    lands = [a for a in todos if isinstance(a, unreal.LandscapeProxy)]
    cb = []
    for L in lands:
        for c in L.get_components_by_class(unreal.LandscapeHeightfieldCollisionComponent):
            o, e, _ = unreal.SystemLibrary.get_component_bounds(c)
            cb.append((o.x - e.x, o.y - e.y, o.x + e.x, o.y + e.y, c))
    HLODS = [a for a in todos if a.get_actor_label().startswith('HLOD') or 'HLOD' in type(a).__name__]


    def terreno(x, y):
        for x0, y0, x1, y1, c in cb:
            if x0 <= x <= x1 and y0 <= y <= y1:
                out = c.line_trace_component(V(x, y, 200000.0), V(x, y, -200000.0), True, False, False)
                hr = out[3].to_tuple()
                if hr[0] or abs(out[0].x) > 1e-3:
                    return out[0].z
        return None


    def regiao(label):
        l = label.lower()
        if l.startswith('aurora'):
            return 'aurora'
        if l.startswith('velmora'):
            return 'velmora'
        if l.split('_')[0] in ('mercado', 'portoes', 'coracao', 'praca', 'avenida', 'galerias', 'laboratorio', 'vigia', 'fendas'):
            return 'carmesin'
        return None


    def visivel_malha(a):
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.get_editor_property('static_mesh') and c.is_visible():
                return c.get_editor_property('static_mesh').get_path_name().split('.')[0]
        return None


    cands = []
    for a in todos:
        if not regiao(a.get_actor_label()):
            continue
        if isinstance(a, (unreal.Character, unreal.EZCityBlock, unreal.EZVegetationScatter, unreal.EZPortal, unreal.LandscapeProxy)):
            continue
        l = a.get_actor_label()
        if l.startswith(('Piso_', 'PecasMetro', 'Portal_')) or 'EZ_Portais' in [str(t) for t in a.tags]:
            continue
        m = visivel_malha(a)
        if not m:
            continue
        cands.append((a, m))
    mover = set(a.get_path_name() for a, _ in cands)

    itens, manual, ok, sem_terreno, subsolo = [], [], 0, 0, 0
    for a, m in cands:
        o, e = a.get_actor_bounds(False)
        base = o.z - e.z
        altura = 2 * e.z
        lado = max(2 * e.x, 2 * e.y)
        pts = [(o.x + fx * e.x * 0.45, o.y + fy * e.y * 0.45) for fx in (-1, 0, 1) for fy in (-1, 0, 1)]
        hs = [terreno(x, y) for x, y in pts]
        if any(h is None for h in hs):
            sem_terreno += 1
            continue
        hc = hs[4]
        hmin, hmax = min(hs), max(hs)
        if base < hmin - 1000:
            subsolo += 1               # interiores (60 m abaixo do bairro)
            continue
        # apoio em outra estrutura que não vai mexer (praça, bloco, piso)?
        alvo, motivo = None, ''
        hit = unreal.SystemLibrary.line_trace_single(w, V(o.x, o.y, base + 40.0), V(o.x, o.y, hmin - 50.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                     True, [a] + HLODS, unreal.DrawDebugTrace.NONE, True)
        if hit is not None:
            t = hit.to_tuple()
            sup = t[9]
            if t[0] and sup and not isinstance(sup, unreal.LandscapeProxy) and sup.get_path_name() not in mover and t[4].z > hmax + 5:
                alvo, motivo = t[4].z, 'apoio:' + sup.get_actor_label()
        arvore = 'arvore' in (a.get_actor_label() + m).lower()
        if alvo is None:
            if lado < 300.0 or arvore:
                alvo = hc - min(15.0, 0.05 * altura)
                motivo = 'centro'
            else:
                alvo = hmin - 5.0
                motivo = 'mais_baixo'
                if (hmax - hmin) > max(100.0, 0.15 * altura):
                    manual.append({'ator': a.get_actor_label(), 'desnivel_cm': round(hmax - hmin), 'altura_cm': round(altura),
                                   'loc_m': [round(o.x / 100, 1), round(o.y / 100, 1)]})
        delta = alvo - base
        if abs(delta) < 5.0:
            ok += 1
            continue
        loc = a.get_actor_location()
        itens.append({'ator': a.get_actor_label(), 'caminho': a.get_path_name(), 'regiao': regiao(a.get_actor_label()), 'malha': m,
                      'motivo': motivo, 'delta_cm': round(delta, 1), 'altura_cm': round(altura), 'desnivel_cm': round(hmax - hmin),
                      'antes': {'loc': [loc.x, loc.y, loc.z], 'rot': [a.get_actor_rotation().pitch, a.get_actor_rotation().yaw, a.get_actor_rotation().roll],
                                'esc': [a.get_actor_scale3d().x, a.get_actor_scale3d().y, a.get_actor_scale3d().z]},
                      'depois': {'loc': [loc.x, loc.y, loc.z + delta]}, '_ator': a})

    desce = [i for i in itens if i['delta_cm'] < 0]
    sobe = [i for i in itens if i['delta_cm'] > 0]
    por_reg = {}
    for i in itens:
        d = por_reg.setdefault(i['regiao'], {'desce': 0, 'sobe': 0, 'maior_desce_cm': 0, 'maior_sobe_cm': 0})
        if i['delta_cm'] < 0:
            d['desce'] += 1
            d['maior_desce_cm'] = min(d['maior_desce_cm'], i['delta_cm'])
        else:
            d['sobe'] += 1
            d['maior_sobe_cm'] = max(d['maior_sobe_cm'], i['delta_cm'])
    r.update({'candidatos': len(cands), 'ja_certos': ok, 'a_corrigir': len(itens), 'descem': len(desce), 'sobem': len(sobe),
              'sem_terreno': sem_terreno, 'subsolo': subsolo, 'por_regiao': por_reg, 'ajuste_manual': manual[:40], 'n_manual': len(manual),
              'apoiados_em_estrutura': sum(1 for i in itens if i['motivo'].startswith('apoio'))})
    if acao == 'aplicar' and itens:
        nome = PASTA + 'backup_apoio_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        json.dump({'mapa': MAPA, 'itens': [{k: v for k, v in i.items() if k != '_ator'} for i in itens]}, open(nome, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        r['backup'] = nome
        for i in itens:
            a = i['_ator']
            a.modify()
            a.set_actor_location(V(*i['depois']['loc']), False, False)
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        r['aplicado'] = len(itens)
    r['exemplos'] = [{k: v for k, v in i.items() if k in ('ator', 'motivo', 'delta_cm', 'altura_cm', 'desnivel_cm')} for i in
                     sorted(itens, key=lambda i: -abs(i['delta_cm']))[:15]]
    print('APOIO ' + json.dumps(r, ensure_ascii=False))
