"""Eclipse Zero · Diagnóstico (só leitura) da luz do céu à noite: sol, luz noturna do EZ_CeuOrbital, exposição e
parâmetros que o C++ escreve nos materiais dos astros. Funciona com ou sem PIE (com PIE lê o mundo do jogo).

  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/diagnostico_noite.py

Imprime EZ_NOITE {json}.
"""
import json
import math
import sys

import unreal

sys.stdout.reconfigure(encoding="utf-8")
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
mundo = ues.get_game_world() or ues.get_editor_world()
r = {'pie': bool(ues.get_game_world())}


def ler(obj, nome):
    try:
        v = obj.get_editor_property(nome)
    except Exception as e:
        return 'erro: %s' % str(e)[:60]
    if isinstance(v, (bool, int, float, str)) or v is None:
        return v
    if isinstance(v, unreal.LinearColor):
        return [round(v.r, 3), round(v.g, 3), round(v.b, 3)]
    if isinstance(v, unreal.Color):
        return [v.r, v.g, v.b]
    if isinstance(v, unreal.LightingChannels):
        return [v.get_editor_property('channel0'), v.get_editor_property('channel1'), v.get_editor_property('channel2')]
    return str(v)[:80]


def luz(c):
    out = {k: ler(c, k) for k in ('intensity', 'light_color', 'atmosphere_sun_light', 'atmosphere_sun_light_index',
                                   'per_pixel_atmosphere_transmittance', 'lighting_channels', 'forward_shading_priority',
                                   'use_temperature', 'temperature', 'cast_shadows', 'affects_world')}
    out['visivel'] = c.is_visible()
    fw = c.get_forward_vector()
    out['elevacao_da_luz'] = round(math.degrees(math.asin(max(-1.0, min(1.0, -fw.z)))), 2)
    return out


r['luzes'] = []
for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.DirectionalLight):
    d = luz(a.light_component)
    d['rotulo'] = a.get_actor_label()
    r['luzes'].append(d)

ceus = list(unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.EZCelestialSystem))
if ceus:
    ceu = ceus[0]
    r['ceu'] = {'noite': round(ceu.get_night_factor(), 3), 'visibilidade': round(ceu.get_visibility(), 3),
                'luz_noturna': round(ceu.get_night_light_intensity(), 4), 'horas': round(ceu.get_sky_hours(), 2)}
    comps = {}
    for c in ceu.get_components_by_class(unreal.SceneComponent):
        n = c.get_name()
        if isinstance(c, unreal.DirectionalLightComponent):
            comps[n] = luz(c)
        elif isinstance(c, unreal.StaticMeshComponent) and n.startswith('Celeste_'):
            info = {'canais': ler(c, 'lighting_channels')}
            mat = c.get_material(0)
            if isinstance(mat, unreal.MaterialInstanceDynamic):
                for p in ('Noite', 'Visibilidade', 'BrilhoNoturno', 'IntensidadeNoite', 'Intensidade', 'BrilhoDia',
                          'AnelOpacidade', 'RaioPlaneta'):
                    try:
                        info[p] = round(mat.k2_get_scalar_parameter_value(p), 4)
                    except Exception:
                        pass
                try:
                    s = mat.k2_get_vector_parameter_value('DirecaoSol')
                    info['DirecaoSol'] = [round(s.r, 3), round(s.g, 3), round(s.b, 3)]
                except Exception:
                    pass
            comps[n] = info
    r['componentes'] = comps

ppv = []
for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.PostProcessVolume):
    s = a.settings
    d = {'rotulo': a.get_actor_label(), 'infinito': a.get_editor_property('unbound'),
         'ativo': a.get_editor_property('enabled'), 'prioridade': a.get_editor_property('priority')}
    for k in ('auto_exposure_method', 'auto_exposure_min_brightness', 'auto_exposure_max_brightness',
              'auto_exposure_bias', 'override_auto_exposure_method', 'override_auto_exposure_min_brightness',
              'override_auto_exposure_max_brightness', 'override_auto_exposure_bias', 'auto_exposure_apply_physical_camera_exposure'):
        d[k] = ler(s, k)
    ppv.append(d)
r['pos_processo'] = ppv
cv = {}
for nome in ('r.DefaultFeature.AutoExposure', 'r.DefaultFeature.AutoExposure.Method', 'r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange',
             'r.MegaLights', 'r.SkyAtmosphere.AerialPerspectiveLUT.FastApplyOnOpaque'):
    try:
        cv[nome] = unreal.SystemLibrary.get_console_variable_float_value(nome)
    except Exception:
        pass
r['cvars'] = cv
print('EZ_NOITE ' + json.dumps(r, ensure_ascii=False))
