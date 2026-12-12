"""Layout do mundo e relevo de L_Eclipse_Mundo (Python do sistema, fora da Unreal; numpy + Pillow):
    python -I Tools/Mundo/gerar_relevo.py
Entrada: Data/WebExport/runtime (WORLD_REGIONS, WORLD_ZONES, TILE) e Data/Mundo/relevo_atual.png
         (exportado por relevo_ue.py; preserva as montanhas da borda e o chão da Aurora, que já tem prédios).
Saída:   Data/Mundo/layout.json   posição de cada região no mundo (centro, tamanho, origem da grade de zonas)
         Data/Mundo/relevo_novo.png  relevo para relevo_ue.py importar
         Data/Mundo/relevo_previa.png prévia colorida (conferência)
Layout: posições do mapa-múndi do original ('at' de cada região) × ESCALA, centradas no mapa; regiões que se
sobrepõem são empurradas para longe (o mapa original é esquemático). Tamanho de cada região = grade de zonas do
original (colunas × linhas × lado da maior zona).
Relevo (CONTEÚDO NOVO, não existe no original web, que é plano por zona): platô plano sob cada região na altura do
tema, colinas entre regiões, estradas aplainadas do centro (Carmesin) a cada região e à Aurora, borda montanhosa.
"""
import json
import math
import os

import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RT = os.path.join(RAIZ, 'Data', 'WebExport', 'runtime')
SAI = os.path.join(RAIZ, 'Data', 'Mundo')
N, MEIO = 2017, 1008            # 1 m por pixel; pixel (linha=y, coluna=x) = (y + 1008, x + 1008)
ESCALA = 2000.0                 # metros por unidade do mapa-múndi
CENTRO_MAPA = (0.5, 0.48)
U = 100.0 / 34.0
LIMITE = MEIO - 70              # regiões ficam dentro de ±938 m
AURORA = {'centro': (217.0, -260.0), 'tam': (215.0, 104.0)}   # já construída (construir_cidade.py): fica onde está
# altura do platô (m) por região, pelo bioma do original
ALTURA = {'carmesin': 1.0, 'velmora': 3.0, 'nexus': 5.0, 'lagoa': -1.5, 'seraph': 4.0, 'asterion': 34.0,
          'obsidiano': 9.0, 'metropole': 6.0, 'ruinas': 2.0, 'nexuszero': 12.0, 'cidademorta': 2.0}


def ler(n):
    with open(os.path.join(RT, n + '.json'), encoding='utf-8') as f:
        return json.load(f)['valor']


def layout():
    Z, R, T = ler('WORLD_ZONES'), ler('WORLD_REGIONS'), ler('TILE')
    regs = {}
    for r in R:
        zs = [z for z in Z.values() if z['region'] == r['id'] and z.get('r', 0) < 100 and not z.get('instancia')]
        lado = max(z.get('tiles', 15) for z in zs) * T * U / 100.0
        w, h = (max(z['c'] for z in zs) + 1) * lado, (max(z['r'] for z in zs) + 1) * lado
        x = (r['at'][0] - CENTRO_MAPA[0]) * ESCALA
        y = (r['at'][1] - CENTRO_MAPA[1]) * ESCALA
        regs[r['id']] = {'nome': r['name'], 'centro': [x, y], 'tam': [w, h], 'lado_m': lado, 'hub': r.get('hub')}
    fixos = {'aurora': {'centro': list(AURORA['centro']), 'tam': list(AURORA['tam'])}}
    folga = 50.0
    for _ in range(400):
        mexeu = False
        todos = dict(regs, **fixos)
        for a in regs:
            for b, B in todos.items():
                if a == b:
                    continue
                A = regs[a]
                dx = A['centro'][0] - B['centro'][0]
                dy = A['centro'][1] - B['centro'][1]
                ox = (A['tam'][0] + B['tam'][0]) / 2 + folga - abs(dx)
                oy = (A['tam'][1] + B['tam'][1]) / 2 + folga - abs(dy)
                if ox > 0 and oy > 0:            # sobrepõe: empurra pelo eixo de menor sobreposição
                    mexeu = True
                    if ox < oy:
                        A['centro'][0] += math.copysign(ox / (1 if b in fixos else 2), dx or 1)
                    else:
                        A['centro'][1] += math.copysign(oy / (1 if b in fixos else 2), dy or 1)
        for A in regs.values():                  # dentro do terreno
            for k in (0, 1):
                m = LIMITE - A['tam'][k] / 2
                A['centro'][k] = max(-m, min(m, A['centro'][k]))
        if not mexeu:
            break
    for k, A in regs.items():
        A['origem_cm'] = [round((A['centro'][0] - A['tam'][0] / 2) * 100), round((A['centro'][1] - A['tam'][1] / 2) * 100)]
        A['altura_m'] = ALTURA.get(k, 2.0)
        A['centro'] = [round(v, 1) for v in A['centro']]
    return regs, fixos


