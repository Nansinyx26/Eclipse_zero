"""Clima no PIE (UEZWeatherSubsystem): python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/clima.py [estado] [segundos]
Sem estado: só mostra. Com estado (Clear, Cloudy, ModerateRain, Thunderstorm, Blizzard…): desliga o automático e muda.
Imprime CLIMA {json} com o estado, a transição, chuva/neve, umidade, emissores ativos e relâmpagos."""
import json
import sys

import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
s = next((o for o in unreal.ObjectIterator(unreal.EZWeatherSubsystem) if o.get_world() == w), None)
r = {'subsistema': bool(s)}
if s:
    if len(sys.argv) > 1:
        s.set_automatic(False)
        s.set_weather(getattr(unreal.EZWeather, sys.argv[1].upper() if sys.argv[1].isupper() else
                              ''.join(('_' + c if c.isupper() and i else c) for i, c in enumerate(sys.argv[1])).upper()),
                      float(sys.argv[2]) if len(sys.argv) > 2 else 6.0)
    c = s.get_current_state()
    r.update({'estado': str(s.get_weather()).split('.')[-1].split(':')[0], 'transicao': round(s.get_transition_alpha(), 2),
              'chuva': round(c.rain, 2), 'neve': round(c.snow, 2), 'nuvens': round(c.cloud_coverage, 2),
              'sol': round(c.sun_multiplier, 2), 'neblina': round(c.fog_multiplier, 2), 'umidade': round(s.get_wetness(), 2),
              'neve_chao': round(s.get_snow_cover(), 2), 'emissores': s.get_active_precipitation(),
              'relampagos': s.get_lightning_count(), 'regiao': s.get_current_region_name(), 'qualidade': s.get_quality_level(), 'abrigado': unreal.EZAmbientZone.is_player_sheltered(w)})
print('CLIMA ' + json.dumps(r))
