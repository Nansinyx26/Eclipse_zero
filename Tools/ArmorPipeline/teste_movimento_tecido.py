"""Teste do tecido em movimento real no PIE (roda no editor com o PIE de L_Estudio_Retrato rodando e as peças seguindo o corpo):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/teste_movimento_tecido.py [prefixo]
Registra um callback de tick que, quadro a quadro, desloca e gira o ator 'Estudio_Avulso' SEM teletransporte (o Chaos Cloth
reinicia o tecido em teletransportes) com a animação de cada trecho, e fotografa de lado (SceneCapture 'Estudio_Camera' +
luzes do estúdio acompanhando) nos momentos-chave:
  parado → caminhada (150 cm/s) → corrida (350 cm/s) → giro de 180° correndo → corrida de volta → parada brusca (balanço
  residual) → salto (55 cm) e aterrissagem → esquiva (700 cm/s) → golpe 1 + golpe 2.
Fotos: Docs/Evidencias/Kael_Tecido/<prefixo>_<NN>_<momento>.png; status em Saved/ArmorPipeline/movimento/status.json.
O callback se desliga sozinho no fim (ou num erro). Com o editor em segundo plano o PIE roda a ~8 quadros/s (opção "usar menos CPU em segundo plano",
não acessível pelo Python): o tecido simula com passo maior; para validar a qualidade final, jogar com o editor em foco. Imprime EZ_MOVIMENTO {json} na hora de começar.
"""
import json
import math
import os
import sys
import time

import unreal

PREFIXO = sys.argv[1] if len(sys.argv) > 1 else 'mov'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SAIDA = RAIZ + 'Docs/Evidencias/Kael_Tecido'
STATUS = RAIZ + 'Saved/ArmorPipeline/movimento/status.json'
os.makedirs(SAIDA, exist_ok=True)
os.makedirs(os.path.dirname(STATUS), exist_ok=True)
ANIM = '/Game/EclipseZero/Characters/MetaHumans/Animation/'
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
mundo = UES.get_game_world()


def achar(rotulo, classe=unreal.Actor):
    for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, classe):
        if a.get_actor_label() == rotulo:
            return a
    return None


ator = achar('Estudio_Avulso')
corpo = next(c for c in ator.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body')
cam = achar('Estudio_Camera', unreal.SceneCapture2D)
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('fov_angle', 34.0)
luzes = [(achar(n, unreal.SpotLight), off) for n, off in
         (('Estudio_Principal', (-260, -300, 220)), ('Estudio_Preenchimento', (300, -320, 60)), ('Estudio_Recorte', (60, 320, 260)))]
for l, _ in luzes:
    l.spot_light_component.set_attenuation_radius(3000.0)
    l.spot_light_component.set_outer_cone_angle(45.0)
pp = achar('Estudio_Pos', unreal.PostProcessVolume)
s = pp.get_editor_property('settings')
s.set_editor_property('auto_exposure_bias', 1.0)
pp.set_editor_property('settings', s)
anims = {n: unreal.load_asset(ANIM + n + '.' + n) for n in
         ('MM_Idle_MH', 'MF_Unarmed_Walk_Fwd_MH', 'MF_Unarmed_Jog_Fwd_MH', 'MM_Jump_MH', 'MM_Dash_MH', 'MM_Attack_01_MH', 'MM_Attack_02_MH')}

# (início, fim, animação, laço, velocidade cm/s no sentido do olhar, giro: (yaw inicial, yaw final) ou None, salto cm)
TRECHOS = [
    (0.0, 2.0, 'MM_Idle_MH', True, 0, None, 0),
    (2.0, 5.0, 'MF_Unarmed_Walk_Fwd_MH', True, 150, None, 0),
    (5.0, 7.0, 'MF_Unarmed_Jog_Fwd_MH', True, 350, None, 0),
    (7.0, 7.6, 'MF_Unarmed_Jog_Fwd_MH', True, 350, (-90.0, 90.0), 0),
    (7.6, 8.6, 'MF_Unarmed_Jog_Fwd_MH', True, 350, None, 0),
    (8.6, 10.5, 'MM_Idle_MH', True, 0, None, 0),
    (10.5, 11.4, 'MM_Jump_MH', False, 0, None, 55),
    (11.4, 12.0, 'MM_Idle_MH', True, 0, None, 0),
    (12.0, 12.45, 'MM_Dash_MH', False, 700, None, 0),
    (12.45, 13.0, 'MM_Idle_MH', True, 0, None, 0),
    (13.0, 13.8, 'MM_Attack_01_MH', False, 0, None, 0),
    (13.8, 14.6, 'MM_Attack_02_MH', False, 0, None, 0),
    (14.6, 15.6, 'MM_Idle_MH', True, 0, None, 0),
]
FOTOS = [(1.8, 'parado'), (3.5, 'andar_1'), (4.6, 'andar_2'), (6.0, 'correr_1'), (6.8, 'correr_2'), (7.3, 'giro_meio'),
         (7.6, 'giro_fim'), (8.3, 'correr_volta'), (8.8, 'parada_0s2'), (9.3, 'parada_0s7'), (10.2, 'parada_1s6'),
         (10.95, 'salto_topo'), (11.3, 'salto_queda'), (11.7, 'aterrissagem'), (12.25, 'esquiva'), (12.7, 'esquiva_fim'),
         (13.4, 'golpe_1'), (14.1, 'golpe_2'), (14.9, 'golpe_fim')]

estado = {'t': 0.0, 'trecho': -1, 'yaw': -90.0, 'pos': unreal.Vector(-700.0, 400.0, 0.0), 'foto': 0, 'fotos': [], 'erro': None,
          'quadros': 0, 'dt_max': 0.0, 'inicio': time.time()}
ator.set_actor_location(estado['pos'], False, True)                      # posição inicial: teletransporte só aqui
ator.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=estado['yaw']), True)


