"""Água do mundo expandido com o plugin Water (roda no editor, mapa L_Eclipse_Mundo_8k):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/agua_mundo8k.py
- Oceano (WaterBodyOcean) num quadrado maior que a paisagem, nível 0 m; a ilha fica acima da água.
- Rios (WaterBodyRiver) pelos traçados de Data/Mundo8k/layout.json ('rios'): pontos a cada ~80 m com a altura da
  superfície (leito + 2 m) e a largura.
- Lago gelado (WaterBodyLake) circular na altura da superfície.
- Zona de água (WaterZone) cobrindo o mundo. Nenhum corpo d'água altera o terreno (affects_landscape = False):
  os leitos já vêm escavados pelo gerador.
Idempotente: atores 'Agua_*' são recriados. Imprime AGUA8K {json}.
"""
import json
import math

import unreal
import sys as _sys_salvar
_sys_salvar.path.insert(0, 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Tools/Mundo')
from perfil_mundo import salvar_mapa  # noqa: E402  (salva só o mapa do perfil, nunca Save All)
import sys as _sys_perfil
_sys_perfil.path.insert(0, 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Tools/Mundo')
from perfil_mundo import perfil as _perfil  # noqa: E402
_DADOS = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/' + _perfil()['dados'] + '/'   # 'mundo=20k' (perfil_mundo.py)

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
L = json.load(open(_DADOS + 'layout.json', encoding='utf-8'))
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
r = {'erros': []}
for a in EAS.get_all_level_actors():
    if a.get_actor_label().startswith('Agua_'):
        EAS.destroy_actor(a)


def corpo(classe, rotulo, pontos_cm, fechado):
    a = EAS.spawn_actor_from_class(classe, unreal.Vector(0, 0, 0), unreal.Rotator())
    a.set_actor_label(rotulo)
    comp = a.get_water_body_component() if hasattr(a, 'get_water_body_component') else None
    if comp:
        for prop, valor in (('affects_landscape', False),):
            try:
                comp.set_editor_property(prop, valor)
            except Exception as e:
                r['erros'].append('%s.%s: %s' % (rotulo, prop, str(e)[:80]))
    sp = a.get_water_spline()
    sp.clear_spline_points(False)
    for p in pontos_cm:
        sp.add_spline_point(p, unreal.SplineCoordinateSpace.WORLD, False)
    sp.set_closed_loop(fechado, False)
    sp.update_spline()
    return a, sp


# oceano: quadrado de 9 km em volta da paisagem de 8,1 km; nos mundos maiores (20k, 30k), 600 m além da borda
M = 450000.0 if _perfil()['nome'] == '8k' else (L['paisagem']['lado_m'] / 2 + 600) * 100.0
oceano, _ = corpo(unreal.WaterBodyOcean, 'Agua_Oceano',
                  [unreal.Vector(-M, -M, 0), unreal.Vector(M, -M, 0), unreal.Vector(M, M, 0), unreal.Vector(-M, M, 0)], True)
r['oceano'] = oceano.get_actor_label()
oc = oceano.get_water_body_component()
for prop, valor in (('ocean_extents', unreal.Vector2D(2 * M, 2 * M)), ('collision_extents', unreal.Vector(2 * M, 2 * M, 10000))):
    try:
        oc.set_editor_property(prop, valor)
    except Exception as e:
        r['erros'].append('oceano.%s: %s' % (prop, str(e)[:80]))

for nome, R in L['rios'].items():
    pts = [unreal.Vector(x * 100, y * 100, z * 100) for x, y, z, _ in R['pontos_x_y_superficie_largura']]
    rio, sp = corpo(unreal.WaterBodyRiver, 'Agua_' + nome, pts, False)
    # largura por ponto: a 5.8 não expõe os metadados do spline de rio ao Python (fica a largura padrão)
    r.setdefault('rios', []).append([nome, len(pts)])

for nome, Lg in L['lagos'].items():
    cx, cy = Lg['centro']
    z = Lg['superficie_m'] * 100
    raio = Lg['raio_m'] * 100 * 0.8
    pts = [unreal.Vector(cx * 100 + raio * math.cos(t), cy * 100 + raio * math.sin(t), z)
           for t in [i * 2 * math.pi / 12 for i in range(12)]]
    corpo(unreal.WaterBodyLake, 'Agua_' + nome, pts, True)
    r.setdefault('lagos', []).append(nome)

zonas = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.WaterZone)]
if not zonas:
    z = EAS.spawn_actor_from_class(unreal.WaterZone, unreal.Vector(0, 0, 0), unreal.Rotator())
    z.set_actor_label('Agua_Zona')
    zonas = [z]
try:
    zonas[0].set_editor_property('zone_extent', unreal.Vector2D(2 * M, 2 * M))
except Exception as e:
    r['erros'].append('zona: ' + str(e)[:100])
r['zonas'] = len(zonas)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
r['salvo'] = salvar_mapa()
print('AGUA8K ' + json.dumps(r, ensure_ascii=False))
