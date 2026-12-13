"""Verifica o mundo expandido L_Eclipse_Mundo_8k no editor (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/verificar_mundo8k.py [mundo=20k]
1) dimensões reais da paisagem (limites dos proxies), 2) chão no centro de cada região (traço vertical) contra a
altura esperada (Data/Mundo8k/layout.json), 3) continuidade: traços numa linha leste-oeste e norte-sul (saltos > 6 m
entre pontos a 20 m), 4) distâncias reais entre cidades (centros). Imprime MUNDO8K_TESTE {json}.
"""
import json
import math

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
import sys  # noqa: E402
sys.path.insert(0, RAIZ + 'Tools/Mundo')
from perfil_mundo import perfil  # noqa: E402
L = json.load(open(RAIZ + perfil()['dados'] + '/layout.json', encoding='utf-8'))   # 'mundo=20k' usa Data/Mundo20k
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mundo = UES.get_editor_world()
r = {'mundo': mundo.get_name()}

proxies = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.LandscapeProxy)]
mn = [1e12, 1e12]
mx = [-1e12, -1e12]
for p in proxies:
    o, e = p.get_actor_bounds(False)
    if e.x <= 0:
        continue
    mn = [min(mn[0], o.x - e.x), min(mn[1], o.y - e.y)]
    mx = [max(mx[0], o.x + e.x), max(mx[1], o.y + e.y)]
r['proxies'] = len(proxies)
r['paisagem_m'] = [round((mx[0] - mn[0]) / 100), round((mx[1] - mn[1]) / 100)]


def chao(x_m, y_m):
    ini = unreal.Vector(x_m * 100, y_m * 100, 200000)
    fim = unreal.Vector(x_m * 100, y_m * 100, -20000)
    hit = unreal.SystemLibrary.line_trace_single(mundo, ini, fim, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                 unreal.DrawDebugTrace.NONE, True)
    if not hit:
        return None
    t = hit.to_tuple()
    return t[4].z / 100.0 if t[0] else None      # (blocking, initial, time, distance, location, ...)


reg = {}
erros = []
for k, A in L['regioes'].items():
    z = chao(*A['centro'])
    reg[k] = {'chao_m': None if z is None else round(z, 1), 'esperado_m': A['altura_m'],
              'tam_m': [round(v) for v in A['tam']]}
    if z is None or abs(z - A['altura_m']) > 3.0:
        erros.append(k)
r['regioes'] = reg
r['regioes_fora'] = erros

saltos = 0
amostras = 0
for linha in (('x', 0.0), ('y', 0.0), ('x', -1500.0), ('y', 1200.0)):
    ant = None
    for i in range(-190, 191):
        p = i * 20.0
        z = chao(p, linha[1]) if linha[0] == 'x' else chao(linha[1], p)
        amostras += 1
        if z is not None and ant is not None and abs(z - ant) > 6.0:
            saltos += 1
        ant = z
r['continuidade'] = {'amostras': amostras, 'saltos_maiores_6m_em_20m': saltos}

cidades = ['carmesin', 'aurora', 'lagoa', 'metropole', 'nexus', 'cidademorta', 'ruinas', 'nexuszero']
r['distancias_m'] = {'%s-%s' % (a, b): round(math.dist(L['regioes'][a]['centro'], L['regioes'][b]['centro']))
                     for i, a in enumerate(cidades) for b in cidades[i + 1:] if a in L['regioes'] and b in L['regioes']}
print('MUNDO8K_TESTE ' + json.dumps(r, ensure_ascii=False))