def ruido(seed, escala, n=N):
    """Ruído de valor suave (grade aleatória interpolada) em [-1, 1]."""
    rng = np.random.default_rng(seed)
    g = int(n / escala) + 3
    grade = rng.uniform(-1, 1, (g, g))
    t = np.arange(n) / escala
    i = np.floor(t).astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    a = grade[i][:, i] * (1 - f)[None, :] + grade[i][:, i + 1] * f[None, :]
    b = grade[i + 1][:, i] * (1 - f)[None, :] + grade[i + 1][:, i + 1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def mascara_ret(cx, cy, w, h, margem, queda, X, Y):
    """1 dentro do retângulo (+margem), cai até 0 em 'queda' metros (suave)."""
    dx = np.maximum(np.abs(X - cx) - (w / 2 + margem), 0)
    dy = np.maximum(np.abs(Y - cy) - (h / 2 + margem), 0)
    d = np.sqrt(dx * dx + dy * dy)
    t = np.clip(1 - d / queda, 0, 1)
    return t * t * (3 - 2 * t)


def estrada(p0, p1, largura, queda, X, Y):
    """Máscara de uma estrada reta entre p0 e p1 e o parâmetro t (0..1) ao longo dela."""
    ax, ay = p0
    bx, by = p1
    vx, vy = bx - ax, by - ay
    L2 = vx * vx + vy * vy
    t = np.clip(((X - ax) * vx + (Y - ay) * vy) / L2, 0, 1)
    d = np.hypot(X - (ax + t * vx), Y - (ay + t * vy))
    m = np.clip(1 - (d - largura / 2) / queda, 0, 1)
    return m * m * (3 - 2 * m), t


def main():
    regs, fixos = layout()
    img = np.array(Image.open(os.path.join(SAI, 'relevo_atual.png')))
    atual = ((img[..., 0].astype(np.int32) * 256 + img[..., 1]) - 32768) / 128.0 + 1.0   # metros
    eixo = np.arange(N) - MEIO
    X, Y = np.meshgrid(eixo, eixo)                 # linha = y, coluna = x
    # natural: ondulação suave + colinas
    h = 1.5 + 2.5 * ruido(11, 90) + 9.0 * np.clip(ruido(23, 260), 0, 1) ** 1.3 + 3.0 * ruido(37, 45)
    # borda: as montanhas que já existem (template Open World), entrando a partir de ~860 m do centro
    borda = np.clip((np.maximum(np.abs(X), np.abs(Y)) - 860) / 110, 0, 1)
    borda = borda * borda * (3 - 2 * borda)
    h = h * (1 - borda) + np.maximum(atual, h) * borda
    # estradas: do centro da Carmesin a cada região e à Aurora, altura interpolada entre as pontas
    c0 = regs['carmesin']['centro']
    destinos = [(k, A['centro'], A['altura_m']) for k, A in regs.items() if k != 'carmesin'] + [('aurora', fixos['aurora']['centro'], 0.0)]
    for _, c1, alt in destinos:
        m, t = estrada(c0, c1, 8.0, 14.0, X, Y)
        alvo = regs['carmesin']['altura_m'] * (1 - t) + alt * t
        h = h * (1 - m) + alvo * m
    # platôs das regiões (planos: as zonas e estruturas do original precisam de chão plano)
    for k, A in regs.items():
        m = mascara_ret(A['centro'][0], A['centro'][1], A['tam'][0], A['tam'][1], 18.0, 70.0, X, Y)
        alvo = A['altura_m'] + 0.15 * ruido(101 + len(k), 30)
        h = h * (1 - m) + alvo * m
    # Obsidiano: borda de cratera em volta do platô (bioma vulcão)
    A = regs['obsidiano']
    anel = mascara_ret(A['centro'][0], A['centro'][1], A['tam'][0], A['tam'][1], 60.0, 50.0, X, Y) - \
        mascara_ret(A['centro'][0], A['centro'][1], A['tam'][0], A['tam'][1], 20.0, 30.0, X, Y)
    h = h + np.clip(anel, 0, 1) * 18.0
    # Aurora: mantém o chão atual (prédios já pousados nele)
    A = fixos['aurora']
    m = mascara_ret(A['centro'][0], A['centro'][1], A['tam'][0], A['tam'][1], 25.0, 60.0, X, Y)
    h = h * (1 - m) + atual * m

    H = np.clip(np.round((h - 1.0) * 128.0 + 32768), 0, 65535).astype(np.uint32)
    out = np.zeros((N, N, 4), np.uint8)
    out[..., 0] = H >> 8
    out[..., 1] = H & 255
    out[..., 3] = 255
    Image.fromarray(out, 'RGBA').save(os.path.join(SAI, 'relevo_novo.png'))
    # prévia: altura em tons + regiões
    v = np.clip((h + 5) / 80, 0, 1)
    prev = np.stack([v * 200 + 30, v * 170 + 60, v * 120 + 40], -1).astype(np.uint8)
    Image.fromarray(prev).resize((1008, 1008)).save(os.path.join(SAI, 'relevo_previa.png'))
    with open(os.path.join(SAI, 'layout.json'), 'w', encoding='utf-8') as f:
        json.dump({'escala_m_por_unidade': ESCALA, 'centro_mapa': CENTRO_MAPA, 'regioes': regs, 'fixos': fixos}, f,
                  ensure_ascii=False, indent=1)
    print(json.dumps({k: {'centro': A['centro'], 'tam': [round(v) for v in A['tam']], 'alt': A['altura_m']} for k, A in regs.items()},
                     ensure_ascii=False))
    print('altura m: min %.1f max %.1f' % (h.min(), h.max()))


main()
