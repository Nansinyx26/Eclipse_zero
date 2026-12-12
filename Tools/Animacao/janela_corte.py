"""Mede a JANELA DO CORTE de cada animação de golpe: o trecho em que a ponta da espada se move rápido (roda no editor,
PIE parado). A espada é posta na mão como no jogo (WeaponHandBone + WeaponHandTransform da ficha) e a ponta é a
extremidade da lâmina na malha (eixo mais longo, lado oposto ao punho em z = 70 no modelo).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/janela_corte.py [gravar]
Janela = quadros contíguos em volta do pico com velocidade da ponta >= 45% do pico. 'gravar' grava em
AttackHitWindows (segundos na animação: X início, Y fim) de DA_Hero_Kael_MH e DA_Hero_Kael. Imprime JANELA_CORTE {json}.
"""
import json
import math
import sys

import unreal

EAL = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
FICHAS = ['/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH', '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael']
LIMIAR = 0.45
d = EAL.load_asset(FICHAS[0])
malha = d.get_editor_property('skeletal_mesh')
malha = malha.load_synchronous() if hasattr(malha, 'load_synchronous') else malha
sm = d.get_editor_property('weapon_mesh')
sm = sm.load_synchronous() if hasattr(sm, 'load_synchronous') else sm
osso_mao = str(d.get_editor_property('weapon_hand_bone'))
t_arma = d.get_editor_property('weapon_hand_transform')
b = sm.get_bounding_box()
# ponta: a extremidade do eixo Z mais longe da mão (espada antiga: −Z; Azure Nightblade: +Z)
_mao = unreal.MathLibrary.inverse_transform_location(t_arma, unreal.Vector(0.0, 0.0, 0.0))
PONTA = unreal.Vector(0.0, 0.0, b.min.z if abs(_mao.z - b.min.z) > abs(_mao.z - b.max.z) else b.max.z)

OPC = unreal.AnimPoseEvaluationOptions()
APE = unreal.AnimPoseExtensions


def ponta_em(seq, quadro):
    # pose no espaço do componente (AnimPose: WORLD = espaço do componente da animação)
    pose = APE.get_anim_pose_at_frame(seq, quadro, OPC)
    mao = APE.get_bone_pose(pose, osso_mao, unreal.AnimPoseSpaces.WORLD)
    return t_arma.multiply(mao).transform_location(PONTA)


r = {'janelas': {}}
janelas = {}
for golpe, soft in d.get_editor_property('attack_anims').items():
    seq = soft.load_synchronous() if hasattr(soft, 'load_synchronous') else soft
    if not seq:
        continue
    n = AL.get_num_frames(seq)
    dur = seq.get_play_length()
    dt = dur / max(1, n - 1)
    pts = [ponta_em(seq, q) for q in range(n)]
    vel = [math.dist((pts[i].x, pts[i].y, pts[i].z), (pts[i + 1].x, pts[i + 1].y, pts[i + 1].z)) / dt for i in range(n - 1)]
    k = max(range(n - 1), key=lambda i: vel[i])
    a = k
    while a > 0 and vel[a - 1] >= vel[k] * LIMIAR:
        a -= 1
    z = k
    while z < n - 2 and vel[z + 1] >= vel[k] * LIMIAR:
        z += 1
    ini, fim = round(a * dt, 3), round((z + 1) * dt, 3)
    janelas[str(golpe)] = unreal.Vector2D(ini, fim)
    r['janelas'][str(golpe)] = [seq.get_name(), round(dur, 2), ini, fim, round(vel[k])]
if len(sys.argv) > 1 and sys.argv[1] == 'gravar':
    for f in FICHAS:
        x = EAL.load_asset(f)
        x.set_editor_property('attack_hit_windows', janelas)
        EAL.save_loaded_asset(x, False)
    r['gravado'] = FICHAS
print('JANELA_CORTE ' + json.dumps(r, ensure_ascii=False))
