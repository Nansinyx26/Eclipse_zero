"""Gera as animações de GUARDAR (v5) e SACAR a espada do Kael, com a espada nas COSTAS (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/gerar_sacar_guardar.py
Pedido 2026-11-28: "animação de guardar e pegar espada ainda errada" + espada continua nas costas.
A mão segue pontos-chave (IK de dois ossos no braço direito, rotação da mão controlada), não uma linha reta:
 GUARDAR 1,4 s: guarda de combate → arco por fora do ombro (sem atravessar a cabeça) → espada alinhada com a bainha
   35 cm acima (0,40 s) → desliza pelo próprio eixo até encaixar (0,62 s = engate) → segura → solta e volta em arco ao
   lado do corpo; o corpo inteiro passa para o idle desarmado de 0,72 a 1,25 s (dedos abrem junto).
 SACAR 1,0 s: idle desarmado → arco até o cabo (pega em 0,40 s = DrawAttachTime, mão exatamente no encaixe das
   costas: sem pulo) → puxa pelo eixo 35 cm (0,55 s) → arco para a frente até a guarda de combate (1,0 s); o corpo vai
   do desarmado para a guarda de 0,40 a 1,0 s (dedos fecham junto).
A pega/encaixe usa a mão = inverso(WeaponHandTransform) ∘ (WeaponBackTransform ∘ osso das costas) da ficha.
Saídas: /Game/EclipseZero/Animations/Kael/Espada/A_Kael_guardar_espada_v5 e A_Kael_sacar_espada.
Imprime SACAR_GUARDAR {json} com a distância mão→cabo medida na animação gravada (pelo TEMPO)."""
import json
import math

import unreal

