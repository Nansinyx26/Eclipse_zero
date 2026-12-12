"""Eclipse Zero · Texturas dos astros NOVOS do céu (referência visual aprovada pelo usuário em 2026-12-06: 6 astros —
azul gelado, laranja de lava, roxo, verde-azulado, cinza e dourado). O verde-azulado e o cinza já existem
(Planeta01 oceânico e Lua01, gerar_texturas.py); aqui saem os outros quatro, sem tocar nos arquivos do protótipo:

  T_EZ_Planeta02_Albedo / _Normal   gelo azul-escuro com geada branca em veios e crateras
  T_EZ_Planeta03_Albedo / _Normal / _Emissivo   basalto escuro com rachaduras de lava (Emissivo = máscara das rachaduras)
  T_EZ_Planeta04_Albedo / _Nuvens   gigante gasoso roxo: faixas com redemoinhos (Nuvens = véus brancos que deslizam)
  T_EZ_Lua02_Albedo / _Normal       lua dourada/ocre com crateras
  Previa_Astros.png                 prévia iluminada dos 6 (aprovação visual; não vai para a Unreal)

Nomes técnicos PROVISÓRIOS (Planeta02..04, Lua02): o universo não tem planetas oficiais; nada de nomes ou lore inventados.
Uso: python Tools/Celeste/gerar_texturas_astros.py [largura=2048]
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gerar_texturas import (SAIDA, Ruido, esfera, fbm, lua, mistura, normal_de_altura, planeta, previa,  # noqa: E402
                            srgb8, suave)


def crateras(p, lat, h, semente, n, raio_max_graus=11.0):
    """Soma crateras (bacia + borda + ejeção) na altura h; devolve máscara de fundo de cratera (0..1)."""
    A, L = h.shape
    rng = np.random.default_rng(semente)
    raio = np.minimum(np.radians(0.45 * (1 - rng.random(n)) ** -0.8), np.radians(raio_max_graus))
    cz = rng.uniform(-1, 1, n)
    cl = rng.uniform(0, 2 * np.pi, n)
    centros = np.stack([np.sqrt(1 - cz * cz) * np.cos(cl), np.sqrt(1 - cz * cz) * np.sin(cl), cz], -1)
    fundo = np.zeros_like(h)
    for c, r in zip(centros, raio):
        clat = np.arcsin(c[2])
        alc = 2.6 * r
        j0 = max(0, int((np.pi / 2 - (clat + alc)) / np.pi * A) - 1)
        j1 = min(A, int((np.pi / 2 - (clat - alc)) / np.pi * A) + 2)
        if j1 <= j0:
            continue
        d = np.arccos(np.clip(p[j0:j1] @ c, -1, 1)) / r
        m = d < 2.6
        if not m.any():
            continue
        prof = 0.9 * r ** 0.6
        h[j0:j1] += np.where(m, np.where(d < 1, -(1 - d * d) * prof, 0) + 0.35 * prof * np.exp(-((d - 1) / 0.18) ** 2)
                             + np.where(d > 1, 0.10 * prof * np.exp(-(d - 1) * 2.2), 0), 0)
        fundo[j0:j1] = np.maximum(fundo[j0:j1], np.where(m, suave(1.0, 0.6, d), 0))
    return fundo


def veios(ruido, p, freq, oitavas):
    """Ruído 'ridged' (1 - |n|): linhas finas e ramificadas (geada, rachaduras)."""
    s = np.zeros(p.shape[:-1])
    a, f, tot = 1.0, freq, 0.0
    for o in range(oitavas):
        q = p * f + o * 7.77
        s += a * (1 - np.abs(ruido(q[..., 0], q[..., 1], q[..., 2]) * 1.6))
        tot += a
        a *= 0.5
        f *= 2.0
    return np.clip(s / tot, 0, 1)


def gelo(L):
    A = L // 2
    p, lat = esfera(L, A)
    w = np.stack([fbm(Ruido(201), p, 1.5, 4), fbm(Ruido(203), p + 2.0, 1.5, 4), fbm(Ruido(207), p - 4.0, 1.5, 4)], -1)
    q = p + 0.35 * w
    h = fbm(Ruido(211), q, 2.0, 7) * 0.12
    fundo = crateras(p, lat, h, 17, 420)
    geada = suave(0.55, 0.85, veios(Ruido(223), q, 2.4, 6))              # veios brancos ramificados
    manchas = suave(0.05, 0.35, fbm(Ruido(227), q, 1.2, 5))              # grandes campos de gelo claro
    cor = mistura([0.03, 0.08, 0.20], [0.10, 0.22, 0.42], suave(-0.3, 0.4, fbm(Ruido(229), p, 3.0, 5)))
    cor = mistura(cor, [0.55, 0.66, 0.80], manchas * 0.55)
    cor = mistura(cor, [0.88, 0.93, 0.98], np.clip(geada * 0.85 + fundo * 0.25, 0, 1))
    alb = np.dstack([srgb8(cor), np.zeros(h.shape, np.uint8)])          # A = 0: sem oceano (rugosidade de terra)
    nor = normal_de_altura(h + geada * 0.004, lat, forca=L / 2048 * 55.0)
    return alb, nor, cor


def lava(L):
    A = L // 2
    p, lat = esfera(L, A)
    w = np.stack([fbm(Ruido(301), p, 1.8, 4), fbm(Ruido(307), p + 1.3, 1.8, 4), fbm(Ruido(311), p - 2.9, 1.8, 4)], -1)
    q = p + 0.30 * w
    h = fbm(Ruido(313), q, 2.2, 7) * 0.12
    fundo = crateras(p, lat, h, 29, 260, raio_max_graus=9.0)
    rach = veios(Ruido(317), q, 2.0, 6)
    fio = suave(0.80, 0.93, rach)                                        # rachaduras finas e brilhantes
    halo = suave(0.62, 0.90, rach)                                       # brasa em volta das rachaduras
    poças = suave(0.25, 0.45, fbm(Ruido(331), q, 1.1, 4)) * fundo        # lava acumulada em algumas crateras
    rocha = mistura([0.035, 0.03, 0.03], [0.13, 0.10, 0.09], suave(-0.3, 0.5, fbm(Ruido(337), p, 4.0, 5)))
    cor = mistura(rocha, [0.55, 0.16, 0.03], np.clip(halo * 0.7 + poças, 0, 1))
    cor = mistura(cor, [1.0, 0.55, 0.12], np.clip(fio + poças * 0.8, 0, 1))
    emis = np.clip(fio * 1.0 + halo * 0.35 + poças * 0.9, 0, 1)
    alb = np.dstack([srgb8(cor), np.zeros(h.shape, np.uint8)])
    nor = normal_de_altura(h - fio * 0.006, lat, forca=L / 2048 * 50.0)
    return alb, nor, srgb8(emis), cor, emis


def gasoso(L):
    A = L // 2
    p, lat = esfera(L, A)
    w = np.stack([fbm(Ruido(401), p, 2.5, 5), fbm(Ruido(409), p + 3.3, 2.5, 5), fbm(Ruido(419), p - 1.7, 2.5, 5)], -1)
    q = p + 0.22 * w
    z = q[..., 2] + 0.08 * fbm(Ruido(421), q, 6.0, 4)                   # faixas por latitude com turbulência
    faixa = 0.5 + 0.5 * np.sin(z * 13.0 + 2.0 * fbm(Ruido(431), q * np.array([0.6, 0.6, 2.5]), 2.0, 4))
    cor = mistura([0.10, 0.06, 0.30], [0.36, 0.26, 0.70], faixa)
    cor = mistura(cor, [0.62, 0.52, 0.90], suave(0.55, 0.95, fbm(Ruido(433), q, 3.5, 6) * 0.5 + 0.5) * 0.6)
    veu = suave(0.05, 0.45, fbm(Ruido(439), q + 0.3 * w, 4.0, 7))       # véus brancos (camada de nuvens que desliza)
    alb = np.dstack([srgb8(cor), np.zeros(cor.shape[:2], np.uint8)])
    return alb, srgb8(veu), cor, veu


def lua_dourada(L):
    cor_l, nor, (cor, h) = lua(L)
    lum = cor.mean(-1)
    p, lat = esfera(L, L // 2)
    var = fbm(Ruido(503), p, 3.0, 5)
    ouro = mistura([0.34, 0.22, 0.07], [0.82, 0.62, 0.26], suave(0.15, 0.62, lum + var * 0.08))
    return srgb8(ouro), nor, ouro


def main():
    L = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
    os.makedirs(SAIDA, exist_ok=True)
    s = lambda arr, nome, modo: Image.fromarray(arr, modo).save(os.path.join(SAIDA, nome + '.png'))  # noqa: E731
    a, n, c_gelo = gelo(L)
    s(a, 'T_EZ_Planeta02_Albedo', 'RGBA'), s(n, 'T_EZ_Planeta02_Normal', 'RGB')
    a, n, e, c_lava, emis = lava(L)
    s(a, 'T_EZ_Planeta03_Albedo', 'RGBA'), s(n, 'T_EZ_Planeta03_Normal', 'RGB'), s(e, 'T_EZ_Planeta03_Emissivo', 'L')
    a, v, c_gas, veu = gasoso(L)
    s(a, 'T_EZ_Planeta04_Albedo', 'RGBA'), s(v, 'T_EZ_Planeta04_Nuvens', 'L')
    a, n, c_ouro = lua_dourada(L)
    s(a, 'T_EZ_Lua02_Albedo', 'RGB'), s(n, 'T_EZ_Lua02_Normal', 'RGB')
    print('texturas ok', L, 'x', L // 2)
    # prévia: os 6 (2 do protótipo + 4 novos), mesma luz
    tam = 300
    _, _, _, (cp, ag, nv) = planeta(L // 2)
    cl = lua(L // 2)[2][0]
    quadros = [previa(c_gelo, None, np.zeros(c_gelo.shape[:2]), c_gelo, tam),
               previa(np.clip(c_lava + emis[..., None] * np.array([1.0, 0.45, 0.1]) * 0.8, 0, 1), None, np.zeros(emis.shape), c_lava, tam),
               previa(c_gas, None, veu * 0.8, c_gas, tam),
               previa(cp, ag, nv, cl, tam)]
    tela = np.concatenate([q[:, :tam] for q in quadros] +
                          [previa(cl if cl.ndim == 3 else np.repeat(cl[..., None], 3, -1), None, np.zeros(cl.shape[:2]), cl, tam)[:, :tam],
                           previa(c_ouro, None, np.zeros(c_ouro.shape[:2]), c_ouro, tam)[:, :tam]], 1)
    Image.fromarray(tela, 'RGB').save(os.path.join(SAIDA, 'Previa_Astros.png'))
    print('prévia ok', tela.shape)


if __name__ == '__main__':
    main()
