"""Gera a animação de GUARDAR a espada do Kael (T-041) dentro da Unreal, sem ferramenta externa (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/gerar_guardar_espada.py
Base: os primeiros 1,4 s de Idle_Kael (guarda com a espada). Em cada quadro, IK de dois ossos no braço direito
(upperarm_r → lowerarm_r → hand_r) leva a mão até o ponto onde o cabo da espada fica nas costas (osso das costas +
WeaponBackTransform + empunhadura da ficha DA_Hero_Kael_MH): sobe 0,10–0,55 s, segura até 0,70 s, volta até 1,25 s.
A arma troca de lugar em SHEATHE_ATTACH = 0,62 s.
v2 (2026-11-28, "guarda a espada todo torto / fica na pose de continuar segurando"):
- a MÃO gira até a orientação em que a espada encaixa nas costas (mão = inverso(WeaponHandTransform) ∘ encaixe das
  costas): a espada chega alinhada e não "pula" na troca (antes a mão mantinha a rotação da guarda de combate);
- depois do engate o CORPO todo passa da guarda de combate (Idle_Kael) para o idle desarmado (DESARMADO), e a mão
  volta solta ao lado do corpo — termina na pose da locomoção com a espada guardada.
Saída: /Game/EclipseZero/Animations/Kael/Espada/A_Kael_guardar_espada. Imprime GUARDAR_ESPADA {json}.
"""
import json
import math

import unreal

EAL = unreal.EditorAssetLibrary
APE = unreal.AnimPoseExtensions
BASE = '/Game/EclipseZero/Animations/Paragon/KwangManny/Kael/Idle_Kael'
SAIDA = '/Game/EclipseZero/Animations/Kael/Espada/A_Kael_guardar_espada_v4'   # v4: punho fechado + cabo no punho (v3/v2: antigos)   # v1 ficou com 260 quadros (corrompida)
FPS = 30
N = 42                     # 1,4 s
SHEATHE_ATTACH = 0.62
UP, LO, HAND, CLAV = 'upperarm_r', 'lowerarm_r', 'hand_r', 'clavicle_r'
DESARMADO = '/Game/EclipseZero/Animations/Retarget/Kael/MM_Idle_Kael'   # idle do conjunto com a espada guardada

d = EAL.load_asset('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH')
mao_t = d.get_editor_property('weapon_hand_transform')
costas_t = d.get_editor_property('weapon_back_transform')
osso_costas = str(d.get_editor_property('weapon_back_bone'))
grip = unreal.MathLibrary.inverse_transform_location(mao_t, unreal.Vector(0, 0, 0))


# ---- quatérnios em tuplas (x, y, z, w); multiplicação de Hamilton (a*b aplica b e depois a, como o FQuat) ----
def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def qinv(q):
    return (-q[0], -q[1], -q[2], q[3])


def qrot(q, v):
    p = qmul(qmul(q, (v[0], v[1], v[2], 0.0)), qinv(q))
    return (p[0], p[1], p[2])


def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): return math.sqrt(dot(a, a))
def unit(a):
    n = norm(a)
    return mul(a, 1.0 / n) if n > 1e-6 else (0.0, 0.0, 1.0)


def entre(u, v):
    """Menor rotação que leva a direção u até v."""
    u, v = unit(u), unit(v)
    c = max(-1.0, min(1.0, dot(u, v)))
    eixo = cross(u, v)
    if norm(eixo) < 1e-6:
        return (0.0, 0.0, 0.0, 1.0)
    eixo = unit(eixo)
    ang = math.acos(c)
    s = math.sin(ang / 2)
    return (eixo[0] * s, eixo[1] * s, eixo[2] * s, math.cos(ang / 2))


def vt(v): return (v.x, v.y, v.z)
def qt(q): return (q.x, q.y, q.z, q.w)