def gravar_status(fim=False):
    d = {k: v for k, v in estado.items() if k not in ('pos',)}
    d['pos'] = [round(estado['pos'].x), round(estado['pos'].y), round(estado['pos'].z)]
    d['fim'] = fim
    json.dump(d, open(STATUS, 'w', encoding='utf-8'), indent=1, ensure_ascii=False, default=str)


def acompanhar():
    """Câmera e luzes seguem o personagem em TODO quadro (a luz movida só vale no quadro seguinte)."""
    p = ator.get_actor_location()
    alvo = unreal.Vector(p.x, p.y, 95.0)
    cam.set_actor_location(alvo + unreal.Vector(0, -430, 10), False, True)
    cam.set_actor_rotation(unreal.Rotator(roll=0, pitch=-1.0, yaw=90.0), True)
    for l, off in luzes:
        loc = alvo + unreal.Vector(*off)
        l.set_actor_location(loc, False, True)
        l.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(alvo - loc), True)


def fotografar(nome):
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, 1100, 1300, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    arq = '%s_%02d_%s.png' % (PREFIXO, estado['foto'], nome)
    unreal.RenderingLibrary.export_render_target(mundo, rt, SAIDA, arq)
    estado['fotos'].append(arq)


handle = None


def tick(dt):
    global handle
    try:
        if UES.get_game_world() is None:                                 # PIE parou
            raise RuntimeError('PIE parou no meio do teste')
        estado['quadros'] += 1
        estado['dt_max'] = max(estado['dt_max'], dt)
        t0 = estado['t']
        t = t0 + dt
        idx = next((i for i, tr in enumerate(TRECHOS) if tr[0] <= t < tr[1]), None)
        if idx is None:
            unreal.unregister_slate_post_tick_callback(handle)
            restaurar()
            gravar_status(True)
            return
        ini, fim, nome, laco, vel, giro, salto = TRECHOS[idx]
        if idx != estado['trecho']:
            estado['trecho'] = idx
            corpo.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
            corpo.play_animation(anims[nome], laco)
        f = (t - ini) / (fim - ini)
        if giro:
            estado['yaw'] = giro[0] + (giro[1] - giro[0]) * (0.5 - 0.5 * math.cos(math.pi * f))
        # o MetaHuman olha para +Y local: com giro Y o olhar no mundo é (cos(Y+90°), sen(Y+90°)); Y=-90 olha para +X
        rad = math.radians(estado['yaw'] + 90.0)
        frente = unreal.Vector(math.cos(rad), math.sin(rad), 0.0)
        p = estado['pos'] + frente * (vel * dt)
        z = 4.0 * salto * f * (1.0 - f) if salto else 0.0
        estado['pos'] = unreal.Vector(p.x, p.y, 0.0)
        ator.set_actor_location(unreal.Vector(p.x, p.y, z), False, False)
        ator.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=estado['yaw']), False)
        estado['t'] = t
        acompanhar()
        while estado['foto'] < len(FOTOS) and t >= FOTOS[estado['foto']][0]:
            fotografar(FOTOS[estado['foto']][1])
            estado['foto'] += 1
    except Exception as e:  # noqa: BLE001 — qualquer erro desliga o teste e fica registrado
        estado['erro'] = str(e)[:300]
        unreal.unregister_slate_post_tick_callback(handle)
        restaurar()
        gravar_status(True)


def restaurar():
    pass   # (a opção "usar menos CPU em segundo plano" do editor não é acessível pelo Python: o PIE roda a ~8 quadros/s)


acompanhar()
gravar_status(False)
handle = unreal.register_slate_post_tick_callback(tick)
print('EZ_MOVIMENTO ' + json.dumps({'trechos': len(TRECHOS), 'fotos': len(FOTOS), 'saida': SAIDA, 'status': STATUS}))
