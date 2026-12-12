"""Texturas PROCEDURAIS do terreno (Python do sistema; numpy + Pillow) — substituição temporária, identificada:
o projeto original não tem texturas de solo (usava cores planas por zona) e o template da engine também não.
Trocar por texturas definitivas (ex.: Fab/Megascans) quando houver, mantendo os mesmos nomes de camada.
    python Tools/Mundo/gerar_texturas_terreno.py
Gera, para cada camada, cor (T_Terreno_<Camada>_C) e, por grupo, normal (T_Terreno_<Grupo>_N); e uma textura de
altura RGBA (T_Terreno_Alturas: R = grama/floresta, G = rocha/sombrio, B = areia, A = neve) para o parallax.
Todas repetem sem emenda (ruído periódico). Saída: Data/Mundo8k/Texturas/*.png (1024²).
"""
import os

import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAI = os.path.join(RAIZ, 'Data', 'Mundo8k', 'Texturas')
T = 1024


def ruido(seed, celulas):
    """Ruído de valor periódico (repete a cada T pixels) em [-1, 1]."""
    rng = np.random.default_rng(seed)
    g = rng.uniform(-1, 1, (celulas, celulas)).astype(np.float32)
    t = np.arange(T, dtype=np.float32) * celulas / T
    i = np.floor(t).astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    i1 = (i + 1) % celulas
    a = g[i][:, i] * (1 - f)[None, :] + g[i][:, i1] * f[None, :]
    b = g[i1][:, i] * (1 - f)[None, :] + g[i1][:, i1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def fbm(seed, base, oitavas, ganho=0.5):
    s, amp, tot = 0, 1.0, 0
    for o in range(oitavas):
        s = s + amp * ruido(seed + o * 17, base * 2 ** o)
        tot += amp
        amp *= ganho
    return s / tot


def norm01(a):
    return (a - a.min()) / (a.max() - a.min() + 1e-6)


def normal(h, forca):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * forca
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * forca
    n = np.stack([-gx, -gy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)


def cor(h, base, var, extra=None):
    c = np.array(base, np.float32)[None, None, :] * (1 - var / 2 + var * h[..., None])
    if extra is not None:
        c = c + extra
    return np.clip(c, 0, 255).astype(np.uint8)


def salvar(nome, a, modo):
    Image.fromarray(a, modo).save(os.path.join(SAI, nome + '.png'))


def main():
    os.makedirs(SAI, exist_ok=True)
    # grama: tufos finos + manchas
    tufos = norm01(fbm(1, 64, 4, 0.6))
    manchas = norm01(fbm(2, 6, 3))
    h_grama = norm01(0.7 * tufos + 0.3 * manchas)
    salvar('T_Terreno_Grama_C', cor(h_grama, (78, 112, 52), 0.55, (manchas[..., None] * np.array([18, 10, -6]))), 'RGB')
    # floresta: folhas secas e terra escura sobre a mesma altura orgânica
    folhas = norm01(fbm(3, 48, 4, 0.55))
    salvar('T_Terreno_Floresta_C', cor(h_grama, (62, 64, 36), 0.6, (folhas[..., None] * np.array([40, 20, 0]))), 'RGB')
    # rocha: camadas e fendas (ruído "ridged")
    rid = 1 - np.abs(fbm(5, 8, 5, 0.55))
    estratos = 0.5 + 0.5 * np.sin(np.linspace(0, 2 * np.pi * 12, T, dtype=np.float32)[:, None] + 3 * fbm(6, 4, 3))
    h_rocha = norm01(0.75 * rid ** 1.5 + 0.25 * estratos)
    salvar('T_Terreno_Rocha_C', cor(h_rocha, (118, 112, 104), 0.7), 'RGB')
    # sombrio: basalto escuro com veios avermelhados
    veios = np.clip(1 - np.abs(fbm(8, 10, 4)) * 9, 0, 1)
    salvar('T_Terreno_Sombrio_C', cor(h_rocha, (46, 40, 44), 0.6, veios[..., None] * np.array([90, 10, 0])), 'RGB')
    # areia: ondulações de vento
    y = np.linspace(0, 2 * np.pi * 18, T, dtype=np.float32)
    ondas = 0.5 + 0.5 * np.sin(y[:, None] + y[None, :] * 0.35 + 2.5 * fbm(9, 5, 3))
    h_areia = norm01(0.65 * ondas + 0.35 * fbm(10, 64, 3))
    salvar('T_Terreno_Areia_C', cor(h_areia, (212, 172, 112), 0.25), 'RGB')
    # neve: montes suaves e brilho frio
    h_neve = norm01(fbm(12, 6, 5, 0.5))
    salvar('T_Terreno_Neve_C', cor(h_neve, (232, 238, 246), 0.12), 'RGB')

    salvar('T_Terreno_Organico_N', normal(h_grama, 6.0), 'RGB')
    salvar('T_Terreno_Rocha_N', normal(h_rocha, 14.0), 'RGB')
    salvar('T_Terreno_Areia_N', normal(h_areia, 5.0), 'RGB')
    salvar('T_Terreno_Neve_N', normal(h_neve, 4.0), 'RGB')
    alt = np.stack([h_grama, h_rocha, h_areia, h_neve], -1)
    salvar('T_Terreno_Alturas', (alt * 255).astype(np.uint8), 'RGBA')
    print('texturas:', sorted(os.listdir(SAI)))


if __name__ == '__main__':
    main()