def suave(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def corpo(t):
    """Mistura guarda de combate → idle desarmado (0 até o engate, 1 em 1,25 s)."""
    return suave((t - SHEATHE_ATTACH) / (1.25 - SHEATHE_ATTACH)) if t > SHEATHE_ATTACH else 0.0


def slerp(a, b, t):
    d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]
    if d < 0:
        b, d = (-b[0], -b[1], -b[2], -b[3]), -d
    if d > 0.9995:
        r = tuple(a[i] + (b[i] - a[i]) * t for i in range(4))
    else:
        th = math.acos(d)
        s0, s1 = math.sin((1 - t) * th) / math.sin(th), math.sin(t * th) / math.sin(th)
        r = tuple(a[i] * s0 + b[i] * s1 for i in range(4))
    n = math.sqrt(sum(x * x for x in r))
    return tuple(x / n for x in r)


def alfa(t):
    if t < 0.10:
        return 0.0
    if t < 0.55:
        return suave((t - 0.10) / 0.45)
    if t < 0.70:
        return 1.0
    if t < 1.25:
        return 1.0 - suave((t - 0.70) / 0.55)
    return 0.0


base = EAL.load_asset(BASE)
# sempre a partir de uma cópia limpa da base (regravar uma animação antiga deixou 260 quadros em 1,4 s)
if EAL.does_asset_exist(SAIDA):
    EAL.delete_asset(SAIDA)
seq = EAL.duplicate_asset(BASE, SAIDA)
ctrl = seq.controller
ctrl.open_bracket(unreal.Text('Guardar espada'), False)
total = unreal.AnimationLibrary.get_num_frames(base)
fps_base = unreal.AnimationLibrary.get_frame_rate(base) if hasattr(unreal.AnimationLibrary, 'get_frame_rate') else None
if total > N:
    ctrl.resize_number_of_frames(unreal.FrameNumber(N), unreal.FrameNumber(N), unreal.FrameNumber(total), False)

