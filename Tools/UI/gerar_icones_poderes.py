"""Desenha os ÍCONES DOS PODERES DO KAEL para a barra da HUD (roda fora do Unreal, sem serviço externo):
    python Tools/UI/gerar_icones_poderes.py
Direção de arte: a imagem de referência do usuário (barra com ícones azuis brilhantes, 2026-11-29). Cada ícone mostra a
mecânica do poder no jogo, sem texto (sigla e nome ficam por cima, na HUD):
  corte_arcano        uma lâmina-crescente grande cortando na diagonal (a onda curta de 7 m)
  lamina_dimensional  três crescentes em leque voando (as 3 lâminas de ±14° que atravessam inimigos)
  explosao_arcana     estouro radial sobre o círculo de runas no chão (carga + onda de choque)
  avanco_dimensional  silhueta correndo com espada, rastros e imagens-fantasma (o avanço de 7,5 m)
  retorno_aurora      figura de manto dentro do arco de um portal com coluna de luz (Retorno à Aurora)
Desenha em 1024 px com camadas de brilho (borrão gaussiano somado) e reduz para 256 px.
Saída: Data/UI/Poderes/icone_<id>.png e Data/UI/Poderes/previa_icones.png (folha de conferência)."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAIDA = os.path.join(RAIZ, 'Data', 'UI', 'Poderes')
S = 1024
FINAL = 256
AZUL = np.array([0.18, 0.5, 1.0])
CIANO = np.array([0.5, 0.82, 1.0])
BRANCO = np.array([0.9, 0.96, 1.0])
ESCURO = np.array([0.008, 0.014, 0.035])


def mascara(desenho):
    im = Image.new('L', (S, S), 0)
    desenho(ImageDraw.Draw(im))
    return np.asarray(im, np.float32) / 255.0


def borrar(m, r):
    im = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255.0


def somar(c, m, cor, k=1.0):
    c += m[..., None] * cor * k


def brilhar(c, m, forte=1.0):
    """Energia: halo largo azul, halo médio ciano e núcleo quase branco."""
    somar(c, borrar(m, 70), AZUL, 0.9 * forte)
    somar(c, borrar(m, 26), AZUL, 1.1 * forte)
    somar(c, borrar(m, 8), CIANO, 1.0 * forte)
    somar(c, m, BRANCO, 0.9 * forte)


def fundo():
    y, x = np.mgrid[0:S, 0:S] / S
    d = np.sqrt((x - 0.5) ** 2 + (y - 0.56) ** 2) / 0.75
    c = np.zeros((S, S, 3), np.float32)
    c += ESCURO
    somar(c, np.clip(1.0 - d, 0, 1) ** 1.6, np.array([0.05, 0.14, 0.38]), 1.0)
    return c


def particulas(c, n, area, semente, tam=(2, 7), forte=1.0):
    rnd = random.Random(semente)
    x0, y0, x1, y1 = area

    def desenho(dr):
        for _ in range(n):
            px, py = rnd.uniform(x0, x1) * S, rnd.uniform(y0, y1) * S
            r = rnd.uniform(*tam)
            dr.ellipse((px - r, py - r, px + r, py + r), fill=rnd.randint(120, 255))
    m = mascara(desenho)
    somar(c, borrar(m, 10), AZUL, 1.2 * forte)
    somar(c, m, BRANCO, 0.8 * forte)


def lamina(ox, oy, ang, dist, r, abertura, larg, n=90, assim=0.0):
    """Crescente: arco de raio r com o ápice a 'dist' da origem na direção 'ang' (graus, 0 = direita, 90 = cima),
    afinando nas pontas e mais grosso no meio ('assim' > 0 engrossa a ponta final, como um golpe que termina)."""
    a = math.radians(ang)
    dx, dy = math.cos(a), -math.sin(a)
    cx, cy = ox + dx * (dist - r), oy + dy * (dist - r)
    ext, inn = [], []
    for i in range(n + 1):
        t = i / n
        b = a + math.radians(abertura) * (t - 0.5) * 2
        th = larg * math.sin(math.pi * t) ** 0.85 * (1.0 - assim + assim * 2.0 * t)
        ext.append(((cx + math.cos(b) * (r + th * 0.5)) * S, (cy - math.sin(b) * (r + th * 0.5)) * S))
        inn.append(((cx + math.cos(b) * (r - th * 0.5)) * S, (cy - math.sin(b) * (r - th * 0.5)) * S))
    return ext + inn[::-1]


def tom(c):
    c = 1.0 - np.exp(-c * 1.35)
    y, x = np.mgrid[0:S, 0:S] / S
    vinheta = 1.0 - 0.45 * np.clip(np.sqrt((x - 0.5) ** 2 + (y - 0.5) ** 2) * 1.5 - 0.35, 0, 1)
    c *= vinheta[..., None]
    im = Image.fromarray((np.clip(c, 0, 1) ** (1 / 1.1) * 255).astype(np.uint8), 'RGB')
    return im.resize((FINAL, FINAL), Image.LANCZOS)


def silhueta(c, m, halo=1.0):
    """Figura escura contra a luz: halo atrás, corpo escuro por cima e contorno aceso."""
    somar(c, borrar(m, 40), AZUL, 1.3 * halo)
    somar(c, borrar(m, 14), CIANO, 0.7 * halo)
    c *= (1.0 - m)[..., None]
    somar(c, m, np.array([0.012, 0.02, 0.05]))
    miolo = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9)), np.float32) / 255.0
    somar(c, np.clip(m - miolo, 0, 1), CIANO, 1.3 * halo)


def membro(dr, pts, larg):
    w = int(larg * S)
    q = [(x * S, y * S) for x, y in pts]
    dr.line(q, fill=255, width=w, joint='curve')
    for x, y in q:
        dr.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)


def corredor(dx=0.0, dy=0.0, esc=1.0):
    """Kael correndo para a direita com a espada à frente (coordenadas 0–1 do ícone)."""
    def P(x, y):
        return (0.55 + (x - 0.55) * esc + dx, 0.55 + (y - 0.55) * esc + dy)

    def pol(dr, pts):
        dr.polygon([tuple(v * S for v in P(*p)) for p in pts], fill=255)

    def seg(dr, a, b, w):
        membro(dr, [P(*a), P(*b)], w * esc)

    def desenho(dr):
        hx, hy = P(0.628, 0.292)
        r = 0.043 * esc * S
        dr.ellipse((hx * S - r, hy * S - r, hx * S + r, hy * S + r), fill=255)
        seg(dr, (0.618, 0.33), (0.61, 0.355), 0.034)
        pol(dr, [(0.56, 0.345), (0.66, 0.36), (0.615, 0.50), (0.59, 0.578), (0.505, 0.562), (0.52, 0.48)])
        pol(dr, [(0.515, 0.47), (0.588, 0.585), (0.50, 0.725), (0.355, 0.705), (0.445, 0.605)])
        pol(dr, [(0.53, 0.52), (0.575, 0.6), (0.43, 0.78), (0.40, 0.76)])
        seg(dr, (0.648, 0.372), (0.705, 0.457), 0.044)
        seg(dr, (0.705, 0.457), (0.78, 0.432), 0.037)
        seg(dr, (0.572, 0.372), (0.508, 0.452), 0.042)
        seg(dr, (0.508, 0.452), (0.458, 0.522), 0.035)
        seg(dr, (0.567, 0.568), (0.668, 0.662), 0.062)
        seg(dr, (0.668, 0.662), (0.648, 0.80), 0.05)
        seg(dr, (0.648, 0.80), (0.695, 0.812), 0.036)
        seg(dr, (0.532, 0.568), (0.455, 0.675), 0.06)
        seg(dr, (0.455, 0.675), (0.36, 0.718), 0.048)
        seg(dr, (0.36, 0.718), (0.338, 0.70), 0.034)
    return desenho


def espada(dx=0.0):
    def desenho(dr):
        dr.line([((0.775 + dx) * S, 0.432 * S), ((0.93 + dx) * S, 0.31 * S)], fill=255, width=int(0.017 * S))
    return desenho


# ------------------------------------------------------------------------------------------------------------ ícones
def corte_arcano():
    c = fundo()
    o = (0.15, 0.87)
    # rastro do golpe por dentro do arco (vai sumindo para o centro)
    for k in range(1, 8):
        f = 0.32 * (1.0 - k / 8.0)
        m = mascara(lambda d, k=k: d.polygon(lamina(o[0], o[1], 42, 0.68 - k * 0.028, 0.40 - k * 0.028, 66 - k * 2.5, 0.03, assim=0.5), fill=255))
        somar(c, borrar(m, 12), AZUL, f * 1.4)
        somar(c, borrar(m, 3), CIANO, f * 0.6)
    m = mascara(lambda d: d.polygon(lamina(o[0], o[1], 42, 0.68, 0.40, 70, 0.085, assim=0.45), fill=255))
    brilhar(c, m, 1.0)
    nucleo = mascara(lambda d: d.polygon(lamina(o[0], o[1], 42, 0.684, 0.40, 62, 0.026, assim=0.45), fill=255))
    somar(c, borrar(nucleo, 4), BRANCO, 1.3)
    particulas(c, 26, (0.5, 0.1, 0.94, 0.62), 11, forte=0.9)
    return c


def lamina_dimensional():
    c = fundo()
    o = (0.1, 0.92)
    for ang, dist in [(27, 0.70), (47, 0.82), (67, 0.70)]:
        for atraso, f in [(0.2, 0.18), (0.1, 0.38)]:
            m = mascara(lambda d, ang=ang, dist=dist, atraso=atraso: d.polygon(lamina(o[0], o[1], ang, dist - atraso, 0.2, 50, 0.06), fill=255))
            somar(c, borrar(m, 16), AZUL, 1.2 * f)
            somar(c, borrar(m, 3), CIANO, 0.8 * f)
        m = mascara(lambda d, ang=ang, dist=dist: d.polygon(lamina(o[0], o[1], ang, dist, 0.2, 54, 0.08), fill=255))
        brilhar(c, m, 0.95)
        nucleo = mascara(lambda d, ang=ang, dist=dist: d.polygon(lamina(o[0], o[1], ang, dist + 0.004, 0.2, 46, 0.024), fill=255))
        somar(c, borrar(nucleo, 3), BRANCO, 1.2)
    particulas(c, 24, (0.35, 0.06, 0.95, 0.7), 23, forte=0.8)
    return c


def explosao_arcana():
    c = fundo()
    cx, cy = 0.5, 0.6
    rnd = random.Random(5)

    def raios(d):
        for i in range(40):
            a = i / 40 * math.tau + rnd.uniform(-0.05, 0.05)
            comp = rnd.uniform(0.22, 0.47) * (0.75 if math.sin(a) < -0.2 else 1.0)
            w = rnd.uniform(0.012, 0.03)
            px, py = -math.sin(a) * w, math.cos(a) * w
            d.polygon([((cx + px) * S, (cy - py * 0.6) * S), ((cx - px) * S, (cy + py * 0.6) * S),
                       ((cx + math.cos(a) * comp) * S, (cy - math.sin(a) * comp * 0.92) * S)], fill=rnd.randint(140, 255))
    m = mascara(raios)
    somar(c, borrar(m, 30), AZUL, 1.0)
    somar(c, borrar(m, 6), CIANO, 0.9)
    somar(c, m, BRANCO, 0.45)
    # círculo de runas no chão (em perspectiva) e onda de choque
    for rx, ry, w, f in [(0.42, 0.115, 0.012, 0.9), (0.33, 0.088, 0.008, 0.7), (0.47, 0.135, 0.006, 0.35)]:
        m = mascara(lambda d, rx=rx, ry=ry, w=w: d.ellipse(((0.5 - rx) * S, (0.76 - ry) * S, (0.5 + rx) * S, (0.76 + ry) * S), outline=255, width=int(w * S)))
        brilhar(c, m, f)

    def runas(d):
        for i in range(18):
            a = i / 18 * math.tau
            x, y = 0.5 + math.cos(a) * 0.375, 0.76 + math.sin(a) * 0.101
            s = 0.016
            d.line([((x - s) * S, y * S), ((x + s) * S, y * S)], fill=255, width=int(0.006 * S))
            d.line([(x * S, (y - s * 0.6) * S), (x * S, (y + s * 0.6) * S)], fill=255, width=int(0.006 * S))
    brilhar(c, mascara(runas), 0.6)
    nucleo = mascara(lambda d: d.ellipse(((cx - 0.075) * S, (cy - 0.075) * S, (cx + 0.075) * S, (cy + 0.075) * S), fill=255))
    somar(c, borrar(nucleo, 40), CIANO, 1.6)
    somar(c, borrar(nucleo, 12), BRANCO, 1.6)
    particulas(c, 30, (0.12, 0.12, 0.88, 0.7), 37, forte=0.9)
    return c


def avanco_dimensional():
    c = fundo()
    rnd = random.Random(9)

    def rastros(d):
        for _ in range(16):
            y = rnd.uniform(0.28, 0.82)
            x1 = rnd.uniform(0.3, 0.5)
            x0 = x1 - rnd.uniform(0.18, 0.38)
            d.line([(x0 * S, y * S), (x1 * S, y * S)], fill=rnd.randint(90, 230), width=int(rnd.uniform(0.004, 0.012) * S))
    m = mascara(rastros)
    somar(c, borrar(m, 10), AZUL, 1.0)
    somar(c, m, CIANO, 0.5)
    # imagens-fantasma que ficam para trás (o corpo "se desfaz" de onde saiu)
    for dx, f in [(-0.30, 0.22), (-0.15, 0.45)]:
        m = mascara(corredor(dx))
        somar(c, borrar(m, 22), AZUL, 0.8 * f)
        somar(c, m, AZUL, 0.55 * f)
        somar(c, borrar(m, 2), CIANO, 0.35 * f)
    lam = mascara(espada())
    brilhar(c, lam, 0.9)
    silhueta(c, mascara(corredor()), 1.0)
    somar(c, borrar(lam, 3), BRANCO, 1.0)
    particulas(c, 18, (0.55, 0.15, 0.95, 0.85), 41, forte=0.7)
    return c


def retorno_aurora():
    c = fundo()
    # coluna de luz dentro do portal
    y, x = np.mgrid[0:S, 0:S] / S
    coluna = np.clip(1.0 - np.abs(x - 0.5) / 0.16, 0, 1) ** 2 * np.clip((0.9 - y) / 0.8, 0, 1)
    somar(c, coluna, AZUL, 0.55)
    somar(c, coluna ** 3, CIANO, 0.5)
    # arco do portal
    m = mascara(lambda d: d.ellipse((0.2 * S, 0.08 * S, 0.8 * S, 0.92 * S), outline=255, width=int(0.028 * S)))
    brilhar(c, m, 1.0)
    m = mascara(lambda d: d.ellipse((0.25 * S, 0.14 * S, 0.75 * S, 0.88 * S), outline=255, width=int(0.006 * S)))
    brilhar(c, m, 0.45)
    # chão aceso
    m = mascara(lambda d: d.ellipse((0.18 * S, 0.84 * S, 0.82 * S, 0.94 * S), fill=255))
    somar(c, borrar(m, 30), AZUL, 0.7)

    def figura(d):
        d.ellipse((0.462 * S, 0.395 * S, 0.538 * S, 0.475 * S), fill=255)
        d.polygon([(p[0] * S, p[1] * S) for p in [(0.45, 0.48), (0.462, 0.41), (0.5, 0.375), (0.538, 0.41), (0.55, 0.48), (0.535, 0.51), (0.465, 0.51)]], fill=255)
        d.polygon([(p[0] * S, p[1] * S) for p in [(0.435, 0.515), (0.565, 0.515), (0.592, 0.62), (0.625, 0.885), (0.375, 0.885), (0.408, 0.62)]], fill=255)
        membro(d, [(0.442, 0.53), (0.405, 0.655), (0.392, 0.73)], 0.03)
        membro(d, [(0.558, 0.53), (0.595, 0.655), (0.608, 0.73)], 0.03)
    silhueta(c, mascara(figura), 0.9)
    particulas(c, 34, (0.22, 0.1, 0.78, 0.86), 53, tam=(2, 6), forte=0.8)
    return c


ICONES = [('corte_arcano', corte_arcano), ('lamina_dimensional', lamina_dimensional), ('explosao_arcana', explosao_arcana),
          ('avanco_dimensional', avanco_dimensional), ('retorno_aurora', retorno_aurora)]

if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True)
    folha = Image.new('RGB', (FINAL * 5 + 60, FINAL + 20), (10, 12, 20))
    for i, (nome, fn) in enumerate(ICONES):
        im = tom(fn())
        im.save(os.path.join(SAIDA, 'icone_%s.png' % nome))
        folha.paste(im, (10 + i * (FINAL + 10), 10))
        print('ICONE', nome)
    folha.save(os.path.join(SAIDA, 'previa_icones.png'))
    print('PREVIA', os.path.join(SAIDA, 'previa_icones.png'))
