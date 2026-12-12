"""Animações de espada do Kael criadas no projeto (Python do sistema, numpy) — keyframes de corpo inteiro com IK.
    python Tools/Animacao/golpes_kael.py [nome ...]
Entrada: Data/Combate/kael_rig.json (pose de referência do kael_rig e encaixe da espada, exportados do editor) e
         Data/Combate/DT_Attacks.csv (tempos de cada golpe: preparação, ativo, recuperação).
Saída:   Data/Combate/anims/<nome>.json  (60 fps; por osso: rotação local em quatérnio x,y,z,w e posição local)
         importadas por Tools/Animacao/importar_anims.py como /Game/EclipseZero/Animations/Kael/Espada/A_Kael_<nome>.

Como cada pose é descrita (espaço da malha: frente = +Y, esquerda = +X, cima = +Z, cm):
- quadril: deslocamento e giros (yaw para a direita do personagem = positivo), repartidos pela coluna;
- mão direita: posição-alvo + direção da LÂMINA (a mão é orientada para a lâmina apontar para lá; eixo da lâmina na mão =
  direção do centro da espada no encaixe) + polo do cotovelo; braço por IK de dois ossos;
- mão esquerda: posição-alvo + polo (guarda, equilíbrio, empurrão);
- pés plantados por IK (passo opcional); cabeça compensa parte do giro do tronco (olhar para o alvo).
Entre poses-chave: interpolação suave (Catmull-Rom nas posições, slerp nas direções) com aceleração no golpe.
"""
import csv
import json
import math
import os
import sys

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DADOS = os.path.join(RAIZ, 'Data', 'Combate')
SAI = os.path.join(DADOS, 'anims')
FPS = 60
PAI = {'root': None, 'pelvis': 'root', 'spine_01': 'pelvis', 'spine_02': 'spine_01', 'spine_03': 'spine_02',
       'clavicle_l': 'spine_03', 'upperarm_l': 'clavicle_l', 'lowerarm_l': 'upperarm_l', 'hand_l': 'lowerarm_l',
       'clavicle_r': 'spine_03', 'upperarm_r': 'clavicle_r', 'lowerarm_r': 'upperarm_r', 'hand_r': 'lowerarm_r',
       'neck_01': 'spine_03', 'head': 'neck_01', 'thigh_l': 'pelvis', 'calf_l': 'thigh_l', 'foot_l': 'calf_l',
       'ball_l': 'foot_l', 'thigh_r': 'pelvis', 'calf_r': 'thigh_r', 'foot_r': 'calf_r', 'ball_r': 'foot_r'}


# ------------------------------------------------------------------ quatérnios (x, y, z, w), mesma convenção da UE
def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])


def qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def qrot(q, v):
    p = np.array([v[0], v[1], v[2], 0.0])
    return qmul(qmul(q, p), qinv(q))[:3]


def qeixo(eixo, graus):
    e = np.asarray(eixo, float)
    e = e / np.linalg.norm(e)
    a = math.radians(graus) / 2
    return np.array([e[0] * math.sin(a), e[1] * math.sin(a), e[2] * math.sin(a), math.cos(a)])


def qentre(u, v):
    """Menor rotação que leva a direção u à direção v."""
    u = u / np.linalg.norm(u)
    v = v / np.linalg.norm(v)
    c = np.dot(u, v)
    if c < -0.9999:
        o = np.cross(u, [1, 0, 0])
        if np.linalg.norm(o) < 1e-3:
            o = np.cross(u, [0, 1, 0])
        return qeixo(o, 180)
    x = np.cross(u, v)
    q = np.array([x[0], x[1], x[2], 1 + c])
    return q / np.linalg.norm(q)