EAL = unreal.EditorAssetLibrary
APE = unreal.AnimPoseExtensions
COMBATE = '/Game/EclipseZero/Animations/Paragon/KwangManny/Kael/Idle_Kael'
DESARMADO = '/Game/EclipseZero/Animations/Retarget/Kael/MM_Idle_Kael'
MALHA = '/Game/EclipseZero/Characters/Heroes/Kael/Dedos/kael_rig_dedos'
PASTA = '/Game/EclipseZero/Animations/Kael/Espada/'
FPS = 30
UP, LO, HAND, CLAV = 'upperarm_r', 'lowerarm_r', 'hand_r', 'clavicle_r'
d = EAL.load_asset('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH')
mao_t = d.get_editor_property('weapon_hand_transform')
costas_t = d.get_editor_property('weapon_back_transform')
osso_costas = str(d.get_editor_property('weapon_back_bone'))
sm = d.get_editor_property('weapon_mesh')
sm = sm.load_synchronous() if hasattr(sm, 'load_synchronous') else sm
bb = sm.get_bounding_box()
centro_l = (bb.min + bb.max) * 0.5
OPC = unreal.AnimPoseEvaluationOptions()
OPC.set_editor_property('optional_skeletal_mesh', EAL.load_asset(MALHA))
comb, des = EAL.load_asset(COMBATE), EAL.load_asset(DESARMADO)
n_comb, n_des = unreal.AnimationLibrary.get_num_frames(comb), unreal.AnimationLibrary.get_num_frames(des)
ossos = [str(n) for n in APE.get_bone_names(APE.get_anim_pose_at_frame(comb, 0, OPC))]
r = {'erros': []}


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def qinv(q): return (-q[0], -q[1], -q[2], q[3])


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
def vt(v): return (v.x, v.y, v.z)
def qt(q): return (q.x, q.y, q.z, q.w)
def suave(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def entre(u, v):
    u, v = unit(u), unit(v)
    c = max(-1.0, min(1.0, dot(u, v)))
    e = cross(u, v)
    if norm(e) < 1e-6:
        return (0.0, 0.0, 0.0, 1.0)
    e = unit(e)
    s = math.sin(math.acos(c) / 2)
    return (e[0] * s, e[1] * s, e[2] * s, math.cos(math.acos(c) / 2))


def slerp(a, b, t):
    dd = sum(a[i] * b[i] for i in range(4))
    if dd < 0:
        b, dd = tuple(-x for x in b), -dd
    if dd > 0.9995:
        q = tuple(a[i] + (b[i] - a[i]) * t for i in range(4))
    else:
        th = math.acos(dd)
        s0, s1 = math.sin((1 - t) * th) / math.sin(th), math.sin(t * th) / math.sin(th)
        q = tuple(a[i] * s0 + b[i] * s1 for i in range(4))
    n = math.sqrt(sum(x * x for x in q))
    return tuple(x / n for x in q)


def bezier(p0, c, p1, t):
    return add(add(mul(p0, (1 - t) ** 2), mul(c, 2 * (1 - t) * t)), mul(p1, t * t))


def pose_misturada(f, k):
    """corpo: k=0 guarda de combate, k=1 idle desarmado (rotação local de todos os ossos, dedos inclusive)."""
    pose = APE.get_anim_pose_at_frame(comb, f % max(1, n_comb), OPC)
    if k > 0:
        pd = APE.get_anim_pose_at_frame(des, f % max(1, n_des), OPC)
        for o in ossos:
            A = APE.get_bone_pose(pose, o, unreal.AnimPoseSpaces.LOCAL)
            D = APE.get_bone_pose(pd, o, unreal.AnimPoseSpaces.LOCAL)
            q = slerp(qt(A.rotation), qt(D.rotation), k)
            APE.set_bone_pose(pose, unreal.Transform(A.translation + (D.translation - A.translation) * k,
                                                     unreal.Quat(q[0], q[1], q[2], q[3]).rotator(), A.scale3d), o,
                              unreal.AnimPoseSpaces.LOCAL)
    return pose


def costas(pose):
    """mão no encaixe das costas (posição e rotação) e direção de 'puxar para fora' da bainha."""
    B = APE.get_bone_pose(pose, osso_costas, unreal.AnimPoseSpaces.WORLD)
    Wb = unreal.MathLibrary.compose_transforms(costas_t, B)
    Hc = unreal.MathLibrary.compose_transforms(unreal.MathLibrary.invert_transform(mao_t), Wb)
    centro = vt(Wb.transform_location(centro_l))
    G = vt(Hc.translation)
    return G, qt(Hc.rotation), unit(sub(G, centro))


def resolver(pose, T, qH):
    """IK de dois ossos: mão em T com rotação de mundo qH; devolve rotações locais (braço, antebraço, mão)."""
    C = APE.get_bone_pose(pose, CLAV, unreal.AnimPoseSpaces.WORLD)
    U = APE.get_bone_pose(pose, UP, unreal.AnimPoseSpaces.WORLD)
    L = APE.get_bone_pose(pose, LO, unreal.AnimPoseSpaces.WORLD)
    H = APE.get_bone_pose(pose, HAND, unreal.AnimPoseSpaces.WORLD)
    S, E, W = vt(U.translation), vt(L.translation), vt(H.translation)
    qU, qL, qC = qt(U.rotation), qt(L.rotation), qt(C.rotation)
    a, b = norm(sub(E, S)), norm(sub(W, E))
    dvec = sub(T, S)
    dd = min(norm(dvec), a + b - 0.5)
    u = unit(dvec)
    # cotovelo para fora e para cima (braço indo às costas por cima do ombro)
    fora = unit(sub(S, vt(C.translation)))
    polo = add(E, add(mul(fora, 15.0), (0.0, 0.0, 12.0)))
    pp = sub(polo, S)
    pp = sub(pp, mul(u, dot(pp, u)))
    p = unit(pp)
    cosA = max(-1.0, min(1.0, (a * a + dd * dd - b * b) / (2 * a * dd)))
    E2 = add(S, add(mul(u, a * cosA), mul(p, a * math.sqrt(max(0.0, 1 - cosA * cosA)))))
    T2 = add(S, mul(u, dd))
    dU = entre(sub(E, S), sub(E2, S))
    qU2 = qmul(dU, qU)
    dL = entre(qrot(dU, sub(W, E)), sub(T2, E2))
    qL2 = qmul(dL, qmul(dU, qL))
    return qmul(qinv(qC), qU2), qmul(qinv(qU2), qL2), qmul(qinv(qL2), qH), norm(sub(T2, T))


def gerar(nome, N, corpo_k, alvo_mao):
    caminho = PASTA + nome
    if EAL.does_asset_exist(caminho):
        EAL.delete_asset(caminho)
    seq = EAL.duplicate_asset(COMBATE, caminho)
    if not seq:
        r['erros'].append('não criou ' + caminho)
        return None
    ctrl = seq.controller
    ctrl.open_bracket(unreal.Text(nome), False)
    if n_comb > N:
        ctrl.resize_number_of_frames(unreal.FrameNumber(N), unreal.FrameNumber(N), unreal.FrameNumber(n_comb), False)
    keys = {o: ([], [], []) for o in ossos}
    falta = []
    for f in range(N):
        t = f / FPS
        pose = pose_misturada(f, corpo_k(t))
        res = alvo_mao(t, f, pose)
        loc = {}
        if res:
            T, qH = res
            lu, ll, lh, erro = resolver(pose, T, qH)
            loc = {UP: lu, LO: ll, HAND: lh}
            falta.append(round(erro, 1))
        for o in ossos:
            lt = APE.get_bone_pose(pose, o, unreal.AnimPoseSpaces.LOCAL)
            q = loc.get(o, qt(lt.rotation))
            keys[o][0].append(lt.translation)
            keys[o][1].append(unreal.Quat(q[0], q[1], q[2], q[3]))
            keys[o][2].append(lt.scale3d)
    for o, (pos, rot, esc) in keys.items():
        ctrl.set_bone_track_keys(o, pos, rot, esc, False)
    ctrl.close_bracket(False)
    EAL.save_asset(caminho, False)
    s2 = EAL.load_asset(caminho)
    med = []
    for f in range(0, N, 3):
        pose = APE.get_anim_pose_at_time(s2, f / FPS, OPC)
        Hh = vt(APE.get_bone_pose(pose, HAND, unreal.AnimPoseSpaces.WORLD).translation)
        G, _, _ = costas(pose)
        med.append([round(f / FPS, 2), round(norm(sub(Hh, G)), 1)])
    r[nome] = {'quadros': unreal.AnimationLibrary.get_num_frames(s2), 'duracao': round(s2.get_play_length(), 2),
               'mao_ate_cabo_cm': med, 'braco_nao_alcanca_cm_max': max(falta) if falta else 0}
    return s2


# ------------------------------------------------------------------ GUARDAR (1,4 s, engate 0,62)
def corpo_guardar(t):
    return suave((t - 0.72) / (1.25 - 0.72)) if t > 0.72 else 0.0


ref = {}


def mao_guardar(t, f, pose):
    G, qHc, fora = costas(pose)
    Hp = APE.get_bone_pose(pose, HAND, unreal.AnimPoseSpaces.WORLD)
    W, qW = vt(Hp.translation), qt(Hp.rotation)
    S = vt(APE.get_bone_pose(pose, UP, unreal.AnimPoseSpaces.WORLD).translation)
    C = vt(APE.get_bone_pose(pose, CLAV, unreal.AnimPoseSpaces.WORLD).translation)
    lateral = unit(sub(S, C))
    acima = add(G, mul(fora, 35.0))                       # espada já alinhada, 35 cm para fora da bainha
    if t <= 0.05:
        return None
    if t <= 0.40:                                         # arco por fora do ombro
        k = suave((t - 0.05) / 0.35)
        if 'W0' not in ref:
            ref['W0'], ref['q0'] = W, qW
        ctrl = add(S, add(mul(lateral, 28.0), (0.0, 0.0, 30.0)))
        return bezier(ref['W0'], ctrl, acima, k), slerp(ref['q0'], qHc, suave((t - 0.05) / 0.30))
    if t <= 0.62:                                         # desliza pelo eixo até encaixar
        return add(G, mul(fora, 35.0 * (1 - suave((t - 0.40) / 0.22)))), qHc
    if t <= 0.72:                                         # segura no engate
        return G, qHc
    if t <= 1.25:                                         # solta e volta em arco ao lado do corpo
        k = suave((t - 0.72) / 0.53)
        ctrl = add(S, add(mul(lateral, 25.0), (0.0, 0.0, -10.0)))
        T = bezier(G, ctrl, W, k)
        return T, slerp(qHc, qW, k)
    return None


# ------------------------------------------------------------------ SACAR (1,0 s, pega 0,40)
def corpo_sacar(t):
    return 1.0 - (suave((t - 0.40) / 0.60) if t > 0.40 else 0.0)


ref2 = {}


def mao_sacar(t, f, pose):
    G, qHc, fora = costas(pose)
    Hp = APE.get_bone_pose(pose, HAND, unreal.AnimPoseSpaces.WORLD)
    W, qW = vt(Hp.translation), qt(Hp.rotation)
    S = vt(APE.get_bone_pose(pose, UP, unreal.AnimPoseSpaces.WORLD).translation)
    C = vt(APE.get_bone_pose(pose, CLAV, unreal.AnimPoseSpaces.WORLD).translation)
    lateral = unit(sub(S, C))
    if t <= 0.40:                                         # vai em arco até o cabo
        k = suave(t / 0.40)
        if 'W0' not in ref2:
            ref2['W0'], ref2['q0'] = W, qW
        ctrl = add(S, add(mul(lateral, 25.0), (0.0, 0.0, 25.0)))
        return bezier(ref2['W0'], ctrl, G, k), slerp(ref2['q0'], qHc, suave(t / 0.35))
    if t <= 0.55:                                         # puxa pelo eixo para fora da bainha
        return add(G, mul(fora, 35.0 * suave((t - 0.40) / 0.15))), qHc
    k = suave((t - 0.55) / 0.45)                          # arco para a frente até a guarda de combate
    if 'P1' not in ref2:
        ref2['P1'] = add(G, mul(fora, 35.0))
    ctrl = add(S, add(mul(lateral, 30.0), (0.0, 0.0, 20.0)))
    return bezier(ref2['P1'], ctrl, W, k), slerp(qHc, qW, k)


gerar('A_Kael_guardar_espada_v5', 42, corpo_guardar, mao_guardar)
gerar('A_Kael_sacar_espada', 30, corpo_sacar, mao_sacar)
print('SACAR_GUARDAR ' + json.dumps(r, ensure_ascii=False))