OPC = unreal.AnimPoseEvaluationOptions()
des = EAL.load_asset(DESARMADO)
n_des = unreal.AnimationLibrary.get_num_frames(des)
ossos = [str(n) for n in APE.get_bone_names(APE.get_anim_pose_at_frame(base, 0, OPC))]
keys = {o: ([], [], []) for o in ossos}
erros = []
for f in range(N):
    t = f / FPS
    pose = APE.get_anim_pose_at_frame(base, f, OPC)
    k = corpo(t)
    if k > 0:                                       # corpo: guarda de combate → idle desarmado
        pd = APE.get_anim_pose_at_frame(des, f % max(1, n_des), OPC)
        for o in ossos:
            A = APE.get_bone_pose(pose, o, unreal.AnimPoseSpaces.LOCAL)
            D = APE.get_bone_pose(pd, o, unreal.AnimPoseSpaces.LOCAL)
            q = slerp(qt(A.rotation), qt(D.rotation), k)
            tr = A.translation + (D.translation - A.translation) * k
            APE.set_bone_pose(pose, unreal.Transform(tr, unreal.Quat(q[0], q[1], q[2], q[3]).rotator(), A.scale3d), o,
                              unreal.AnimPoseSpaces.LOCAL)
    C = APE.get_bone_pose(pose, CLAV, unreal.AnimPoseSpaces.WORLD)
    U = APE.get_bone_pose(pose, UP, unreal.AnimPoseSpaces.WORLD)
    L = APE.get_bone_pose(pose, LO, unreal.AnimPoseSpaces.WORLD)
    H = APE.get_bone_pose(pose, HAND, unreal.AnimPoseSpaces.WORLD)
    Hl = APE.get_bone_pose(pose, HAND, unreal.AnimPoseSpaces.LOCAL)
    Ul = APE.get_bone_pose(pose, UP, unreal.AnimPoseSpaces.LOCAL)
    Ll = APE.get_bone_pose(pose, LO, unreal.AnimPoseSpaces.LOCAL)
    B = APE.get_bone_pose(pose, osso_costas, unreal.AnimPoseSpaces.WORLD)
    G = vt(unreal.MathLibrary.transform_location(unreal.MathLibrary.compose_transforms(costas_t, B), grip))
    S, E, W = vt(U.translation), vt(L.translation), vt(H.translation)
    qU, qL, qC = qt(U.rotation), qt(L.rotation), qt(C.rotation)
    a, b = norm(sub(E, S)), norm(sub(W, E))
    T = add(W, mul(sub(G, W), alfa(t)))
    dvec = sub(T, S)
    dd = min(norm(dvec), a + b - 0.5)
    u = unit(dvec)
    T = add(S, mul(u, dd))
    # cotovelo: no plano do cotovelo original (o braço dobra para o mesmo lado), puxado um pouco para cima
    polo = add(E, (0.0, 0.0, 12.0 * alfa(t)))
    pp = sub(polo, S)
    pp = sub(pp, mul(u, dot(pp, u)))
    p = unit(pp)
    cosA = max(-1.0, min(1.0, (a * a + dd * dd - b * b) / (2 * a * dd)))
    sinA = math.sqrt(max(0.0, 1 - cosA * cosA))
    E2 = add(S, add(mul(u, a * cosA), mul(p, a * sinA)))
    dU = entre(sub(E, S), sub(E2, S))
    qU2 = qmul(dU, qU)
    Wr = qrot(dU, sub(W, E))                      # antebraço depois de girar o braço
    dL = entre(Wr, sub(T, E2))
    qL2 = qmul(dL, qmul(dU, qL))
    locU = qmul(qinv(qC), qU2)
    locL = qmul(qinv(qU2), qL2)
    # mão: da rotação da pose até a do encaixe nas costas (espada alinhada na troca)
    Hcostas = unreal.MathLibrary.compose_transforms(unreal.MathLibrary.invert_transform(mao_t),
                                                    unreal.MathLibrary.compose_transforms(costas_t, B))
    qH_pose = qmul(qL2, qmul(qinv(qL), qt(H.rotation)))          # a mão seguindo o antebraço novo
    qH = slerp(qH_pose, qt(Hcostas.rotation), alfa(t))
    locH = qmul(qinv(qL2), qH)
    if f == round(SHEATHE_ATTACH * FPS):
        # conferência: onde a mão fica de fato com as rotações novas
        mao = add(E2, qrot(qL2, qrot(qinv(qL), sub(W, E))))
        erros.append(round(norm(sub(mao, G)), 2))
    for o in ossos:                                 # todos os ossos (o corpo muda depois do engate)
        lt = APE.get_bone_pose(pose, o, unreal.AnimPoseSpaces.LOCAL)
        loc = {UP: locU, LO: locL, HAND: locH}.get(o, qt(lt.rotation))
        keys[o][0].append(lt.translation)
        keys[o][1].append(unreal.Quat(loc[0], loc[1], loc[2], loc[3]))
        keys[o][2].append(lt.scale3d)
for osso, (pos, rot, esc) in keys.items():
    ctrl.set_bone_track_keys(osso, pos, rot, esc, False)
ctrl.close_bracket(False)
EAL.save_asset(SAIDA, False)
s2 = EAL.load_asset(SAIDA)
# medição final na animação gravada: distância mão → cabo nas costas ao longo do tempo
dist = []
for f in range(0, N, 3):      # medido pelo TEMPO (o índice de quadro enganou na v1)
    pose = APE.get_anim_pose_at_time(s2, f / FPS, OPC)
    H = APE.get_bone_pose(pose, HAND, unreal.AnimPoseSpaces.WORLD)
    B = APE.get_bone_pose(pose, osso_costas, unreal.AnimPoseSpaces.WORLD)
    G = unreal.MathLibrary.transform_location(unreal.MathLibrary.compose_transforms(costas_t, B), grip)
    dist.append([round(f / FPS, 2), round((H.translation - G).length(), 1)])
print('GUARDAR_ESPADA ' + json.dumps({'asset': SAIDA, 'quadros': unreal.AnimationLibrary.get_num_frames(s2),
                                       'quadros_base': total, 'fps_base': str(fps_base),
                                       'duracao': round(s2.get_play_length(), 2), 'erro_ik_no_engate_cm': erros,
                                       'mao_ate_cabo_cm': dist, 'engate_s': SHEATHE_ATTACH}))
