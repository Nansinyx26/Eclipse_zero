"""Prévia (fora da Unreal) de opções de anel para o Planeta01, para o usuário escolher forma e cor.

Desenha o Planeta01 com as texturas reais (SourceArt/Celeste) e o anel com a MESMA fórmula de faixas do
M_EZ_Celeste_Anel (criar_assets.py m_anel), mais a sombra do planeta no anel. Ângulo de visão genérico: no jogo a
abertura do anel muda com a órbita e com a inclinação do eixo (23°).

Uso (python normal, precisa de numpy e Pillow):  python Tools/Celeste/previa_anel.py
Saída: SourceArt/Celeste/Previa_Anel_Planeta01.png
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding='utf-8')
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTE = os.path.join(RAIZ, 'SourceArt', 'Celeste')

# Opções (rótulo, cor sRGB do anel, raio interno, raio externo em raios do planeta, opacidade)
OPCOES = [
    ('A - gelo (branco-azulado, largo)', (0.82, 0.88, 0.96), 1.4, 2.4, 0.75),
    ('B - poeira (bege, largo)', (0.80, 0.72, 0.60), 1.4, 2.4, 0.75),
    ('C - fino (claro, estreito)', (0.85, 0.87, 0.90), 1.75, 2.15, 0.55),
]
N = 560                       # pixels por quadro
ESCALA = 2.7                  # meia largura do quadro em raios do planeta


def srgb_para_linear(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_para_srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1.0 / 2.4) - 0.055)


def rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def amostra(img, u, v):
    h, w = img.shape[:2]
    x = np.clip((u % 1.0) * w, 0, w - 1).astype(int)
    y = np.clip(v * h, 0, h - 1).astype(int)
    return img[y, x]


def faixas(r, ri):
    """Igual ao 'Opacidade do anel' do M_EZ_Celeste_Anel (r = raio / raio externo)."""
    b = np.clip(0.55 + 0.22 * np.sin(r * 90.0) + 0.15 * np.sin(r * 233.0 + 1.3) + 0.08 * np.sin(r * 511.0 + 2.1), 0, 1)
    lac = 1.0 - 0.85 * np.exp(-((r - (ri + (1.0 - ri) * 0.62)) / 0.012) ** 2)
    sm = lambda e0, e1, x: np.clip((x - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((x - e0) / (e1 - e0), 0, 1))  # noqa: E731
    m = sm(ri, ri + 0.03, r) * (1.0 - sm(0.97, 1.0, r))
    return b * lac * m


def quadro(alb, nuv, cor_anel, r_in, r_out, opac):
    # Câmera ortográfica olhando -Z da câmera; mundo do planeta = polo no Z
    M = rot_z(np.radians(-18.0)) @ rot_x(np.radians(-72.0))      # abertura de ~18° e leve giro
    ys, xs = np.mgrid[0:N, 0:N]
    px = (xs / (N - 1) * 2 - 1) * ESCALA
    py = (1 - ys / (N - 1) * 2) * ESCALA
    o_cam = np.stack([px, py, np.full_like(px, 10.0)], -1)
    d_cam = np.array([0.0, 0.0, -1.0])
    o = o_cam @ M          # para o referencial do planeta (M ortonormal: v_planeta = v_cam @ M)
    d = d_cam @ M
    sol = np.array([-0.75, 0.35, 0.45])
    sol = sol / np.linalg.norm(sol) @ M   # sol vindo da esquerda/cima na tela
    sol = sol / np.linalg.norm(sol)

    # esfera
    b = (o * d).sum(-1)
    c = (o * o).sum(-1) - 1.0
    disc = b * b - c
    hit_s = disc > 0
    t_s = np.where(hit_s, -b - np.sqrt(np.maximum(disc, 0)), np.inf)
    p = o + np.where(hit_s, t_s, 0.0)[..., None] * d
    p = np.where(hit_s[..., None], p, np.array([1.0, 0.0, 0.0]))
    n = p
    lon = np.arctan2(n[..., 1], n[..., 0])
    lat = np.arcsin(np.clip(n[..., 2], -1, 1))
    u = lon / (2 * np.pi) + 0.5
    v = 0.5 - lat / np.pi
    base = srgb_para_linear(amostra(alb, u, v)[..., :3] / 255.0)
    cn = amostra(nuv, u, v) / 255.0
    base = base * (1 - cn[..., None]) + srgb_para_linear(np.array([0.86, 0.88, 0.92])) * cn[..., None]
    lamb = np.clip((n * sol).sum(-1), 0, 1)

    # anel no plano z = 0
    t_r = np.where(np.abs(d[2]) > 1e-6, -o[..., 2] / d[2], np.inf)
    q = o + np.where(np.isfinite(t_r), t_r, 0.0)[..., None] * d
    rr = np.sqrt(q[..., 0] ** 2 + q[..., 1] ** 2)
    rn = rr / r_out
    a_anel = faixas(rn, r_in / r_out) * opac
    a_anel = np.where((rr >= r_in * 0.95) & (rr <= r_out), a_anel, 0.0)
    # sombra do planeta no anel: raio do ponto até o sol cruza a esfera?
    bq = (q * sol).sum(-1)
    cq = (q * q).sum(-1) - 1.0
    sombra = (bq < 0) & (bq * bq - cq > 0)
    nz = np.array([0.0, 0.0, 1.0])
    luz_anel = 0.4 + 0.6 * abs(float(nz @ sol))
    cor_r = srgb_para_linear(np.array(cor_anel)) * luz_anel * np.where(sombra, 0.06, 1.0)[..., None]
    # sombra do anel no planeta (só ilustrativa: o raio do ponto da esfera até o sol cruza o anel?)
    ts = np.where(np.abs(sol[2]) > 1e-6, -p[..., 2] / sol[2], -1)
    qs = p + ts[..., None] * sol
    rs = np.sqrt(qs[..., 0] ** 2 + qs[..., 1] ** 2)
    a_sombra = np.where(ts > 0, faixas(rs / r_out, r_in / r_out) * opac, 0.0)
    a_sombra = np.where((rs >= r_in) & (rs <= r_out), a_sombra, 0.0)

    planeta = base * (0.02 + 1.6 * lamb * (1 - 0.8 * a_sombra))[..., None]
    # halo fino do lado do sol
    rim = np.clip(1 - np.sqrt(np.maximum(c + 1 - (b * b), 0)), 0, 1)
    img = np.zeros((N, N, 3))
    fundo = np.array([0.004, 0.006, 0.014])
    img[:] = fundo
    img = np.where(hit_s[..., None], planeta, img)
    frente = t_r < t_s
    alfa = np.where(frente, a_anel, 0.0)[..., None]
    img = img * (1 - alfa) + cor_r * alfa
    return (linear_para_srgb(img) * 255).astype(np.uint8)


def main():
    alb = np.array(Image.open(os.path.join(FONTE, 'T_EZ_Planeta01_Albedo.png')).convert('RGBA'))
    nuv = np.array(Image.open(os.path.join(FONTE, 'T_EZ_Planeta01_Nuvens.png')).convert('L'))
    quadros = []
    for rotulo, cor, ri, ro, op in OPCOES:
        q = Image.fromarray(quadro(alb, nuv, cor, ri, ro, op))
        ImageDraw.Draw(q).text((14, 12), rotulo, fill=(235, 235, 235))
        quadros.append(q)
    out = Image.new('RGB', (N * len(quadros), N))
    for i, q in enumerate(quadros):
        out.paste(q, (i * N, 0))
    caminho = os.path.join(FONTE, 'Previa_Anel_Planeta01.png')
    out.save(caminho)
    print('ok', caminho)


if __name__ == '__main__':
    main()
