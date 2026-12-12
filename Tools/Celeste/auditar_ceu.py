"""Eclipse Zero · Auditoria do céu do mapa aberto (só leitura; funciona com ou sem PIE).

  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/auditar_ceu.py

Lista sol(es), SkyAtmosphere, SkyLight, neblina, nuvens volumétricas, atores do GoodSky e corpos celestes
(AEZCelestialSystem), com as propriedades que importam para o sistema orbital. Imprime EZ_CEU {json}.
"""
import json
import sys

import unreal

sys.stdout.reconfigure(encoding="utf-8")
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
mundo = ues.get_game_world() or ues.get_editor_world()
r = {'mundo': mundo.get_path_name() if mundo else None, 'pie': bool(ues.get_game_world()), 'atores': []}


def g(o, k):
    try:
        v = o.get_editor_property(k)
    except Exception:
        return None
    if isinstance(v, (bool, int, float, str)) or v is None:
        return v
    if isinstance(v, unreal.LinearColor):
        return [round(v.r, 3), round(v.g, 3), round(v.b, 3)]
    if isinstance(v, unreal.Color):
        return [v.r, v.g, v.b]
    if isinstance(v, unreal.Rotator):
        return [round(v.pitch, 1), round(v.yaw, 1), round(v.roll, 1)]
    return str(v)


CHAVES = {
    unreal.DirectionalLightComponent: ['intensity', 'light_color', 'mobility', 'atmosphere_sun_light', 'atmosphere_sun_light_index',
                                       'cast_shadows', 'cast_cloud_shadows', 'use_temperature', 'temperature'],
    unreal.SkyAtmosphereComponent: ['bottom_radius', 'atmosphere_height', 'aerial_perspective_view_distance_scale',
                                    'aerial_pespective_start_depth', 'aerial_perspective_start_depth', 'transmittance_min_light_elevation_angle'],
    unreal.SkyLightComponent: ['intensity', 'mobility', 'real_time_capture', 'source_type', 'sky_distance_threshold', 'lower_hemisphere_is_black'],
    unreal.ExponentialHeightFogComponent: ['fog_density', 'fog_height_falloff', 'fog_max_opacity', 'start_distance', 'fog_cutoff_distance',
                                           'enable_volumetric_fog'],
    unreal.VolumetricCloudComponent: ['layer_bottom_altitude', 'layer_height', 'tracing_max_distance', 'tracing_start_max_distance'],
}

if mundo:
    for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.Actor):
        cls = a.get_class().get_name()
        comps = []
        for tipo, chaves in CHAVES.items():
            for c in a.get_components_by_class(tipo):
                comps.append({'componente': c.get_name(), 'tipo': tipo.__name__, **{k: g(c, k) for k in chaves if g(c, k) is not None}})
        interessante = comps or any(s in cls.lower() for s in ('sky', 'goodsky', 'celest', 'moon', 'lua', 'star', 'planet'))
        if not interessante:
            continue
        r['atores'].append({'ator': a.get_actor_label() if hasattr(a, 'get_actor_label') else a.get_name(), 'classe': cls,
                            'rotacao': g(a, 'root_component') and [round(x, 1) for x in (a.get_actor_rotation().pitch, a.get_actor_rotation().yaw)],
                            'local_m': [round(a.get_actor_location().x / 100), round(a.get_actor_location().y / 100), round(a.get_actor_location().z / 100)],
                            'componentes': comps})
    try:
        relogio = unreal.SubsystemBlueprintLibrary.get_world_subsystem(mundo, unreal.EZWorldClockSubsystem) if r['pie'] else None
        if relogio:
            r['hora'] = round(relogio.get_hour(), 2)
    except Exception as e:
        r['hora_erro'] = str(e)[:120]
for a in r['atores']:
    if a['classe'] == 'DirectionalLight' and a['rotacao']:
        a['elevacao_sol_graus'] = -a['rotacao'][0]   # a luz aponta para baixo com pitch negativo: sol acima do horizonte
print('EZ_CEU ' + json.dumps(r, ensure_ascii=False))
