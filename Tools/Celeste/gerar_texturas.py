"""Eclipse Zero · Texturas equirretangulares dos corpos celestes (sistema orbital).

Gera, sem costura (ruído 3D amostrado na esfera), em SourceArt/Celeste/:
  T_EZ_Planeta01_Albedo.png   RGBA: cor (sRGB) + A = máscara de oceano (1 = água)
  T_EZ_Planeta01_Normal.png   normal tangente (DirectX, como a Unreal espera)
  T_EZ_Planeta01_Nuvens.png   nuvens (cinza)
  T_EZ_Lua01_Albedo.png       cor da lua (crateras, mares escuros)
  T_EZ_Lua01_Normal.png
  Previa_Planeta01_Lua01.png  prévia iluminada (só para aprovação visual; não vai para a Unreal)

Paleta e nomes são PROVISÓRIOS (o universo ainda não tem planetas oficiais): aguardam aprovação visual.
Uso: python Tools/Celeste/gerar_texturas.py [largura=2048] [corpo=todos|planeta|lua]
"""
import os
import sys

import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAIDA = os.path.join(RAIZ, 'SourceArt', 'Celeste')


# ---------------------------------------------------------------- ruído 3D (gradiente, vetorizado)
class Ruido:
    def __init__(self, semente):
        r = np.random.default_rng(semente)
        p = r.permutation(256)
        self.perm = np.concatenate([p, p]).astype(np.int64)
        g = r.normal(size=(256, 3))
        self.grad = g / np.linalg.norm(g, axis=1, keepdims=True)

    def __call__(self, x, y, z):
        xi, yi, zi = np.floor(x), np.floor(y), np.floor(z)
        xf, yf, zf = x - xi, y - yi, z - zi
        xi = xi.astype(np.int64) & 255
        yi = yi.astype(np.int64) & 255
        zi = zi.astype(np.int64) & 255

        def fade(t):
            return t * t * t * (t * (t * 6 - 15) + 10)

        u, v, w = fade(xf), fade(yf), fade(zf)
        P, G = self.perm, self.grad

        def canto(dx, dy, dz):
            h = P[P[P[(xi + dx) & 255] + ((yi + dy) & 255)] + ((zi + dz) & 255)]
            g = G[h]
            return g[..., 0] * (xf - dx) + g[..., 1] * (yf - dy) + g[..., 2] * (zf - dz)

        x00 = canto(0, 0, 0) * (1 - u) + canto(1, 0, 0) * u
        x10 = canto(0, 1, 0) * (1 - u) + canto(1, 1, 0) * u
        x01 = canto(0, 0, 1) * (1 - u) + canto(1, 0, 1) * u
        x11 = canto(0, 1, 1) * (1 - u) + canto(1, 1, 1) * u
        y0 = x00 * (1 - v) + x10 * v
        y1 = x01 * (1 - v) + x11 * v
        return y0 * (1 - w) + y1 * w


def fbm(ruido, p, freq, oitavas, ganho=0.5, lac=2.0):
    s = np.zeros(p.shape[:-1])
    a, f, tot = 1.0, freq, 0.0
    for o in range(oitavas):
        q = p * f + o * 17.31
        s += a * ruido(q[..., 0], q[..., 1], q[..., 2])
        tot += a
        a *= ganho
        f *= lac
    return s / tot