def qbase(m):
    """Matriz de rotação 3×3 (colunas = eixos) -> quatérnio."""
    t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        q = [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        q = [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    else:
        s = math.sqrt(1 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        q = [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def qalinhar(a_loc, b_loc, a_dest, b_dest):
    """Rotação que leva a direção local a_loc para a_dest e, o quanto der, b_loc para b_dest."""
    def base(a, b):
        a = a / np.linalg.norm(a)
        c = np.cross(a, b)
        c = c / np.linalg.norm(c)
        b2 = np.cross(c, a)
        return np.stack([a, b2, c], 1)
    return qbase(base(np.asarray(a_dest, float), np.asarray(b_dest, float)) @ base(np.asarray(a_loc, float), np.asarray(b_loc, float)).T)


def norm(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


# ------------------------------------------------------------------ esqueleto
class Rig:
    def __init__(self):
        d = json.load(open(os.path.join(DADOS, 'kael_rig.json'), encoding='utf-8'))
        self.ordem = [o['nome'] for o in d['ossos']]
        self.lt = {o['nome']: np.array(o['t']) for o in d['ossos']}
        self.lq = {o['nome']: np.array(o['q']) for o in d['ossos']}
        self.cq, self.ct = {}, {}
        for n in self.ordem:
            p = PAI[n]
            if p is None:
                self.cq[n], self.ct[n] = self.lq[n], self.lt[n]
            else:
                self.cq[n] = qmul(self.cq[p], self.lq[n])
                self.ct[n] = self.ct[p] + qrot(self.cq[p], self.lt[n])
        a = d['arma']['weapon_hand_transform']
        self.lamina_na_mao = norm(a['t'])          # do punho para o centro da espada, no espaço da mão
        self.comp = {n: np.linalg.norm(self.lt[n]) for n in self.ordem}


R = None


def ik2(a, comp1, comp2, alvo, polo):
    d = alvo - a
    dist = np.clip(np.linalg.norm(d), 1e-3, (comp1 + comp2) * 0.999)
    dn = d / np.linalg.norm(d)
    ca = np.clip((comp1 ** 2 + dist ** 2 - comp2 ** 2) / (2 * comp1 * dist), -1, 1)
    p = polo - a
    p = p - dn * np.dot(p, dn)
    p = p / (np.linalg.norm(p) + 1e-6)
    cotovelo = a + dn * comp1 * ca + p * comp1 * math.sqrt(1 - ca * ca)
    return cotovelo, a + dn * dist


# ------------------------------------------------------------------ pose -> ossos
GUARDA = dict(quadril=[0, -3, -7], yaw=18, incl=6, lado=0,
              mao=[-20, 38, 112], lamina=[0.15, 0.75, 0.64], cotovelo=[-60, -10, 100],
              mao_e=[12, 30, 112], cotovelo_e=[45, -10, 95],
              pe_e=[14, 18, 8.5], pe_d=[-16, -18, 8.5], cabeca=0.7)


def resolver(p):
    """Pose descrita -> rotações locais (quatérnios) e posições locais de todos os ossos."""
    cq, ct = {}, {}
    out = {}
    yaw, incl, lado = p['yaw'], p['incl'], p['lado']
    giro_quadril = qmul(qeixo([0, 0, 1], -yaw * 0.45), qeixo([1, 0, 0], incl * 0.3))
    for n in R.ordem:
        pai = PAI[n]
        pq = cq.get(pai, np.array([0, 0, 0, 1.0]))
        pt = ct.get(pai, np.zeros(3))
        lt = R.lt[n].copy()
        if n == 'root':
            q = R.cq[n]
        elif n == 'pelvis':
            q = qmul(giro_quadril, R.cq[n])
        elif n.startswith('spine'):
            k = {'spine_01': 0.2, 'spine_02': 0.4, 'spine_03': 0.4}[n]
            gir = qmul(qeixo([0, 0, 1], -yaw * 0.55 * k / 1.0), qmul(qeixo([1, 0, 0], incl * 0.7 * k), qeixo([0, 1, 0], lado * k)))
            q = qmul(gir, cq[pai]) if False else qmul(qmul(gir, qmul(cq[pai], qinv(R.cq[pai]))), R.cq[n])
        elif n in ('neck_01', 'head'):
            comp = qeixo([0, 0, 1], yaw * p['cabeca'] * 0.5)          # devolve parte do giro: olha para a frente
            q = qmul(qmul(comp, qmul(cq[pai], qinv(R.cq[pai]))), R.cq[n])
        elif n.startswith('clavicle'):
            q = qmul(qmul(cq[pai], qinv(R.cq[pai])), R.cq[n])
        else:
            q = None
        if n == 'pelvis':
            t = R.ct[n] + np.array(p['quadril'], float)
        else:
            t = pt + qrot(pq, lt)
        if q is not None:
            cq[n], ct[n] = q, t
            continue
        # braços e pernas por IK (o osso de cima é resolvido junto com o de baixo e a ponta)
        if n in ('upperarm_r', 'upperarm_l', 'thigh_l', 'thigh_r'):
            lado_s = n[-1]
            if n.startswith('upperarm'):
                baixo, ponta = 'lowerarm_' + lado_s, 'hand_' + lado_s
                alvo = np.array(p['mao'] if lado_s == 'r' else p['mao_e'], float)
                polo = np.array(p['cotovelo'] if lado_s == 'r' else p['cotovelo_e'], float)
            else:
                baixo, ponta = 'calf_' + lado_s, 'foot_' + lado_s
                alvo = np.array(p['pe_' + ('d' if lado_s == 'r' else 'e')], float) + np.array([0, 0, 0])
                alvo = alvo + qrot(R.cq['foot_' + lado_s], R.lt['ball_' + lado_s]) * 0 + (R.ct['foot_' + lado_s] - R.ct['foot_' + lado_s])
                polo = t + np.array([0, 60, -20])
            c1, c2 = R.comp[baixo], R.comp[ponta]
            cot, pon = ik2(t, c1, c2, alvo, polo)
            # osso de cima: aponta para o cotovelo (eixo Z local)
            eixo_rest = qrot(qmul(qmul(pq, qinv(R.cq[pai])), R.cq[n]), [0, 0, 1])
            q1 = qmul(qentre(eixo_rest, cot - t), qmul(qmul(pq, qinv(R.cq[pai])), R.cq[n]))
            cq[n], ct[n] = q1, t
            q2r = qmul(q1, R.lq[baixo])
            q2 = qmul(qentre(qrot(q2r, [0, 0, 1]), pon - cot), q2r)
            cq[baixo], ct[baixo] = q2, cot
            q3r = qmul(q2, R.lq[ponta])
            if ponta == 'hand_r':
                ante = norm(pon - cot)
                q3 = qalinhar(R.lamina_na_mao, [0, 0, 1], norm(p['lamina']), ante)
            elif ponta == 'hand_l':
                q3 = q3r
            else:                                    # pé: mantém a orientação de repouso (chão), com o giro do passo
                q3 = qmul(qeixo([0, 0, 1], -yaw * 0.25), R.cq[ponta])
            cq[ponta], ct[ponta] = q3, pon
            continue
        if n in cq:
            continue
        if n.startswith('ball'):
            cq[n], ct[n] = qmul(cq[pai], R.lq[n]), t
            continue
        cq[n], ct[n] = qmul(pq, R.lq[n]), t
    for n in R.ordem:
        pai = PAI[n]
        if pai is None:
            lq, lt = R.lq[n], R.lt[n]
        else:
            lq = qmul(qinv(cq[pai]), cq[n])
            lt = qrot(qinv(cq[pai]), ct[n] - ct[pai])
        if n not in ('pelvis', 'root'):
            lt = R.lt[n]
        if lq[3] < 0:
            lq = -lq
        out[n] = (lq, lt)
    return out, cq, ct


# ------------------------------------------------------------------ interpolação de poses-chave
def misturar(a, b, t):
    p = {}
    for k in a:
        va, vb = a[k], b[k]
        if isinstance(va, (list, tuple, np.ndarray)) and k in ('lamina',):
            u, v = norm(va), norm(vb)
            om = math.acos(np.clip(np.dot(u, v), -1, 1))
            if om < 1e-4:
                p[k] = u
            else:
                p[k] = (math.sin((1 - t) * om) * u + math.sin(t * om) * v) / math.sin(om)
        elif isinstance(va, (list, tuple, np.ndarray)):
            p[k] = np.array(va, float) * (1 - t) + np.array(vb, float) * t
        else:
            p[k] = va * (1 - t) + vb * t
    return p


def suave(t, tipo):
    if tipo == 'golpe':                   # rápido no meio (o corte), assenta no fim
        return 1 - (1 - t) ** 3 if t > 0.25 else 0.5 * (t / 0.25) ** 2 * 0.25 * 2
    if tipo == 'linear':
        return t
    return t * t * (3 - 2 * t)


def pose(**k):
    p = {kk: (list(v) if isinstance(v, (list, tuple)) else v) for kk, v in GUARDA.items()}
    p.update(k)
    return p


def amostrar(chaves, duracao):
    """chaves: [(fração do tempo, pose, tipo de transição até ela)] -> quadros."""
    n = max(int(round(duracao * FPS)), 2)
    n += n % 2          # número PAR de quadros a 60 fps: a compressão da UE reamostra a 30 fps (meio quadro = assert)
    quadros = []
    for i in range(n + 1):
        f = i / n
        for j in range(len(chaves) - 1):
            f0, p0, _ = chaves[j]
            f1, p1, tipo = chaves[j + 1]
            if f0 <= f <= f1:
                t = 0 if f1 == f0 else (f - f0) / (f1 - f0)
                quadros.append(misturar(p0, p1, suave(t, tipo)))
                break
    return quadros


# ------------------------------------------------------------------ os golpes
def tempos(ataque):
    with open(os.path.join(DADOS, 'DT_Attacks.csv'), encoding='utf-8') as f:
        for linha in csv.DictReader(f):
            if linha['---'] == ataque:
                return float(linha['Windup']), float(linha['Active']), float(linha['Recovery'])
    raise KeyError(ataque)


def golpe(ataque, prep, ini_corte, impacto, fim_corte, extra=None):
    """Golpe padrão: guarda -> antecipação -> início do corte -> impacto -> fim (follow-through) -> recuperação -> guarda."""
    w, a, r = tempos(ataque)
    tot = w + a + r
    fw, fa = w / tot, (w + a) / tot
    ch = [(0.0, pose(), 'suave'),
          (fw * 0.85, prep, 'suave'),
          (fw, ini_corte, 'suave'),
          (fw + (fa - fw) * 0.5, impacto, 'golpe'),
          (fa, fim_corte, 'golpe'),
          (fa + (1 - fa) * 0.45, extra or misturar(fim_corte, pose(), 0.35), 'suave'),
          (1.0, pose(), 'suave')]
    return ch, tot


def definicoes():
    D = {}
    # corte horizontal da direita para a esquerda
    D['light1'] = golpe('light1',
        pose(yaw=45, incl=4, mao=[-48, -6, 138], lamina=[-0.85, -0.35, 0.4], cotovelo=[-60, -40, 120], quadril=[-4, -6, -8]),
        pose(yaw=30, mao=[-46, 20, 132], lamina=[-0.6, 0.7, 0.2], cotovelo=[-70, -20, 110]),
        pose(yaw=-5, incl=8, mao=[-6, 58, 128], lamina=[0.1, 1, 0.0], cotovelo=[-45, 10, 100], quadril=[2, 4, -9]),
        pose(yaw=-45, incl=8, mao=[40, 28, 124], lamina=[0.9, 0.2, -0.15], cotovelo=[0, 30, 95], mao_e=[30, -10, 115], quadril=[5, 4, -9]))
    # corte horizontal da esquerda para a direita (revés)
    D['light2'] = golpe('light2',
        pose(yaw=-45, incl=4, mao=[38, 22, 132], lamina=[0.9, 0.1, 0.3], cotovelo=[5, 20, 110], quadril=[4, -4, -8]),
        pose(yaw=-30, mao=[30, 46, 128], lamina=[0.6, 0.75, 0.1], cotovelo=[-10, 20, 100]),
        pose(yaw=0, incl=8, mao=[-8, 58, 126], lamina=[-0.15, 1, -0.05], cotovelo=[-50, 0, 100], quadril=[0, 4, -9]),
        pose(yaw=45, incl=6, mao=[-52, 14, 122], lamina=[-0.9, -0.1, -0.15], cotovelo=[-75, -20, 100], quadril=[-4, 2, -9]))
    # diagonal descendente (de cima à direita para baixo à esquerda)
    D['light3'] = golpe('light3',
        pose(yaw=35, incl=-4, mao=[-38, 10, 175], lamina=[-0.45, -0.3, 0.85], cotovelo=[-60, -20, 150], quadril=[-3, -6, -6]),
        pose(yaw=25, incl=0, mao=[-30, 30, 168], lamina=[-0.3, 0.6, 0.75], cotovelo=[-60, 0, 140]),
        pose(yaw=-5, incl=14, mao=[0, 55, 125], lamina=[0.35, 0.85, -0.4], cotovelo=[-45, 10, 105], quadril=[1, 6, -12]),
        pose(yaw=-35, incl=18, mao=[30, 34, 92], lamina=[0.6, 0.3, -0.75], cotovelo=[-5, 30, 95], mao_e=[25, -15, 105], quadril=[3, 6, -14]))
    # diagonal ascendente (de baixo à esquerda para cima à direita)
    D['uppercut'] = golpe('uppercut',
        pose(yaw=-30, incl=16, mao=[24, 30, 88], lamina=[0.5, 0.2, -0.85], cotovelo=[-15, 20, 100], quadril=[2, 2, -16]),
        pose(yaw=-20, incl=12, mao=[12, 45, 95], lamina=[0.3, 0.7, -0.65], cotovelo=[-30, 20, 100], quadril=[2, 4, -15]),
        pose(yaw=10, incl=0, mao=[-16, 52, 140], lamina=[-0.2, 0.7, 0.7], cotovelo=[-60, 5, 120], quadril=[0, 4, -4]),
        pose(yaw=35, incl=-10, mao=[-36, 18, 180], lamina=[-0.4, -0.1, 0.9], cotovelo=[-65, -10, 150], quadril=[-2, 2, 0]))
    # estocada: recolhe e estende à frente, passo do pé da frente
    D['thrust'] = golpe('thrust',
        pose(yaw=30, incl=0, mao=[-26, -2, 125], lamina=[-0.05, 1, 0.05], cotovelo=[-60, -40, 110], quadril=[-2, -10, -10]),
        pose(yaw=25, incl=4, mao=[-24, 10, 125], lamina=[0, 1, 0.02], cotovelo=[-60, -30, 110], quadril=[-2, -6, -11]),
        pose(yaw=10, incl=14, mao=[-10, 72, 128], lamina=[0, 1, 0.0], cotovelo=[-40, 20, 120], mao_e=[22, -20, 110], quadril=[0, 14, -14], pe_e=[14, 40, 8.5]),
        pose(yaw=8, incl=16, mao=[-8, 76, 126], lamina=[0.02, 1, -0.03], cotovelo=[-40, 25, 118], mao_e=[25, -22, 110], quadril=[0, 16, -15], pe_e=[14, 42, 8.5]),
        pose(yaw=12, incl=8, mao=[-14, 50, 122], lamina=[0.05, 0.95, 0.2], quadril=[0, 6, -10], pe_e=[14, 30, 8.5]))
    # golpe vertical (de cima para baixo)
    D['slam'] = golpe('slam',
        pose(yaw=10, incl=-14, mao=[-12, 2, 195], lamina=[0.0, -0.45, 0.9], cotovelo=[-50, -10, 170], mao_e=[10, 5, 190], cotovelo_e=[40, -10, 165], quadril=[0, -6, 0]),
        pose(yaw=8, incl=-10, mao=[-10, 18, 192], lamina=[0, 0.4, 0.92], cotovelo=[-50, 0, 165], mao_e=[5, 20, 185], quadril=[0, -4, -2]),
        pose(yaw=0, incl=22, mao=[-6, 62, 112], lamina=[0, 0.6, -0.8], cotovelo=[-40, 20, 110], mao_e=[4, 52, 112], cotovelo_e=[35, 20, 105], quadril=[0, 10, -20]),
        pose(yaw=0, incl=30, mao=[-6, 58, 72], lamina=[0, 0.3, -0.95], cotovelo=[-40, 25, 95], mao_e=[4, 50, 78], cotovelo_e=[35, 25, 90], quadril=[0, 12, -26]))
    # pesado: diagonal ampla com muita preparação
    D['heavy'] = golpe('heavy',
        pose(yaw=60, incl=-6, mao=[-46, -24, 170], lamina=[-0.6, -0.6, 0.5], cotovelo=[-60, -50, 140], mao_e=[20, 20, 140], quadril=[-6, -12, -10]),
        pose(yaw=50, incl=0, mao=[-48, 4, 168], lamina=[-0.6, 0.3, 0.75], cotovelo=[-65, -25, 140], quadril=[-6, -8, -11]),
        pose(yaw=0, incl=18, mao=[-2, 62, 120], lamina=[0.45, 0.85, -0.3], cotovelo=[-45, 10, 105], quadril=[0, 10, -16], pe_e=[14, 28, 8.5]),
        pose(yaw=-55, incl=24, mao=[42, 26, 84], lamina=[0.7, 0.2, -0.7], cotovelo=[5, 25, 95], mao_e=[30, -20, 110], quadril=[6, 10, -18], pe_e=[14, 28, 8.5]))
    # carregado: segura atrás e libera um corte horizontal forte
    D['charged'] = golpe('charged',
        pose(yaw=70, incl=4, mao=[-44, -36, 128], lamina=[-0.5, -0.85, 0.1], cotovelo=[-50, -60, 115], quadril=[-6, -14, -14]),
        pose(yaw=55, incl=6, mao=[-50, -10, 128], lamina=[-0.9, 0.2, 0.1], cotovelo=[-70, -35, 115], quadril=[-6, -8, -14]),
        pose(yaw=-5, incl=10, mao=[-4, 62, 124], lamina=[0.15, 1, 0.0], cotovelo=[-45, 10, 100], quadril=[2, 8, -14], pe_e=[14, 30, 8.5]),
        pose(yaw=-65, incl=12, mao=[46, 20, 120], lamina=[0.9, -0.2, -0.1], cotovelo=[5, 30, 95], mao_e=[25, -25, 112], quadril=[6, 8, -14], pe_e=[14, 30, 8.5]))
    # revés: corte horizontal amplo da esquerda, girando o tronco
    D['reverse'] = golpe('reverse',
        pose(yaw=-60, incl=4, mao=[36, -6, 140], lamina=[0.6, -0.7, 0.3], cotovelo=[0, -10, 120], quadril=[6, -8, -9]),
        pose(yaw=-45, mao=[40, 26, 134], lamina=[0.9, 0.3, 0.2], cotovelo=[5, 10, 115]),
        pose(yaw=5, incl=8, mao=[-6, 60, 128], lamina=[-0.2, 1, 0.0], cotovelo=[-45, 5, 100], quadril=[0, 4, -10]),
        pose(yaw=60, incl=6, mao=[-50, -4, 126], lamina=[-0.8, -0.55, -0.1], cotovelo=[-70, -30, 105], quadril=[-6, 0, -10]))
    # corte do vazio: horizontal largo e baixo, braço estendido (lança a onda)
    D['wave'] = golpe('wave',
        pose(yaw=50, incl=10, mao=[-50, -10, 110], lamina=[-0.9, -0.3, 0.0], cotovelo=[-60, -40, 105], quadril=[-4, -6, -16]),
        pose(yaw=40, incl=12, mao=[-54, 20, 108], lamina=[-0.7, 0.7, -0.05], cotovelo=[-70, -15, 100], quadril=[-4, -2, -17]),
        pose(yaw=0, incl=16, mao=[-4, 70, 110], lamina=[0.1, 1, -0.05], cotovelo=[-40, 20, 105], quadril=[0, 8, -18], pe_e=[14, 32, 8.5]),
        pose(yaw=-50, incl=16, mao=[52, 30, 108], lamina=[0.95, 0.2, -0.1], cotovelo=[5, 40, 100], mao_e=[25, -25, 108], quadril=[4, 8, -18], pe_e=[14, 32, 8.5]))
    # giro: o corpo dá uma volta inteira com a lâmina estendida (o giro do corpo vem da cápsula no jogo; aqui, do quadril)
    w, a, r = tempos('spin')
    tot = w + a + r
    fw, fa = w / tot, (w + a) / tot
    base = dict(incl=10, mao=[-56, 30, 118], lamina=[-0.85, 0.5, -0.1], cotovelo=[-70, 0, 105], mao_e=[30, -10, 120], quadril=[0, 0, -14])
    ch = [(0.0, pose(), 'suave'), (fw, pose(yaw=40, **base), 'suave')]
    for i, ang in enumerate((-40, -120, -200, -280, -320)):
        ch.append((fw + (fa - fw) * (i + 1) / 5, pose(yaw=ang, **base), 'linear'))
    ch += [(fa + (1 - fa) * 0.5, pose(yaw=-340, incl=6), 'suave'), (1.0, pose(yaw=-360), 'suave')]
    D['spin'] = (ch, tot)
    # finalização: salta o peso para a frente, ergue a espada e crava
    w, a, r = tempos('finisher')
    tot = w + a + r
    fw, fa = w / tot, (w + a) / tot
    D['finisher'] = ([(0.0, pose(), 'suave'),
                      (fw * 0.5, pose(yaw=40, incl=-8, mao=[-40, -10, 150], lamina=[-0.7, -0.5, 0.4], cotovelo=[-60, -40, 130], quadril=[-4, -10, -16]), 'suave'),
                      (fw, pose(yaw=5, incl=-18, mao=[-10, 10, 205], lamina=[0, -0.2, 1], cotovelo=[-45, -10, 180], mao_e=[8, 10, 200], cotovelo_e=[40, -10, 175], quadril=[0, -4, 4]), 'suave'),
                      (fw + (fa - fw) * 0.5, pose(yaw=0, incl=26, mao=[-6, 66, 110], lamina=[0, 0.55, -0.83], cotovelo=[-40, 25, 110], mao_e=[4, 56, 112], quadril=[0, 16, -24], pe_e=[14, 40, 8.5]), 'golpe'),
                      (fa, pose(yaw=0, incl=34, mao=[-4, 60, 62], lamina=[0, 0.2, -0.98], cotovelo=[-40, 30, 90], mao_e=[4, 52, 68], quadril=[0, 18, -32], pe_e=[14, 42, 8.5]), 'golpe'),
                      (fa + (1 - fa) * 0.6, pose(yaw=0, incl=20, mao=[-6, 50, 80], lamina=[0, 0.4, -0.9], quadril=[0, 10, -24], pe_e=[14, 36, 8.5]), 'suave'),
                      (1.0, pose(), 'suave')], tot)
    # guarda de combate (laço de 2 s, respiração e balanço leve da lâmina)
    D['guarda'] = ([(0.0, pose(), 'suave'),
                    (0.5, pose(quadril=[0, -3, -8.2], mao=[-20, 38, 111], lamina=[0.18, 0.75, 0.62], incl=7), 'suave'),
                    (1.0, pose(), 'suave')], 2.0)
    # esquiva para trás e dash para a frente (o deslocamento vem da cápsula no jogo)
    D['esquiva'] = ([(0.0, pose(), 'suave'),
                     (0.25, pose(incl=-10, quadril=[0, -14, -22], mao=[-24, 20, 110], lamina=[0.2, 0.6, 0.77], mao_e=[20, 25, 120], pe_e=[14, 4, 8.5], pe_d=[-16, -40, 8.5]), 'suave'),
                     (0.6, pose(incl=-6, quadril=[0, -20, -18], mao=[-22, 24, 112], pe_e=[14, -6, 8.5], pe_d=[-16, -44, 8.5]), 'suave'),
                     (1.0, pose(), 'suave')], 0.45)
    D['dash'] = ([(0.0, pose(), 'suave'),
                  (0.2, pose(incl=24, quadril=[0, 10, -20], mao=[-26, -10, 110], lamina=[-0.1, -0.7, 0.7], cotovelo=[-50, -40, 110], mao_e=[22, -20, 105], pe_e=[14, 40, 8.5], pe_d=[-16, -36, 8.5]), 'suave'),
                  (0.7, pose(incl=20, quadril=[0, 12, -18], mao=[-26, -6, 112], lamina=[-0.1, -0.7, 0.7], pe_e=[14, 36, 8.5], pe_d=[-16, -30, 8.5]), 'suave'),
                  (1.0, pose(), 'suave')], 0.3)
    D.update(poderes())
    return D


def fases(prep, carga, lanc, pos):
    """Frações do tempo no fim de cada fase dos poderes (preparação, carregamento, lançamento) e a duração total."""
    tot = prep + carga + lanc + pos
    return prep / tot, (prep + carga) / tot, (prep + carga + lanc) / tot, tot


def poderes():
    """Conjurações dos PODERES DO KAEL (refinamento AAA, 2026-11-29): uma animação por poder no tempo exato das 4 fases
    (preparação, carregamento, lançamento, pós-efeito) do UEZAbilityComponent; a mão ESQUERDA é a mão da magia."""
    D = {}
    # Corte Arcano (rápido 0,25 + 0,35 + 0,25 + 0,9): mira com a mão esquerda, espada sobe sobre o ombro carregando,
    # corte diagonal com passo e o fim do golpe seguro antes de voltar à guarda
    a, b, c, tot = fases(0.25, 0.35, 0.25, 0.9)
    D['poder_corte'] = ([
        (0.0, pose(), 'suave'),
        (a, pose(yaw=35, incl=2, quadril=[-3, -8, -10], mao=[-40, 0, 120], lamina=[-0.6, -0.5, 0.6], cotovelo=[-70, -30, 110], mao_e=[20, 46, 126], cotovelo_e=[45, 0, 112]), 'suave'),
        (a + (b - a) * 0.5, pose(yaw=52, incl=-2, quadril=[-5, -10, -12], mao=[-42, -8, 168], lamina=[-0.4, -0.5, 0.75], cotovelo=[-66, -30, 146], mao_e=[22, 50, 130], cotovelo_e=[46, 4, 114]), 'suave'),
        (b, pose(yaw=60, incl=-4, quadril=[-5, -11, -13], mao=[-42, -12, 176], lamina=[-0.35, -0.5, 0.8], cotovelo=[-65, -30, 150], mao_e=[24, 52, 132], cotovelo_e=[46, 4, 116]), 'suave'),
        (b + (c - b) * 0.35, pose(yaw=-8, incl=16, quadril=[0, 10, -16], mao=[0, 64, 118], lamina=[0.4, 0.85, -0.35], cotovelo=[-45, 10, 105], mao_e=[26, 10, 112], pe_e=[14, 32, 8.5]), 'golpe'),
        (c, pose(yaw=-52, incl=20, quadril=[5, 10, -18], mao=[44, 26, 86], lamina=[0.75, 0.2, -0.65], cotovelo=[5, 25, 95], mao_e=[28, -18, 108], pe_e=[14, 32, 8.5]), 'golpe'),
        (c + (1 - c) * 0.45, pose(yaw=-38, incl=12, quadril=[3, 6, -14], mao=[36, 30, 96], lamina=[0.6, 0.4, -0.5], cotovelo=[0, 25, 98], mao_e=[26, -12, 110], pe_e=[14, 26, 8.5]), 'suave'),
        (1.0, pose(), 'suave')], tot)
    # Lâmina Dimensional (carregado 0,45 + 0,7 + 0,35 + 1,2): lâmina deitada atrás, a mão esquerda corre pela lâmina
    # (carga), agacha e treme; varredura larga com passo, braços estendidos na direção do lançamento
    a, b, c, tot = fases(0.45, 0.7, 0.35, 1.2)
    D['poder_lamina'] = ([
        (0.0, pose(), 'suave'),
        (a, pose(yaw=55, incl=6, quadril=[-4, -8, -14], mao=[-50, -4, 118], lamina=[-0.85, -0.45, 0.25], cotovelo=[-62, -40, 105], mao_e=[-12, 30, 122], cotovelo_e=[30, -10, 105]), 'suave'),
        (a + (b - a) * 0.45, pose(yaw=68, incl=10, quadril=[-6, -12, -20], mao=[-48, -24, 112], lamina=[-0.58, -0.8, 0.12], cotovelo=[-55, -55, 100], mao_e=[-30, 12, 120], cotovelo_e=[22, -20, 100]), 'suave'),
        (a + (b - a) * 0.75, pose(yaw=73, incl=11, quadril=[-6, -12, -21], mao=[-47, -28, 111], lamina=[-0.52, -0.84, 0.08], cotovelo=[-55, -56, 100], mao_e=[-33, 6, 119], cotovelo_e=[22, -22, 100]), 'suave'),
        (b, pose(yaw=76, incl=12, quadril=[-6, -13, -22], mao=[-46, -31, 110], lamina=[-0.5, -0.86, 0.05], cotovelo=[-54, -57, 99], mao_e=[-35, 4, 118], cotovelo_e=[22, -22, 100]), 'suave'),
        (b + (c - b) * 0.4, pose(yaw=0, incl=14, quadril=[0, 10, -18], mao=[-4, 70, 112], lamina=[0.1, 1, -0.05], cotovelo=[-40, 20, 105], mao_e=[30, 20, 115], cotovelo_e=[45, 0, 105], pe_e=[14, 34, 8.5]), 'golpe'),
        (c, pose(yaw=-60, incl=14, quadril=[5, 10, -18], mao=[54, 28, 110], lamina=[0.95, 0.15, -0.1], cotovelo=[8, 40, 100], mao_e=[26, -24, 110], pe_e=[14, 34, 8.5]), 'golpe'),
        (c + (1 - c) * 0.4, pose(yaw=-50, incl=10, quadril=[4, 6, -14], mao=[48, 32, 112], lamina=[0.9, 0.35, 0.0], cotovelo=[5, 35, 102], mao_e=[26, -20, 112], pe_e=[14, 28, 8.5]), 'suave'),
        (1.0, pose(), 'suave')], tot)
    # Explosão Arcana (carregado forte 0,6 + 1,0 + 0,5 + 1,6): espada erguida com as duas mãos e base larga; a carga
    # afunda o corpo; crava a espada de ponta no chão à frente, fica agachado e levanta devagar
    a, b, c, tot = fases(0.6, 1.0, 0.5, 1.6)
    largo = dict(pe_e=[24, 14, 8.5], pe_d=[-26, -14, 8.5])
    D['poder_explosao'] = ([
        (0.0, pose(), 'suave'),
        (a, pose(yaw=5, incl=-10, quadril=[0, -4, -8], mao=[-8, 8, 196], lamina=[0, 0.05, 1], cotovelo=[-45, -10, 170], mao_e=[8, 8, 192], cotovelo_e=[42, -10, 168], **largo), 'suave'),
        (a + (b - a) * 0.5, pose(yaw=0, incl=-12, quadril=[0, -6, -15], mao=[-6, 10, 200], lamina=[0, 0.1, 1], cotovelo=[-44, -8, 172], mao_e=[6, 10, 198], cotovelo_e=[42, -8, 170], **largo), 'suave'),
        (b, pose(yaw=0, incl=-14, quadril=[0, -6, -19], mao=[-6, 12, 205], lamina=[0, 0.15, 0.99], cotovelo=[-44, -8, 176], mao_e=[6, 12, 203], cotovelo_e=[42, -8, 174], **largo), 'suave'),
        (b + (c - b) * 0.45, pose(yaw=0, incl=30, quadril=[0, 12, -34], mao=[-6, 58, 70], lamina=[0, 0.25, -0.97], cotovelo=[-40, 30, 95], mao_e=[4, 52, 74], cotovelo_e=[35, 30, 90], pe_e=[24, 30, 8.5], pe_d=[-26, -20, 8.5]), 'golpe'),
        (c, pose(yaw=0, incl=34, quadril=[0, 14, -40], mao=[-6, 56, 60], lamina=[0, 0.15, -0.99], cotovelo=[-40, 32, 88], mao_e=[4, 50, 64], cotovelo_e=[35, 32, 84], pe_e=[24, 30, 8.5], pe_d=[-26, -20, 8.5]), 'golpe'),
        (c + (1 - c) * 0.45, pose(yaw=0, incl=26, quadril=[0, 10, -30], mao=[-6, 52, 72], lamina=[0, 0.2, -0.98], cotovelo=[-40, 28, 95], mao_e=[4, 46, 76], cotovelo_e=[35, 28, 92], pe_e=[22, 26, 8.5], pe_d=[-24, -18, 8.5]), 'suave'),
        (1.0, pose(), 'suave')], tot)
    # Avanço Dimensional (rápido 0,2 + 0,1 + 0,15 + 0,8): arrancada inclinada (o herói some no lançamento) e pouso
    # agachado no destino, levantando para a guarda
    a, b, c, tot = fases(0.2, 0.1, 0.15, 0.8)
    arranca = dict(incl=24, quadril=[0, 10, -22], mao=[-26, -14, 108], lamina=[-0.1, -0.75, 0.65], cotovelo=[-50, -40, 105], mao_e=[22, -10, 100], cotovelo_e=[40, -20, 95], pe_e=[14, 36, 8.5], pe_d=[-16, -36, 8.5])
    D['poder_avanco'] = ([
        (0.0, pose(), 'suave'),
        (a, pose(**arranca), 'suave'),
        (b, pose(**dict(arranca, incl=28, quadril=[0, 13, -26])), 'suave'),
        (c, pose(incl=20, quadril=[0, 6, -28], mao=[-30, 30, 102], lamina=[-0.2, 0.7, 0.65], cotovelo=[-55, 0, 100], mao_e=[24, 28, 98], cotovelo_e=[45, 0, 95], pe_e=[18, 22, 8.5], pe_d=[-20, -26, 8.5]), 'suave'),
        (c + (1 - c) * 0.35, pose(incl=14, quadril=[0, 4, -20], mao=[-28, 34, 106], lamina=[-0.15, 0.72, 0.65], mao_e=[22, 30, 104], pe_e=[16, 20, 8.5], pe_d=[-18, -22, 8.5]), 'suave'),
        (1.0, pose(), 'suave')], tot)
    # Retorno à Aurora (especial 0,8 + 1,6 + 0,6): crava a espada de ponta à frente, as duas mãos no punho (concentração);
    # na carga se ergue; no lançamento a mão esquerda sobe para o céu e ele some no portal
    a, b, c, tot = fases(0.8, 1.6, 0.6, 0.0001)
    concentra = dict(yaw=0, incl=10, quadril=[0, 0, -8], mao=[-4, 36, 102], lamina=[0, 0.12, -0.99], cotovelo=[-38, 12, 100], mao_e=[6, 36, 106], cotovelo_e=[36, 12, 100], pe_e=[16, 10, 8.5], pe_d=[-18, -10, 8.5])
    D['poder_retorno'] = ([
        (0.0, pose(), 'suave'),
        (a, pose(**concentra), 'suave'),
        (a + (b - a) * 0.5, pose(**dict(concentra, incl=5, quadril=[0, 0, -5], mao=[-4, 36, 106], mao_e=[6, 36, 110])), 'suave'),
        (b, pose(**dict(concentra, incl=2, quadril=[0, 0, -3], mao=[-4, 36, 108], mao_e=[6, 36, 112])), 'suave'),
        (b + (1 - b) * 0.6, pose(**dict(concentra, incl=-6, quadril=[0, 0, -2], mao=[-4, 36, 108], mao_e=[30, 20, 182], cotovelo_e=[45, 0, 152])), 'suave'),
        (1.0, pose(**dict(concentra, incl=-6, quadril=[0, 0, -2], mao=[-4, 36, 108], mao_e=[32, 20, 186], cotovelo_e=[45, 0, 156])), 'suave')], tot)
    # chegada em Aurora: aparece ajoelhado com a espada cravada e se levanta para a guarda
    D['poder_chegada'] = ([
        (0.0, pose(incl=22, quadril=[0, 6, -38], mao=[-4, 44, 74], lamina=[0, 0.15, -0.99], cotovelo=[-40, 20, 90], mao_e=[6, 44, 78], cotovelo_e=[36, 20, 86], pe_e=[16, 26, 8.5], pe_d=[-18, -24, 8.5]), 'suave'),
        (0.35, pose(incl=18, quadril=[0, 5, -32], mao=[-4, 42, 82], lamina=[0, 0.15, -0.99], cotovelo=[-40, 18, 92], mao_e=[6, 42, 86], cotovelo_e=[36, 18, 88], pe_e=[16, 24, 8.5], pe_d=[-18, -22, 8.5]), 'suave'),
        (1.0, pose(), 'suave')], 1.2)
    return D


def main():
    global R
    R = Rig()
    os.makedirs(SAI, exist_ok=True)
    D = definicoes()
    pedidos = sys.argv[1:] or list(D)
    resumo = {}
    for nome in pedidos:
        chaves, dur = D[nome]
        quadros = amostrar(chaves, dur)
        trilhas = {n: {'q': [], 't': []} for n in R.ordem}
        pontas = []
        for p in quadros:
            ossos, cq, ct = resolver(p)
            for n, (q, t) in ossos.items():
                trilhas[n]['q'].append([round(float(v), 6) for v in q])
                trilhas[n]['t'].append([round(float(v), 4) for v in t])
            ponta = ct['hand_r'] + qrot(cq['hand_r'], R.lamina_na_mao) * 95.0
            pontas.append([round(float(v), 1) for v in ponta])
        json.dump({'nome': nome, 'fps': FPS, 'quadros': len(quadros), 'duracao': (len(quadros) - 1) / FPS, 'trilhas': trilhas,
                   'ponta_da_lamina': pontas}, open(os.path.join(SAI, nome + '.json'), 'w'))
        resumo[nome] = [len(quadros), round(dur, 3)]
    print(json.dumps(resumo))


if __name__ == '__main__':
    main()
