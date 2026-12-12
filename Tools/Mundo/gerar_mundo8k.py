"""Mundo expandido (×4 nos lados) pelo mapa artístico do usuário (Python do sistema, fora da Unreal; numpy + Pillow):
    python Tools/Mundo/gerar_mundo8k.py

Medidas (significado verificado em gerar_relevo.py): o tamanho de uma região é o LADO linear da sua grade de zonas
(colunas × lado da zona, linhas × lado da zona), em metros; ×4 = lados ×4 (área ×16). Ex.: Velmora 5 zonas de
105,4 m = 527 m -> 2.108 m; Carmesin 237 -> 948 m. A paisagem passa de 2.017 m (1 m/quad) para 8.128 m
(32 componentes × 127 quads × 2 m). Nada é esticado: é um terreno novo, gerado nesta resolução.

Geografia: Docs/Referencias/Mundo/mapa_artistico.webp (costa, rios, neve, floresta, deserto, terras sombrias) com
ESCALA ÚNICA nos dois eixos (S m por pixel da arte): a geometria não é deformada para "corrigir" a perspectiva da
ilustração; a projeção do mapa da interface é tratada à parte (Data/Mundo8k/layout.json -> 'projecao_mapa').
Regiões do original (nomes e grades preservados) ancoradas nos lugares equivalentes da arte (ESTADO_ATUAL.md):
asterion=montanha de gelo, aurora=noroeste, velmora=floresta oeste, lagoa=porto oeste, carmesin=centro,
obsidiano=fortaleza nordeste, ruinas=leste, cidademorta=extremo leste, seraph=deserto sudeste, metropole=vila sudoeste,
nexus=portal ao norte do centro, nexuszero=terras sombrias.

Saídas em Data/Mundo8k/: relevo.r16 (uint16, 4065², ZScale 300 -> 2,34375 cm por unidade, 32768 = 0 m),
layout.json, pesos_<camada>.png (0..255 por camada de material), relevo_previa.png, mapa_regioes.png.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ler_mapa_artistico import ARTE, classificar  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from perfil_mundo import perfil  # noqa: E402
PERFIL = perfil()                      # 'mundo=20k' gera o mundo grande; sem argumento, o de 8 km (Tools/Mundo/perfil_mundo.py)
SAI = os.path.join(RAIZ, *PERFIL['dados'].split('/'))
COMP, QS, QUAD = PERFIL['componentes'], 127, PERFIL['quad_m']
N = COMP * QS + 1                      # 8k: 4065 amostras por lado; 20k: 6605
MEIO = (N - 1) // 2
LADO_M = (N - 1) * QUAD                # 8k: 8128 m; 20k: 19812 m
FATOR = PERFIL['fator']                # 8k: ×4 nos lados; 20k: ×9,75
S = PERFIL['s']                        # m por pixel da arte (igual nos dois eixos)
CENTRO_ARTE = (862.0, 462.0)
ZSCALE = 300.0
CM_POR_UNIDADE = ZSCALE / 128.0
ANCORAS = {                             # centro inicial de cada região, em pixel da arte (x, y), distribuído à mão
    # sem sobreposição e perto do lugar equivalente da arte (a escala única deixa a ilha estreita no norte-sul)
    'asterion': (680, 140), 'aurora': (250, 250), 'velmora': (520, 600), 'lagoa': (180, 560),
    'carmesin': (880, 360), 'nexus': (560, 270), 'obsidiano': (1225, 175), 'ruinas': (1235, 405),
    'cidademorta': (1520, 545), 'seraph': (1085, 690), 'metropole': (190, 740), 'nexuszero': (1420, 300),
}
CIDADES = {'carmesin', 'aurora', 'lagoa', 'metropole', 'nexus', 'cidademorta', 'ruinas', 'nexuszero'}
TERRA_MIN = {'aurora': 0.85, 'velmora': 0.6}
# rios principais traçados sobre a arte (pixels), da nascente à foz; lago gelado da montanha
RIOS = {
    'rio_da_montanha': [(700, 205), (725, 290), (705, 380), (690, 462), (640, 500), (560, 505), (450, 490),
                        (330, 472), (240, 470), (140, 478), (60, 485)],
    'rio_do_sul': [(690, 505), (760, 545), (800, 605), (790, 680), (775, 760), (768, 830)],
    'rio_sombrio': [(1060, 245), (1030, 330), (985, 420), (915, 480), (850, 530), (800, 600)],
}
LAGOS = {'lago_gelado': ((690, 140), 260.0)}
ARTE_CLIMA = {'asterion': 'neve', 'obsidiano': 'sombrio', 'nexuszero': 'sombrio', 'ruinas': 'sombrio',
              'cidademorta': 'devastado', 'seraph': 'deserto', 'velmora': 'floresta', 'aurora': 'campo',
              'lagoa': 'costa', 'metropole': 'campo', 'carmesin': 'campo', 'nexus': 'campo'}


# ---------------------------------------------------------------- utilidades
def eixo():
    return (np.arange(N, dtype=np.float32) - MEIO) * QUAD          # metros


def borrar(m, raio_m, fator=4):
    """Desfoque gaussiano rápido: reduz, borra no PIL e volta por interpolação bilinear."""
    n = m.shape[0] // fator
    pequeno = Image.fromarray(np.clip(m * 255, 0, 255).astype(np.uint8)).resize((n, n), Image.BILINEAR)
    pequeno = pequeno.filter(ImageFilter.GaussianBlur(max(raio_m / (QUAD * fator), 0.5)))
    grande = pequeno.resize((m.shape[1], m.shape[0]), Image.BILINEAR)
    return np.asarray(grande).astype(np.float32) / 255.0


def borrar_f(m, raio_m, fator=8):
    """Desfoque de um campo float (metros): reduz, 3 passadas de média móvel (≈ gaussiana) e volta (bilinear)."""
    n = m.shape[0] // fator
    p = np.asarray(Image.fromarray(m.astype(np.float32), 'F').resize((n, n), Image.BILINEAR)).astype(np.float64)
    r = max(int(raio_m / (QUAD * fator) / 1.7), 1)
    for eixo_ in (0, 1):
        for _ in range(3):
            c = np.cumsum(np.pad(p, [(r + 1, r) if a == eixo_ else (0, 0) for a in (0, 1)], mode='edge'), axis=eixo_)
            p = (np.take(c, range(2 * r + 1, c.shape[eixo_]), axis=eixo_) - np.take(c, range(0, c.shape[eixo_] - 2 * r - 1), axis=eixo_)) / (2 * r + 1)
    return np.asarray(Image.fromarray(p.astype(np.float32), 'F').resize((m.shape[1], m.shape[0]), Image.BILINEAR))


def ruido(seed, escala_m):
    rng = np.random.default_rng(seed)
    esc = escala_m / QUAD
    g = int(N / esc) + 3
    grade = rng.uniform(-1, 1, (g, g)).astype(np.float32)
    t = np.arange(N, dtype=np.float32) / esc
    i = np.floor(t).astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    a = grade[i][:, i] * (1 - f)[None, :] + grade[i][:, i + 1] * f[None, :]
    b = grade[i + 1][:, i] * (1 - f)[None, :] + grade[i + 1][:, i + 1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def suave(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def amostrar_arte(m_arte):
    """Máscara da arte (H×W, 0..1) -> grade do mundo (bilinear, escala S igual nos dois eixos)."""
    H, W = m_arte.shape
    e = eixo()
    ax = CENTRO_ARTE[0] + e / S
    ay = CENTRO_ARTE[1] + e / S
    x0 = np.clip(np.floor(ax).astype(int), 0, W - 2)
    y0 = np.clip(np.floor(ay).astype(int), 0, H - 2)
    fx = np.clip(ax - x0, 0, 1).astype(np.float32)
    fy = np.clip(ay - y0, 0, 1).astype(np.float32)
    dx = ((ax >= 0) & (ax < W - 1)).astype(np.float32)
    dy = ((ay >= 0) & (ay < H - 1)).astype(np.float32)
    a = m_arte[y0][:, x0] * (1 - fx)[None, :] + m_arte[y0][:, x0 + 1] * fx[None, :]
    b = m_arte[y0 + 1][:, x0] * (1 - fx)[None, :] + m_arte[y0 + 1][:, x0 + 1] * fx[None, :]
    return (a * (1 - fy)[:, None] + b * fy[:, None]) * dy[:, None] * dx[None, :]


def arte_para_mundo(px, py):
    return ((px - CENTRO_ARTE[0]) * S, (py - CENTRO_ARTE[1]) * S)


# ---------------------------------------------------------------- máscaras da arte
def mascaras():
    im = Image.open(ARTE).convert('RGB')
    W, H = im.size
    c = classificar(im)
    terra = (~c['agua']).astype(np.uint8) * 255
    terra = np.asarray(Image.fromarray(terra).filter(ImageFilter.GaussianBlur(3))) > 127
    # componentes: ilha principal + ilhotas que não encostam na borda (nuvens/logo/legenda encostam)
    from collections import deque
    rot = np.zeros((H, W), np.int32)
    info = {}
    k = 0
    for y0 in range(0, H, 2):
        for x0 in range(0, W, 2):
            if terra[y0, x0] and not rot[y0, x0]:
                k += 1
                q = deque([(y0, x0)])
                rot[y0, x0] = k
                n, borda = 0, False
                while q:
                    y, x = q.popleft()
                    n += 1
                    borda |= y < 3 or x < 3 or y > H - 4 or x > W - 4
                    for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                        if 0 <= yy < H and 0 <= xx < W and terra[yy, xx] and not rot[yy, xx]:
                            rot[yy, xx] = k
                            q.append((yy, xx))
                info[k] = (n, borda)
    maior = max(info, key=lambda i: info[i][0])
    ilha = np.isin(rot, [i for i, (n, b) in info.items() if i == maior or (not b and n > 150)])
    for x0, y0, x1, y1 in ((20, 20, 440, 150), (1470, 20, 1655, 250), (20, 730, 190, 900), (1290, 890, W, H)):
        ilha[y0:y1, x0:x1] = False
    agua_dentro = c['agua'] & (np.asarray(Image.fromarray(ilha.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(25))) > 216)
    xs = np.arange(W)[None, :]
    ys = np.arange(H)[:, None]
    leste = (xs > 930).astype(np.float32)
    sul = (ys > 520).astype(np.float32)

    def m(a, raio):
        im2 = Image.fromarray((a.astype(np.float32) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(raio))
        return np.asarray(im2).astype(np.float32) / 255.0

    ilhaf = ilha.astype(np.float32)
    return {
        'ilha': amostrar_arte(m(ilha, 1.5)),
        'rio': amostrar_arte(m(agua_dentro, 1.0)),
        'neve': amostrar_arte(m(c['neve'] & ilha, 6)),
        'verde': amostrar_arte(m(c['verde'] & ilha, 6)),
        'deserto': amostrar_arte(m((c['deserto'] & ilha) * (xs > 800) * sul, 8)),
        'sombrio': amostrar_arte(m((c['escuro'] | c['lava']) & ilha, 6) * leste * (1 - sul * (xs < 1250))),
        'lava': amostrar_arte(m(c['lava'] & ilha, 2)),
        'ilha_arte': ilhaf,
    }


# ---------------------------------------------------------------- layout das regiões
def layout(ilha):
    antigo = json.load(open(os.path.join(RAIZ, 'Data', 'Mundo', 'layout.json'), encoding='utf-8'))
    regs = {}
    for k, A in antigo['regioes'].items():
        cx, cy = arte_para_mundo(*ANCORAS[k])
        regs[k] = {'nome': A['nome'], 'centro': [cx, cy], 'tam': [A['tam'][0] * FATOR, A['tam'][1] * FATOR],
                   'lado_m': A['lado_m'] * FATOR, 'hub': A['hub'], 'tam_original_m': A['tam'],
                   'ancora_arte': list(ANCORAS[k]), 'clima': ARTE_CLIMA.get(k, 'campo')}
    au = antigo['fixos']['aurora']
    cx, cy = arte_para_mundo(*ANCORAS['aurora'])
    regs['aurora'] = {'nome': 'Cidade da Aurora', 'centro': [cx, cy], 'tam': [au['tam'][0] * FATOR, au['tam'][1] * FATOR],
                      'lado_m': None, 'hub': 'aurora', 'tam_original_m': au['tam'], 'ancora_arte': list(ANCORAS['aurora']),
                      'clima': 'campo', 'cidade_construida': True}
    # tabela de áreas (integral) da ilha numa grade de 8 m: fração de terra de um retângulo em O(1)
    PASSO = 8.0
    n = int(LADO_M / PASSO)
    peq = np.asarray(Image.fromarray((ilha > 0.5).astype(np.uint8) * 255).resize((n, n), Image.BILINEAR)).astype(np.float64) / 255
    integ = np.zeros((n + 1, n + 1))
    integ[1:, 1:] = peq.cumsum(0).cumsum(1)

    def em_terra(c, t):
        x0 = int(np.clip((c[0] - t[0] / 2 + LADO_M / 2) / PASSO, 0, n))
        x1 = int(np.clip((c[0] + t[0] / 2 + LADO_M / 2) / PASSO, 0, n))
        y0 = int(np.clip((c[1] - t[1] / 2 + LADO_M / 2) / PASSO, 0, n))
        y1 = int(np.clip((c[1] + t[1] / 2 + LADO_M / 2) / PASSO, 0, n))
        area_total = max((t[0] / PASSO) * (t[1] / PASSO), 1)
        s = integ[y1, x1] - integ[y0, x1] - integ[y1, x0] + integ[y0, x0]
        return s / area_total

    folga = 90.0

    def sobreposicao(k, c):
        A = regs[k]
        tot = 0.0
        for b, B in regs.items():
            if b == k:
                continue
            ox = (A['tam'][0] + B['tam'][0]) / 2 + folga - abs(c[0] - B['centro'][0])
            oy = (A['tam'][1] + B['tam'][1]) / 2 + folga - abs(c[1] - B['centro'][1])
            if ox > 0 and oy > 0:
                tot += ox * oy
        return tot

    def custo(k, c):
        A = regs[k]
        alvo = arte_para_mundo(*A['ancora_arte'])
        falta = max(0.0, TERRA_MIN.get(k, 0.75) - em_terra(c, A['tam']))
        return 3.0 * sobreposicao(k, c) + 2e3 * falta * (A['tam'][0] + A['tam'][1]) + 2.0 * math.dist(c, alvo)

    # maiores primeiro; busca local em passos decrescentes, várias rodadas
    ordem = sorted(regs, key=lambda k: -regs[k]['tam'][0] * regs[k]['tam'][1])
    for passo in (100, 50, 25, 12):
        for _ in range(6):
            for k in ordem:
                c = regs[k]['centro']
                melhor, mc = custo(k, c), list(c)
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                    c2 = [c[0] + dx * passo, c[1] + dy * passo]
                    v = custo(k, c2)
                    if v < melhor:
                        melhor, mc = v, c2
                regs[k]['centro'] = mc
    for k, A in regs.items():
        A['em_terra'] = round(em_terra(A['centro'], A['tam']), 2)
        A['sobreposicao_m2'] = round(sobreposicao(k, A['centro']))
        A['desvio_da_arte_m'] = round(math.dist(A['centro'], arte_para_mundo(*A['ancora_arte'])))
    for A in regs.values():
        A['centro'] = [round(v, 1) for v in A['centro']]
        A['origem_cm'] = [round((A['centro'][0] - A['tam'][0] / 2) * 100), round((A['centro'][1] - A['tam'][1] / 2) * 100)]
    return regs


# ---------------------------------------------------------------- relevo
def ret(cx, cy, w, h, queda, X, Y):
    dx = np.maximum(np.abs(X - cx) - w / 2, 0)
    dy = np.maximum(np.abs(Y - cy) - h / 2, 0)
    return suave(1 - np.sqrt(dx * dx + dy * dy) / queda)


def estrada(p0, p1, larg, queda, X, Y):
    ax, ay = p0
    vx, vy = p1[0] - ax, p1[1] - ay
    L2 = vx * vx + vy * vy
    t = np.clip(((X - ax) * vx + (Y - ay) * vy) / L2, 0, 1)
    d = np.hypot(X - (ax + t * vx), Y - (ay + t * vy))
    return suave(1 - (d - larg / 2) / queda), t


def penhasco_norte(X, Y):
    """Borda do planalto do norte (a linha das cachoeiras da arte), y em função de x, em metros do mundo."""
    pts = [(60, 455), (300, 470), (450, 478), (560, 475), (700, 470), (860, 468), (1000, 430)]
    px = np.array([arte_para_mundo(x, 0)[0] for x, _ in pts])
    py = np.array([arte_para_mundo(0, y)[1] for _, y in pts])
    yl = np.interp(X[0], px, py)[None, :] + 90.0 * ruido(307, 700) + 30.0 * ruido(311, 160)
    lim_x = arte_para_mundo(1000, 0)[0]
    dentro = suave((lim_x - X) / 300.0)
    return suave((yl - Y) / 110.0) * dentro         # 1 ao norte da linha irregular, cai em ~110 m (penhasco)


def main():
    os.makedirs(SAI, exist_ok=True)
    M = mascaras()
    e = eixo()
    X, Y = np.meshgrid(e, e)
    ilha = M['ilha']
    print('máscaras ok; ilha %.1f km²' % (ilha.sum() * QUAD * QUAD / 1e6))
    regs = layout(ilha)
    # terra sob as regiões: forma arredondada de borda irregular somada à ilha ANTES do relevo, para a costa ter
    # praia/penhasco naturais onde uma região avança um pouco sobre o mar (sem lajes retangulares)
    borda = ruido(211, 300)
    for k, A in regs.items():
        dx = np.abs(X - A['centro'][0]) / (A['tam'][0] / 2 + 90.0)
        dy = np.abs(Y - A['centro'][1]) / (A['tam'][1] / 2 + 90.0)
        d = (dx ** 3 + dy ** 3) ** (1 / 3.0) + 0.07 * borda
        ilha = np.maximum(ilha, suave((1.03 - d) / 0.08))

    terra = suave((borrar_f(ilha, 8) - 0.2) / 0.6)
    interior = borrar_f(terra, 600)
    h = -45.0 + 50.0 * terra + 26.0 * interior * terra
    h += terra * (5.0 * ruido(11, 900) + 2.5 * ruido(23, 220) + 0.8 * ruido(37, 50))
    # planalto do norte (floresta, centro e Aurora) com penhasco das cachoeiras
    plat = penhasco_norte(X, Y) * terra
    h += 32.0 * plat
    # montanha de gelo: picos serrilhados
    neve = borrar_f(M['neve'], 160)        # float: máscara 8 bits × centenas de metros = degraus
    serra = 1 - np.abs(ruido(51, 700))
    serra2 = 1 - np.abs(ruido(57, 230))
    h += suave(neve * 2.4) * (180 + 380 * serra ** 2 + 90 * serra2 ** 3)
    # terras sombrias: acidentadas, com o vulcão da fortaleza
    somb = borrar_f(M['sombrio'], 200)
    h += suave(somb * 1.4) * (28 + 75 * (1 - np.abs(ruido(61, 500))) ** 2 + 18 * ruido(67, 120))
    vx, vy = arte_para_mundo(1185, 120)
    r = np.hypot(X - vx, Y - vy)
    cone = suave(1 - r / 1100.0) * 380 - suave(1 - r / 160.0) * 120
    h += cone * terra
    # deserto: dunas e mesas (torres de pedra da arte)
    des = borrar_f(M['deserto'], 160)
    dunas = 5.0 * np.sin((X * 0.8 + Y * 0.6) / 38.0 + 4 * ruido(71, 300)) + 3.0 * ruido(73, 140)
    mesas = suave((ruido(79, 260) - 0.45) / 0.08) * 34.0
    h += suave(des * 1.5) * (dunas + mesas)
    # rios: leito escavado (a água vem depois, com o plugin Water)
    rio = borrar_f(M['rio'], 6)
    h -= suave(rio * 1.5) * 7.0
    # costa: praias suaves; mar fundo longe da ilha
    h = np.where(terra < 0.05, np.minimum(h, -6.0 - 40.0 * (1 - borrar(ilha, 900))), h)

    # platôs das regiões e estradas
    platos = np.zeros_like(h)
    # regiões naturais primeiro e cidades por último: a transição longa de uma região natural vizinha
    # não pode levantar/abaixar o miolo plano de uma cidade
    for k in sorted(regs, key=lambda n: n in CIDADES):
        A = regs[k]
        # forma arredondada (superelipse) de borda irregular, transição de ~350 m: sem degraus retos
        dx = np.abs(X - A['centro'][0]) / (A['tam'][0] / 2 + 40.0)
        dy = np.abs(Y - A['centro'][1]) / (A['tam'][1] / 2 + 40.0)
        d = (dx ** 6 + dy ** 6) ** (1 / 6.0) + 0.05 * ruido(401 + len(k), 260)
        meia = 350.0 / (min(A['tam']) / 2)
        m = suave((1.0 + meia - d) / meia)
        platos = np.maximum(platos, m)
        dentro = m > 0.99
        alvo = float(np.median(h[dentro])) if dentro.any() else 6.0
        alvo = max(alvo, 4.0)
        A['altura_m'] = round(alvo, 1)
        if k in CIDADES:            # cidade: chão plano (ruas, praças, prédios)
            A['chao'] = 'plano'
            h = h * (1 - m) + (alvo + 0.25 * ruido(101 + len(k), 60)) * m
        else:                       # região natural: relevo suavizado (35 %), penhascos e rios continuam
            A['chao'] = 'suavizado'
            h = h * (1 - m) + (alvo + (h - alvo) * 0.35) * m
    estradas = []
    pontes = []

    # lagos: bacia rasa no lugar do lago da arte
    lagos = {}
    for nome, ((lx, ly), raio) in LAGOS.items():
        cx, cy = arte_para_mundo(lx, ly)
        d = np.hypot(X - cx, Y - cy)
        m = suave(1 - d / raio)
        fundo = float(np.median(h[d < raio])) - 6.0
        h = np.minimum(h, h * (1 - m) + (fundo + 6.0 * (1 - m) ** 2) * m)
        lagos[nome] = {'centro': [round(cx, 1), round(cy, 1)], 'raio_m': raio, 'superficie_m': round(fundo + 4.5, 1)}
    # rios: leito sempre descendo até o mar; largura cresce da nascente à foz; cachoeiras onde a queda é forte
    rios = {}
    RIO_PTS = []
    for nome, pts in RIOS.items():
        P = [arte_para_mundo(x, y) for x, y in pts]
        amost = []
        for (ax, ay), (bx, by) in zip(P[:-1], P[1:]):
            n = max(int(math.dist((ax, ay), (bx, by)) / 8.0), 1)
            for i in range(n):
                t = i / n
                amost.append((ax + (bx - ax) * t, ay + (by - ay) * t))
        amost.append(P[-1])
        def alt(x, y):
            c = int(np.clip(round(x / QUAD + MEIO), 0, N - 1))
            l = int(np.clip(round(y / QUAD + MEIO), 0, N - 1))
            return float(h[l, c])
        leito, z = [], 1e9
        for x, y in amost:
            z = min(z, alt(x, y) - 2.5)
            leito.append(z)
        leito = [max(b, -3.0) for b in leito]
        quedas = []
        for i in range(0, len(leito) - 8, 4):
            if leito[i] - leito[i + 8] > 12.0:
                quedas.append({'pos': [round(amost[i][0], 1), round(amost[i][1], 1)], 'altura_m': round(leito[i] - leito[i + 8], 1)})
        tot = len(amost)
        for i, ((x, y), b) in enumerate(zip(amost, leito)):
            larg = 18.0 + 40.0 * i / tot
            r0 = larg / 2 + 30.0
            c0 = int((x - r0) / QUAD + MEIO); c1 = int((x + r0) / QUAD + MEIO) + 1
            l0 = int((y - r0) / QUAD + MEIO); l1 = int((y + r0) / QUAD + MEIO) + 1
            c0, l0 = max(c0, 0), max(l0, 0)
            c1, l1 = min(c1, N), min(l1, N)
            if c0 >= c1 or l0 >= l1:
                continue
            d = np.hypot(X[l0:l1, c0:c1] - x, Y[l0:l1, c0:c1] - y)
            perfil = b + 3.0 * suave((d - larg / 2) / 30.0) ** 0.7 * 6.0      # margem sobe ~18 m em 30 m
            h[l0:l1, c0:c1] = np.minimum(h[l0:l1, c0:c1], np.where(d < r0, perfil, 1e9))
        pontos = [[round(x, 1), round(y, 1), round(b + 2.0, 2), round(18.0 + 40.0 * i / tot, 1)]
                  for i, ((x, y), b) in enumerate(zip(amost, leito)) if i % 10 == 0 or i == tot - 1]
        RIO_PTS.extend((x, y, 18.0 + 40.0 * i / tot) for i, (x, y) in enumerate(amost))
        rios[nome] = {'pontos_x_y_superficie_largura': pontos, 'comprimento_m': round(sum(
            math.dist(a, b) for a, b in zip(P[:-1], P[1:]))), 'cachoeiras': quedas}

    # ---- rede de caminhos: todas as regiões ligadas (árvore mínima + ligações curtas extras), rota A* pelo relevo
    G = 16.0
    ng = int(LADO_M // G)
    f = int(G / QUAD)
    hg = h[:ng * f, :ng * f].reshape(ng, f, ng, f).mean(axis=(1, 3))
    gy, gx = np.gradient(hg, G)
    incl = np.hypot(gx, gy)
    custo = 1.0 + 25.0 * np.clip(incl - 0.06, 0, None) + 300.0 * (incl > 0.30)
    custo[hg < 1.0] = np.inf                                   # mar
    riog = np.zeros((ng, ng), bool)
    for (x, y, w) in RIO_PTS:
        c, l = int((x + LADO_M / 2) / G), int((y + LADO_M / 2) / G)
        rr = int(w / 2 / G) + 1
        riog[max(l - rr, 0):l + rr + 1, max(c - rr, 0):c + rr + 1] = True
    custo[riog & np.isfinite(custo)] += 40.0                   # atravessar rio = ponte (caro, mas possível)
    for A in regs.values():                                    # dentro das regiões o caminho é preferido
        c0 = int((A['centro'][0] - A['tam'][0] / 2 + LADO_M / 2) / G)
        c1 = int((A['centro'][0] + A['tam'][0] / 2 + LADO_M / 2) / G)
        l0 = int((A['centro'][1] - A['tam'][1] / 2 + LADO_M / 2) / G)
        l1 = int((A['centro'][1] + A['tam'][1] / 2 + LADO_M / 2) / G)
        bloco = custo[l0:l1, c0:c1]
        bloco[np.isfinite(bloco)] *= 0.6

    import heapq

    def astar(a, b):
        sa = (int((a[1] + LADO_M / 2) / G), int((a[0] + LADO_M / 2) / G))
        sb = (int((b[1] + LADO_M / 2) / G), int((b[0] + LADO_M / 2) / G))
        dist = {sa: 0.0}
        veio = {}
        fila = [(0.0, sa)]
        viz = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.414), (-1, 1, 1.414), (1, -1, 1.414), (1, 1, 1.414)]
        while fila:
            _, u = heapq.heappop(fila)
            if u == sb:
                break
            du = dist[u]
            for dl, dc, dd in viz:
                v = (u[0] + dl, u[1] + dc)
                if not (0 <= v[0] < ng and 0 <= v[1] < ng):
                    continue
                cv = custo[v]
                if not np.isfinite(cv):
                    continue
                nd = du + dd * (cv + custo[u]) * 0.5
                if nd < dist.get(v, 1e18):
                    dist[v] = nd
                    veio[v] = u
                    hh = math.hypot(v[0] - sb[0], v[1] - sb[1])
                    heapq.heappush(fila, (nd + hh, v))
        if sb not in veio:
            return None
        cam = [sb]
        while cam[-1] != sa:
            cam.append(veio[cam[-1]])
        cam.reverse()
        return [((c + 0.5) * G - LADO_M / 2, (l + 0.5) * G - LADO_M / 2) for l, c in cam]

    nomes = list(regs)
    pares = sorted((math.dist(regs[a]['centro'], regs[b]['centro']), a, b)
                   for i, a in enumerate(nomes) for b in nomes[i + 1:])
    grupo = {n: n for n in nomes}

    def raiz(n):
        while grupo[n] != n:
            n = grupo[n]
        return n
    ligacoes = []
    for d, a, b in pares:                                      # árvore mínima (Kruskal)
        if raiz(a) != raiz(b):
            grupo[raiz(a)] = raiz(b)
            ligacoes.append((a, b))
    extras = [(a, b) for d, a, b in pares if (a, b) not in ligacoes and d < 2600][:6]
    ligacoes += extras
    MC = np.zeros_like(h)
    TC = np.zeros_like(h)

    def alt(x, y):
        return float(h[int(np.clip(round(y / QUAD + MEIO), 0, N - 1)), int(np.clip(round(x / QUAD + MEIO), 0, N - 1))])

    rio_arr = np.array(RIO_PTS) if RIO_PTS else np.zeros((0, 3))
    for a, b in ligacoes:
        cam = astar(regs[a]['centro'], regs[b]['centro'])
        if not cam:
            estradas.append({'de': a, 'para': b, 'erro': 'sem rota por terra'})
            continue
        for _ in range(3):                                     # Chaikin: curvas suaves
            novo = [cam[0]]
            for p0, p1 in zip(cam[:-1], cam[1:]):
                novo += [(0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1]),
                         (0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1])]
            novo.append(cam[-1])
            cam = novo
        dens = []
        for p0, p1 in zip(cam[:-1], cam[1:]):
            n = max(int(math.dist(p0, p1) / 4.0), 1)
            dens += [(p0[0] + (p1[0] - p0[0]) * t / n, p0[1] + (p1[1] - p0[1]) * t / n) for t in range(n)]
        dens.append(cam[-1])
        dens_a = np.array(dens)
        perfil = np.array([alt(x, y) for x, y in dens])
        if len(rio_arr):
            dd = np.hypot(dens_a[:, None, 0] - rio_arr[None, :, 0], dens_a[:, None, 1] - rio_arr[None, :, 1])
            sobre_rio = (dd < rio_arr[None, :, 2] / 2 + 6.0).any(axis=1)
        else:
            sobre_rio = np.zeros(len(dens), bool)
        # o perfil ignora os leitos dos rios (vira ponte) e é suavizado numa janela de ~80 m (rampa suave)
        idx = np.arange(len(perfil))
        if sobre_rio.any() and (~sobre_rio).any():
            perfil[sobre_rio] = np.interp(idx[sobre_rio], idx[~sobre_rio], perfil[~sobre_rio])
        k = 21
        perfil = np.convolve(np.pad(perfil, k // 2, mode='edge'), np.ones(k) / k, mode='valid')
        perfil = np.maximum(perfil, 2.0)
        i = 0
        while i < len(dens):                                   # pontes: trechos contínuos sobre rio
            if sobre_rio[i]:
                j = i
                while j + 1 < len(dens) and sobre_rio[j + 1]:
                    j += 1
                p0, p1 = dens[max(i - 3, 0)], dens[min(j + 3, len(dens) - 1)]
                pontes.append({'de': [round(p0[0], 1), round(p0[1], 1)], 'para': [round(p1[0], 1), round(p1[1], 1)],
                               'altura_m': round(float(perfil[i]), 1), 'estrada': '%s-%s' % (a, b)})
                i = j + 1
            else:
                i += 1
        for (x, y), z, rio_aqui in zip(dens[::2], perfil[::2], sobre_rio[::2]):
            if rio_aqui:
                continue
            r0 = 22.0
            c0 = max(int((x - r0) / QUAD + MEIO), 0)
            c1 = min(int((x + r0) / QUAD + MEIO) + 1, N)
            l0 = max(int((y - r0) / QUAD + MEIO), 0)
            l1 = min(int((y + r0) / QUAD + MEIO) + 1, N)
            d = np.hypot(X[l0:l1, c0:c1] - x, Y[l0:l1, c0:c1] - y)
            m = suave(1 - (d - 5.0) / 14.0)
            sub_m = MC[l0:l1, c0:c1]
            sub_t = TC[l0:l1, c0:c1]
            troca = m > sub_m
            sub_m[troca] = m[troca]
            sub_t[troca] = z
        estradas.append({'de': a, 'para': b,
                         'comprimento_m': round(sum(math.dist(p0, p1) for p0, p1 in zip(cam[:-1], cam[1:]))),
                         'pontos': [[round(x, 1), round(y, 1)] for x, y in cam[::6]] + [[round(cam[-1][0], 1), round(cam[-1][1], 1)]]})
    MC = MC * suave((h + 1.0) / 2.0)
    h = h * (1 - MC) + TC * MC
    CAMINHO = MC

    H = np.clip(np.round(32768 + h * 100.0 / CM_POR_UNIDADE), 0, 65535).astype('<u2')
    H.tofile(os.path.join(SAI, 'relevo.r16'))

    # pesos das camadas de material
    inclin = np.hypot(*np.gradient(h, QUAD))
    rocha = suave((inclin - 0.55) / 0.35)
    pesos = {
        'Neve': suave(neve * 1.4) * suave((h - 120) / 60),
        'Areia': np.maximum(suave(des * 1.5) + suave((3.0 - h) / 2.5), CAMINHO * 0.95),   # deserto, praias, fundo do mar e caminhos
        'Sombrio': suave(somb * 1.4),
        'Floresta': suave(borrar(M['verde'], 120) * 1.8),
        'Rocha': rocha,
    }
    pesos['Grama'] = np.clip(1 - sum(pesos.values()), 0, 1)
    # normaliza (soma 255 em cada ponto: mistura por peso da paisagem) e grava .png (conferência) e .r8 (importação)
    tot = sum(pesos.values()) + 1e-6
    q = {k: np.floor(v / tot * 255).astype(np.int32) for k, v in pesos.items()}
    q['Grama'] += 255 - sum(q.values())
    for nome, p in q.items():
        a = np.clip(p, 0, 255).astype(np.uint8)
        Image.fromarray(a).save(os.path.join(SAI, 'pesos_%s.png' % nome))
        a.tofile(os.path.join(SAI, 'pesos_%s.r8' % nome))
        pesos[nome] = a.astype(np.float32) / 255

    # prévia e mapa das regiões
    pq = 1016
    hp = np.asarray(Image.fromarray(h.astype(np.float32)).resize((pq, pq), Image.BILINEAR))
    gy, gx = np.gradient(hp)
    luz = np.clip(0.75 + (gx * -0.7 + gy * -0.7) * 0.08, 0.3, 1.3)
    cor = np.zeros((pq, pq, 3), np.float32)
    agua = hp < 0
    cor[agua] = (25, 60, 110)
    cores = {'Grama': (95, 140, 70), 'Floresta': (45, 95, 45), 'Areia': (215, 175, 110), 'Sombrio': (55, 45, 50),
             'Rocha': (120, 115, 105), 'Neve': (235, 240, 245)}
    terra_p = ~agua
    acum = np.zeros((pq, pq, 3), np.float32)
    soma = np.zeros((pq, pq), np.float32) + 1e-4
    for nome, rgb in cores.items():
        p = np.asarray(Image.fromarray((np.clip(pesos[nome], 0, 1) * 255).astype(np.uint8)).resize((pq, pq))).astype(np.float32) / 255
        acum += p[..., None] * np.array(rgb, np.float32)
        soma += p
    cor[terra_p] = (acum / soma[..., None])[terra_p] * luz[terra_p][..., None]
    img = Image.fromarray(np.clip(cor, 0, 255).astype(np.uint8))
    img.save(os.path.join(SAI, 'relevo_previa.png'))
    d = ImageDraw.Draw(img)
    esc = pq / LADO_M
    for k, A in regs.items():
        x0 = (A['centro'][0] - A['tam'][0] / 2 + LADO_M / 2) * esc
        y0 = (A['centro'][1] - A['tam'][1] / 2 + LADO_M / 2) * esc
        x1 = x0 + A['tam'][0] * esc
        y1 = y0 + A['tam'][1] * esc
        d.rectangle((x0, y0, x1, y1), outline=(255, 230, 0), width=2)
        d.text((x0 + 4, y0 + 3), k, fill=(255, 255, 255))
    img.save(os.path.join(SAI, 'mapa_regioes.png'))

    dist = {}
    nomes = list(regs)
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            dist['%s-%s' % (a, b)] = round(math.dist(regs[a]['centro'], regs[b]['centro']))
    saida = {
        'paisagem': {'lado_m': LADO_M, 'quad_m': QUAD, 'componentes': COMP, 'quads_por_componente': QS, 'amostras': N,
                     'zscale': ZSCALE, 'cm_por_unidade': CM_POR_UNIDADE, 'centro_cm': [0, 0, 0]},
        'fator_expansao': FATOR, 'arte_m_por_pixel': S, 'centro_arte_px': CENTRO_ARTE,
        'projecao_mapa': {'nota': 'A arte é oblíqua (achatada norte-sul); o mapa da interface usa a vista de cima do '
                                  'terreno (mapa_regioes.png). Coordenada do mundo -> pixel da arte: '
                                  'px = centro_arte + x/S, py = centro_arte + y/S.'},
        'regioes': regs, 'estradas': estradas, 'pontes': pontes, 'distancias_m': dist, 'rios': rios, 'lagos': lagos,
        'altura_m': {'min': round(float(h.min()), 1), 'max': round(float(h.max()), 1)},
    }
    with open(os.path.join(SAI, 'layout.json'), 'w', encoding='utf-8') as f:
        json.dump(saida, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: {'c': A['centro'], 'tam': [round(v) for v in A['tam']], 'alt': A['altura_m'], 'terra': A['em_terra']}
                      for k, A in regs.items()}, ensure_ascii=False))
    print('altura m: min %.1f max %.1f' % (h.min(), h.max()))


if __name__ == '__main__':
    main()
