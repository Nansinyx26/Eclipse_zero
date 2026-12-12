"""Lê o mapa artístico do usuário (Docs/Referencias/Mundo/mapa_artistico.webp) e gera máscaras de bioma em grade de
1 m do terreno (Python do sistema, fora da Unreal; numpy + Pillow):
    python Tools/Mundo/ler_mapa_artistico.py
Classificação por cor (HSV) de cada pixel da arte: água (azul), neve (claro e pouco saturado), floresta/campo (verde),
deserto (laranja/areia), terras sombrias (escuro), lava (vermelho forte), rocha (o resto da terra).
A arte é uma vista oblíqua (achatada na vertical): na grade do terreno o eixo norte-sul é esticado (SY > SX).
Sobreposições (logo, legenda, rosa dos ventos, rótulos) são tratadas como oceano/ruído e removidas por filtragem.
Saída: Data/Mundo/biomas.npz (mascaras float 0..1 em N×N, linha = y/sul, coluna = x/leste) e
       Data/Mundo/biomas_previa.png (conferência).
"""
import os

import numpy as np
from PIL import Image, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARTE = os.path.join(RAIZ, 'Docs', 'Referencias', 'Mundo', 'mapa_artistico.webp')
SAI = os.path.join(RAIZ, 'Data', 'Mundo')
N, MEIO = 2017, 1008
SX, SY = 1.12, 1.75                 # metros por pixel da arte (leste-oeste, norte-sul)
CENTRO_ARTE = (862.0, 462.0)        # pixel da arte que vai para o centro do terreno


def hsv(img):
    a = np.asarray(img.convert('HSV')).astype(np.float32) / 255.0
    return a[..., 0] * 360, a[..., 1], a[..., 2]


def classificar(im):
    h, s, v = hsv(im)
    rgb = np.asarray(im.convert('RGB')).astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    agua = (h >= 180) & (h <= 235) & (s > 0.30) & (v < 0.72) & (b > r + 0.08)   # sombras claras da neve não são água
    neve = (s < 0.18) & (v > 0.62)
    verde = (h >= 55) & (h <= 160) & (s > 0.22) & (v > 0.15)
    deserto = (h >= 18) & (h <= 48) & (s > 0.35) & (v > 0.45)
    lava = ((h < 12) | (h > 345)) & (s > 0.6) & (v > 0.35)
    escuro = (v < 0.30) & ~agua
    return {'agua': agua, 'neve': neve & ~agua, 'verde': verde & ~agua, 'deserto': deserto & ~agua,
            'lava': lava, 'escuro': escuro & ~verde & ~deserto}


def suavizar(m, raio):
    im = Image.fromarray((m * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(raio))).astype(np.float32) / 255.0


def para_terreno(m):
    """Reamostra uma máscara da arte (altura × largura) para a grade N×N do terreno."""
    H, W = m.shape
    eixo = np.arange(N) - MEIO
    cx = np.clip(np.round(CENTRO_ARTE[0] + eixo / SX).astype(int), 0, W - 1)
    cy = np.clip(np.round(CENTRO_ARTE[1] + eixo / SY).astype(int), 0, H - 1)
    dentro_x = (CENTRO_ARTE[0] + eixo / SX >= 0) & (CENTRO_ARTE[0] + eixo / SX < W)
    dentro_y = (CENTRO_ARTE[1] + eixo / SY >= 0) & (CENTRO_ARTE[1] + eixo / SY < H)
    out = m[cy][:, cx]
    return out * dentro_y[:, None] * dentro_x[None, :]


def main():
    im = Image.open(ARTE).convert('RGB')
    W, H = im.size
    c = classificar(im)
    # terra = não-água; nuvens e sobreposições na borda da arte viram oceano
    terra = ~c['agua']
    t = suavizar(terra.astype(np.float32), 3) > 0.5
    # remove o que encosta na borda (nuvens, logo, legenda) a não ser o grosso da ilha
    from collections import deque
    rot = np.zeros(t.shape, np.int32)
    tam = {}
    k = 0
    for y0 in range(0, H, 2):
        for x0 in range(0, W, 2):
            if t[y0, x0] and not rot[y0, x0]:
                k += 1
                q = deque([(y0, x0)])
                rot[y0, x0] = k
                n = 0
                borda = False
                while q:
                    y, x = q.popleft()
                    n += 1
                    if y < 3 or x < 3 or y > H - 4 or x > W - 4:
                        borda = True
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < H and 0 <= xx < W and t[yy, xx] and not rot[yy, xx]:
                            rot[yy, xx] = k
                            q.append((yy, xx))
                tam[k] = (n, borda)
    maior = max(tam, key=lambda i: tam[i][0])
    ok = [i for i, (n, borda) in tam.items() if i == maior or (not borda and n > 150)]
    ilha = np.isin(rot, ok)
    # retângulos de sobreposição conhecidos (logo, legenda, rosa dos ventos, slogan) = oceano
    for x0, y0, x1, y1 in ((20, 20, 440, 150), (1470, 20, 1655, 250), (20, 730, 190, 900), (1290, 890, W, H)):
        ilha[y0:y1, x0:x1] = False
    rios = c['agua'] & (suavizar(ilha.astype(np.float32), 25) > 0.85)   # água cercada de terra
    masc = {'ilha': ilha.astype(np.float32), 'rio': rios.astype(np.float32)}
    for nome in ('neve', 'verde', 'deserto', 'escuro', 'lava'):
        masc[nome] = (c[nome] & ilha).astype(np.float32)
    terreno = {}
    for nome, m in masc.items():
        raio = {'ilha': 2, 'rio': 1.2, 'lava': 2}.get(nome, 9)
        terreno[nome] = para_terreno(suavizar(m, raio))
    np.savez_compressed(os.path.join(SAI, 'biomas.npz'), **terreno)
    # prévia
    cor = np.zeros((N, N, 3), np.float32) + np.array([20, 45, 90])
    il = terreno['ilha'][..., None]
    base = np.array([120, 110, 90]) * il
    cor = cor * (1 - il) + base
    for nome, rgb in (('verde', (60, 130, 50)), ('deserto', (210, 160, 80)), ('escuro', (45, 40, 45)),
                      ('neve', (235, 240, 245)), ('lava', (220, 40, 30)), ('rio', (40, 110, 200))):
        m = np.clip(terreno[nome] * (2.0 if nome != 'rio' else 1.5), 0, 1)[..., None]
        cor = cor * (1 - m) + np.array(rgb) * m
    Image.fromarray(np.clip(cor, 0, 255).astype(np.uint8)).resize((1008, 1008)).save(os.path.join(SAI, 'biomas_previa.png'))
    print('ilha m2: %d  rio m2: %d' % (terreno['ilha'].sum(), (terreno['rio'] > 0.5).sum()))


if __name__ == '__main__':
    main()
