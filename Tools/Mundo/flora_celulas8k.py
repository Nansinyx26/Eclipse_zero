"""Blocos de flora do mundo expandido (Python do sistema; numpy):
    python Tools/Mundo/flora_celulas8k.py
Divide a paisagem em blocos de 256 m; para cada bloco com terra firme calcula a mistura de biomas (pesos das camadas
do terreno, Data/Mundo8k/pesos_*.r8), a fração de terra acima de 1,5 m e se o centro cai no miolo de uma cidade
(onde não se planta: as cidades serão reconstruídas). Velmora ganha reforço de floresta. Pontos dos caminhos
(layout.json -> estradas) dentro do bloco viram pontos a evitar.
Saída: Data/Mundo8k/flora_celulas.json (lido por Tools/Mundo/povoar_flora8k.py no editor).
"""
import json
import os
import sys

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perfil_mundo import perfil  # noqa: E402
D = os.path.join(RAIZ, *perfil()['dados'].split('/'))   # 'mundo=20k' (perfil_mundo.py)
L = json.load(open(os.path.join(D, 'layout.json'), encoding='utf-8'))
N = L['paisagem']['amostras']
Q = L['paisagem']['quad_m']
MEIO = (N - 1) // 2
CEL = 256.0
PASSO = int(CEL / Q)
h = (np.fromfile(os.path.join(D, 'relevo.r16'), dtype='<u2').reshape(N, N).astype(np.float32) - 32768) * L['paisagem']['cm_por_unidade'] / 100
CAMADAS = ['Grama', 'Floresta', 'Rocha', 'Sombrio', 'Areia', 'Neve']
P = {c: np.fromfile(os.path.join(D, 'pesos_%s.r8' % c), dtype=np.uint8).reshape(N, N).astype(np.float32) / 255 for c in CAMADAS}
cidades = [(k, A) for k, A in L['regioes'].items() if A.get('chao') == 'plano']
vel = L['regioes']['velmora']
CAM = [pt for e in L['estradas'] for pt in e.get('pontos', [])]          # caminhos: sem árvore em cima
celulas = []
for l0 in range(0, N - 1, PASSO):
    for c0 in range(0, N - 1, PASSO):
        bh = h[l0:l0 + PASSO, c0:c0 + PASSO]
        terra = bh > 1.5
        frac = float(terra.mean())
        if frac < 0.15:
            continue
        x0 = (c0 - MEIO) * Q
        y0 = (l0 - MEIO) * Q
        cx, cy = x0 + CEL / 2, y0 + CEL / 2
        if any(abs(cx - A['centro'][0]) < A['tam'][0] / 2 - 20 and abs(cy - A['centro'][1]) < A['tam'][1] / 2 - 20 for _, A in cidades):
            continue
        w = {c: float(P[c][l0:l0 + PASSO, c0:c0 + PASSO][terra].mean()) for c in CAMADAS}
        if abs(cx - vel['centro'][0]) < vel['tam'][0] / 2 and abs(cy - vel['centro'][1]) < vel['tam'][1] / 2:
            w['Floresta'] = min(1.0, w['Floresta'] + 0.55)
            w['Grama'] = max(0.0, w['Grama'] - 0.3)
        tot = sum(w.values()) or 1
        w = {k: round(v / tot, 3) for k, v in w.items()}
        evitar = [[round(px * 100), round(py * 100)] for px, py in CAM if x0 - 10 <= px <= x0 + CEL + 10 and y0 - 10 <= py <= y0 + CEL + 10]
        celulas.append({'origem_cm': [round(x0 * 100), round(y0 * 100)], 'lado_cm': CEL * 100, 'terra': round(frac, 2),
                        'pesos': w, 'semente': len(celulas) * 7919 + 13, 'evitar_cm': evitar})
json.dump({'lado_m': CEL, 'celulas': celulas}, open(os.path.join(D, 'flora_celulas.json'), 'w'))
print('blocos com flora:', len(celulas), ' floresta média %.2f' % np.mean([c['pesos']['Floresta'] for c in celulas]))
