"""Perfis dos mundos gerados (o mesmo pipeline faz o mundo de 8 km e o de ~20 km).
Os scripts aceitam o argumento 'mundo=20k'; sem ele, usam o 8k (nada muda para o mundo existente).

8k : 32 componentes × 127 quads × 2 m = 8.128 m por lado (66 km², ~24 km² de terra). Regiões ×4 nos lados.
20k: 52 componentes × 127 quads × 3 m = 19.812 m por lado (392 km², ~143 km² de terra, a área de The Witcher 3,
     ~136 km² no jogo base). Mesma arte e mesmas proporções: escala ×2,4375 (S e FATOR), relevo de 6.605² amostras
     (abaixo do limite de importação de 8.161²).
"""
import sys

PERFIS = {
    '8k': {'nome': '8k', 'componentes': 32, 'quad_m': 2.0, 'fator': 4.0, 's': 4.6, 'dados': 'Data/Mundo8k',
           'mapa': '/Game/EclipseZero/Maps/L_Eclipse_Mundo_8k', 'rotulo': '8k'},
    '20k': {'nome': '20k', 'componentes': 52, 'quad_m': 3.0, 'fator': 4.0 * 2.4375, 's': 4.6 * 2.4375,
            'dados': 'Data/Mundo20k', 'mapa': '/Game/EclipseZero/Maps/L_Eclipse_Mundo_20k', 'rotulo': '20k'},
}


def perfil(argv=None):
    for a in (argv if argv is not None else sys.argv[1:]):
        if a.startswith('mundo='):
            return PERFIS[a.split('=', 1)[1]]
    return PERFIS['8k']


def args_sem_perfil(argv=None):
    return [a for a in (argv if argv is not None else sys.argv[1:]) if not a.startswith('mundo=')]