def esfera(L, A):
    """Pontos da esfera (A x L x 3) no centro de cada pixel: linha 0 = polo norte (+Z), U cresce com a longitude."""
    u = (np.arange(L) + 0.5) / L
    v = (np.arange(A) + 0.5) / A
    lon = u * 2 * np.pi
    lat = np.pi / 2 - v * np.pi
    lon, lat = np.meshgrid(lon, lat)
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1), lat


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mistura(a, b, t):
    t = t[..., None]
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def normal_de_altura(h, lat, forca):
    """Normal tangente (DirectX: verde = -dh/dy da imagem) a partir da altura, corrigindo o estreitamento da
    longitude perto dos polos (U encolhe por cos(lat))."""
    A, L = h.shape
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dy = np.zeros_like(h)
    dy[1:-1] = (h[2:] - h[:-2]) * 0.5
    escala_u = 1.0 / np.maximum(np.cos(lat), 0.05)     # 1 pixel em U vale menos metros perto do polo
    nx = -dx * escala_u * forca
    ny = -dy * forca
    polo = suave(0.02, 0.15, np.cos(lat))               # some com o relevo bem nos polos (singularidade do UV)
    nx, ny = nx * polo, ny * polo
    nz = np.ones_like(h)
    n = np.stack([nx, ny, nz], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return ((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)


def srgb8(c):
    return (np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)


# ---------------------------------------------------------------- planeta oceânico com continentes
def planeta(L):
    A = L // 2
    p, lat = esfera(L, A)
    r1, r2, r3, r4 = Ruido(11), Ruido(23), Ruido(37), Ruido(41)
    # deformação do domínio: continentes com contornos naturais
    w = np.stack([fbm(r1, p, 1.3, 4), fbm(r2, p + 3.1, 1.3, 4), fbm(r3, p - 5.7, 1.3, 4)], -1)
    q = p + 0.55 * w
    h = fbm(r4, q, 1.6, 9, ganho=0.52)
    peso = np.cos(lat).ravel()                          # quantil por área (no equirretangular os polos têm pixels demais)
    ordem = np.argsort(h.ravel())
    acum = np.cumsum(peso[ordem]) / peso.sum()
    mar = h.ravel()[ordem][np.searchsorted(acum, 0.66)]  # ~66% de oceano
    hmax, hmin = h.max(), h.min()
    terra = np.clip((h - mar) / (hmax - mar), 0, 1)
    fundo = np.clip((mar - h) / (mar - hmin), 0, 1)
    agua = (h < mar).astype(np.float64)
    umid = fbm(Ruido(53), p * 1.0 + 9.0, 2.2, 5) * 0.5 + 0.5
    alat = np.abs(np.degrees(lat))

    # oceano: raso turquesa -> profundo azul-marinho
    oc = mistura([0.10, 0.36, 0.44], [0.012, 0.05, 0.15], suave(0.0, 0.35, fundo))
    # terra: praia, planície (verde/seca), planalto, rocha, neve
    planicie = mistura([0.46, 0.41, 0.24], [0.17, 0.33, 0.12], suave(0.35, 0.65, umid) * (1 - suave(55, 75, alat) * 0.5))
    tr = mistura([0.74, 0.68, 0.49], planicie, suave(0.0, 0.012, terra))
    tr = mistura(tr, [0.36, 0.29, 0.19], suave(0.30, 0.55, terra))
    tr = mistura(tr, [0.44, 0.42, 0.41], suave(0.55, 0.78, terra))
    tr = mistura(tr, [0.92, 0.93, 0.95], suave(0.80, 0.95, terra))
    cor = mistura(tr, oc, agua)
    # calotas polares (com borda irregular)
    gelo = suave(68, 76, alat + 6 * fbm(Ruido(61), p, 4.0, 5))
    cor = mistura(cor, [0.86, 0.90, 0.95], gelo)
    agua = agua * (1 - gelo)
    # variação fina de cor na terra (manchas de vegetação/solo)
    det = fbm(Ruido(71), p, 14.0, 4) * 0.08
    cor = cor * (1 + det[..., None] * (1 - agua[..., None]))

    alb = np.dstack([srgb8(cor), srgb8(agua)])
    relevo = np.where(agua > 0.5, 0.0, terra ** 1.3) + gelo * 0.02
    nor = normal_de_altura(relevo * 1.0, lat, forca=L / 2048 * 30.0)

    # nuvens: faixas por latitude (mais no equador e em 55°, menos em 25° e nos polos), com redemoinhos
    wc = np.stack([fbm(Ruido(83), p, 2.0, 4), fbm(Ruido(89), p + 1.7, 2.0, 4), fbm(Ruido(97), p - 2.3, 2.0, 4)], -1)
    c = fbm(Ruido(101), p + 0.45 * wc, 3.0, 8, ganho=0.55)
    faixa = 0.10 * np.exp(-(alat / 12) ** 2) + 0.08 * np.exp(-((alat - 55) / 12) ** 2) - 0.08 * np.exp(-((alat - 25) / 9) ** 2)
    nuv = suave(-0.10, 0.22, c + faixa)
    nuv = np.clip(nuv * (0.75 + 0.25 * suave(-0.2, 0.3, fbm(Ruido(107), p, 9.0, 4))), 0, 1)
    return alb, nor, srgb8(nuv), (cor, agua, nuv)


# ---------------------------------------------------------------- lua rochosa com crateras
def lua(L):
    A = L // 2
    p, lat = esfera(L, A)
    lon = np.arctan2(p[..., 1], p[..., 0])
    rng = np.random.default_rng(7)
    base = fbm(Ruido(131), p, 2.0, 7)
    mares = suave(0.08, 0.28, fbm(Ruido(137), p, 0.9, 4))
    h = base * 0.15 - mares * 0.05
    brilho = np.zeros((A, L))

    # crateras: tamanho em lei de potência (muitas pequenas, poucas grandes)
    n = 700
    raio = np.radians(0.35 * (1 - rng.random(n)) ** -0.85)
    raio = np.minimum(raio, np.radians(13))
    cz = rng.uniform(-1, 1, n)
    cl = rng.uniform(0, 2 * np.pi, n)
    centros = np.stack([np.sqrt(1 - cz * cz) * np.cos(cl), np.sqrt(1 - cz * cz) * np.sin(cl), cz], -1)
    jovem = rng.random(n) < 0.25
    for c, r, jv in zip(centros, raio, jovem):
        clat = np.arcsin(c[2])
        alc = 2.6 * r
        j0 = max(0, int((np.pi / 2 - (clat + alc)) / np.pi * A) - 1)
        j1 = min(A, int((np.pi / 2 - (clat - alc)) / np.pi * A) + 2)
        if j1 <= j0:
            continue
        sub = p[j0:j1]
        d = np.arccos(np.clip(sub @ c, -1, 1)) / r
        m = d < 2.6
        if not m.any():
            continue
        prof = 0.9 * r ** 0.6                     # crateras grandes mais rasas proporcionalmente
        bowl = np.where(d < 1, -(1 - d * d) * prof, 0)
        borda = 0.35 * prof * np.exp(-((d - 1) / 0.18) ** 2)
        ejecao = np.where(d > 1, 0.10 * prof * np.exp(-(d - 1) * 2.2), 0)
        h[j0:j1] += np.where(m, bowl + borda + ejecao, 0)
        if jv:
            raios = 0.10 * np.exp(-np.maximum(d - 1, 0) * 1.4) * np.where(d < 1, 0.6, 1.0)
            brilho[j0:j1] += np.where(m, raios, 0)

    alb = 0.40 + 0.05 * fbm(Ruido(149), p, 6.0, 5) - 0.17 * mares + brilho
    alb = alb * (1 + 0.6 * np.clip(-h, 0, 0.2))           # fundo de cratera um pouco mais claro (poeira)
    cor = np.clip(alb, 0, 1)[..., None] * np.array([0.99, 0.96, 0.92])
    det = fbm(Ruido(151), p, 40.0, 3) * 0.015
    nor = normal_de_altura(h + det, lat, forca=L / 2048 * 60.0)
    return srgb8(cor), nor, (cor, h)


# ---------------------------------------------------------------- prévia iluminada (aprovação visual)
def previa(cor_p, agua, nuv, cor_l, tam=420):
    def disco(cor, nuvem, sol, raio):
        y, x = np.mgrid[-1:1:raio * 2j, -1:1:raio * 2j]
        r2 = x * x + y * y
        dentro = r2 < 1
        z = np.sqrt(np.clip(1 - r2, 0, 1))
        # visto de frente: +X da imagem = leste; normal = (x, -y, z) -> esfera com polo no +Z da imagem
        n = np.stack([z, x, -y], -1)                    # (frente, leste, norte)
        lon = np.arctan2(n[..., 1], n[..., 0]) % (2 * np.pi)
        lat = np.arcsin(np.clip(n[..., 2], -1, 1))
        H, W = cor.shape[:2]
        jj = np.clip(((np.pi / 2 - lat) / np.pi * H).astype(int), 0, H - 1)
        ii = np.clip((lon / (2 * np.pi) * W).astype(int), 0, W - 1)
        c = cor[jj, ii]
        if nuvem is not None:
            nn = nuvem[jj, ii][..., None]
            c = c * (1 - nn) + 0.95 * nn
        lamb = np.clip((n @ sol), 0, 1)[..., None]
        borda = (1 - z)[..., None] ** 3
        img = c * (0.03 + 0.97 * lamb)
        if nuvem is not None:
            img += np.array([0.25, 0.45, 0.9]) * borda * (0.3 + 0.7 * np.clip(n @ sol + 0.3, 0, 1))[..., None]
        return np.where(dentro[..., None], img, 0)

    sol = np.array([0.55, -0.75, 0.35])
    sol /= np.linalg.norm(sol)
    a = disco(cor_p, nuv, sol, tam // 2)
    b = disco(np.repeat(cor_l[..., None], 3, -1) if cor_l.ndim == 2 else cor_l, None, sol, tam // 5)
    tela = np.zeros((tam, int(tam * 1.6), 3))
    tela[:, :tam] = a
    o = tam + (tela.shape[1] - tam - b.shape[1]) // 2
    tela[tam // 2 - b.shape[0] // 2: tam // 2 - b.shape[0] // 2 + b.shape[0], o:o + b.shape[1]] = b
    return srgb8(tela)


def main():
    L = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
    qual = sys.argv[2] if len(sys.argv) > 2 else 'todos'
    os.makedirs(SAIDA, exist_ok=True)
    dados = {}
    if qual in ('todos', 'planeta'):
        alb, nor, nuv, dados['p'] = planeta(L)
        Image.fromarray(alb, 'RGBA').save(os.path.join(SAIDA, 'T_EZ_Planeta01_Albedo.png'))
        Image.fromarray(nor, 'RGB').save(os.path.join(SAIDA, 'T_EZ_Planeta01_Normal.png'))
        Image.fromarray(nuv, 'L').save(os.path.join(SAIDA, 'T_EZ_Planeta01_Nuvens.png'))
        cl = np.cos(esfera(L, L // 2)[1])
        print('planeta ok', alb.shape, 'oceano %.0f%%' % ((dados['p'][1] * cl).sum() / cl.sum() * 100),
              'nuvens %.0f%%' % ((dados['p'][2] * cl).sum() / cl.sum() * 100), '(por área)')
    if qual in ('todos', 'lua'):
        alb, nor, dados['l'] = lua(L)
        Image.fromarray(alb, 'RGB').save(os.path.join(SAIDA, 'T_EZ_Lua01_Albedo.png'))
        Image.fromarray(nor, 'RGB').save(os.path.join(SAIDA, 'T_EZ_Lua01_Normal.png'))
        print('lua ok', alb.shape)
    if 'p' in dados and 'l' in dados:
        cp, ag, nv = dados['p']
        Image.fromarray(previa(cp, ag, nv, dados['l'][0]), 'RGB').save(os.path.join(SAIDA, 'Previa_Planeta01_Lua01.png'))
        print('prévia ok')


if __name__ == '__main__':
    main()
