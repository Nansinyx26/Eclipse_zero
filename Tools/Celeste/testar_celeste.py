"""Eclipse Zero · Testes do sistema orbital no PIE (ou no editor, sem PIE: só info/teste).

  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/testar_celeste.py info
  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/testar_celeste.py teste [horas=240] [passo=0.05]
  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/testar_celeste.py velocidade <x>     (-1 = valor do DA)
  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/testar_celeste.py horas <h>
  python -I Tools/UnrealRemote/ez_remote.py Tools/Celeste/testar_celeste.py olhar <Id> [margem_graus=0] [lado_graus=0]

Para amostrar o movimento ao longo do tempo, chamar 'info' várias vezes pelo shell (o Python do editor trava o jogo
enquanto dorme). 'olhar' gira a câmera do jogador para o corpo (para fotos com Tools/Testes/foto_tela.py). Imprime EZ_CELESTE_TESTE {json}.
"""
import json
import math
import sys

import unreal

sys.stdout.reconfigure(encoding="utf-8")
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
mundo = ues.get_game_world() or ues.get_editor_world()
modo = sys.argv[1] if len(sys.argv) > 1 else 'info'
r = {'modo': modo, 'pie': bool(ues.get_game_world())}
ceus = list(unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.EZCelestialSystem)) if mundo else []
if not ceus:
    print('EZ_CELESTE_TESTE ' + json.dumps({'erro': 'nenhum EZCelestialSystem no mundo', **r}))
    raise SystemExit
ceu = ceus[0]
cfg = ceu.get_editor_property('config')
ids = [str(b.get_editor_property('id')) for b in cfg.get_editor_property('bodies')] if cfg else []


def vista_corpo(i):
    """GetBodyView em Python: o bool vira 'sucesso' (None se falso) e devolve (direção, elevação, diâmetro)."""
    res = ceu.get_body_view(i)
    if not res:
        return False, None, 0.0, 0.0
    d, el, diam = res
    return True, d, el, diam


def vista():
    v = {}
    for i in ids:
        ok, d, el, diam = vista_corpo(i)
        if ok:
            v[i] = {'az': round(math.degrees(math.atan2(d.y, d.x)), 2), 'el': round(el, 2), 'diam': round(diam, 2)}
    return v


def estado():
    return {'horas': round(ceu.get_sky_hours(), 3), 'velocidade': ceu.get_time_scale(), 'noite': round(ceu.get_night_factor(), 3),
            'visibilidade': round(ceu.get_visibility(), 3), 'luz_noturna_lx': round(ceu.get_night_light_intensity(), 4), 'corpos': vista()}


if modo == 'info':
    r.update(estado())
elif modo == 'teste':
    h = float(sys.argv[2]) if len(sys.argv) > 2 else 240.0
    p = float(sys.argv[3]) if len(sys.argv) > 3 else 0.05
    r['relatorio'] = ceu.run_orbit_check(h, p).splitlines()
elif modo == 'velocidade':
    ceu.set_time_scale(float(sys.argv[2]))
    r.update(estado())
elif modo == 'horas':
    ceu.set_sky_hours(float(sys.argv[2]))
    r.update(estado())
elif modo == 'olhar':
    ok, d, el, diam = vista_corpo(sys.argv[2])
    margem = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    lado = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0   # desvio de yaw: tira o astro de trás do personagem
    pc = unreal.GameplayStatics.get_player_controller(mundo, 0) if r['pie'] else None
    if not ok or not pc:
        r['erro'] = 'corpo não encontrado ou sem PIE'
    else:
        rot = unreal.Rotator(roll=0.0, pitch=el - margem, yaw=math.degrees(math.atan2(d.y, d.x)) + lado)
        pc.set_control_rotation(rot)
        r.update({'olhando': sys.argv[2], 'pitch': round(rot.pitch, 2), 'yaw': round(rot.yaw, 2), 'diam': round(diam, 2)})
print('EZ_CELESTE_TESTE ' + json.dumps(r, ensure_ascii=False))
