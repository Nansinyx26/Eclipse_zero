"""Perfis dos mundos gerados (o mesmo pipeline faz o mundo de 8 km e o de ~20 km).
Os scripts aceitam o argumento 'mundo=20k'; sem ele, usam o 8k (nada muda para o mundo existente).

8k : 32 componentes × 127 quads × 2 m = 8.128 m por lado (66 km², ~24 km² de terra). Regiões ×4 nos lados.
20k: 52 componentes × 127 quads × 3 m = 19.812 m por lado (392 km², ~143 km² de terra, a área de The Witcher 3,
     ~136 km² no jogo base). Mesma arte e mesmas proporções: escala ×2,4375 (S e FATOR), relevo de 6.605² amostras
     (abaixo do limite de importação de 8.161²).
30k: 59 componentes × 127 quads × 4 m = 29.972 m por lado (898 km²), pedido do usuário em 2026-12-12 ("30 km, um
     terreno só"). Escala ×3,6875 do 8k, relevo de 7.494² amostras (abaixo de 8.161²). Quad de 4 m: relevo um pouco
     menos detalhado de perto que o de 3 m do 20k. Dados em Data/Mundo30k.
"""
import sys

PERFIS = {
    '8k': {'nome': '8k', 'componentes': 32, 'quad_m': 2.0, 'fator': 4.0, 's': 4.6, 'dados': 'Data/Mundo8k',
           'mapa': '/Game/EclipseZero/Maps/L_Eclipse_Mundo_8k', 'rotulo': '8k'},
    '20k': {'nome': '20k', 'componentes': 52, 'quad_m': 3.0, 'fator': 4.0 * 2.4375, 's': 4.6 * 2.4375,
            'dados': 'Data/Mundo20k', 'mapa': '/Game/EclipseZero/Maps/L_Eclipse_Mundo_20k', 'rotulo': '20k'},
    '30k': {'nome': '30k', 'componentes': 59, 'quad_m': 4.0, 'fator': 4.0 * 3.6875, 's': 4.6 * 3.6875,
            'dados': 'Data/Mundo30k', 'mapa': '/Game/EclipseZero/Maps/L_Eclipse_Mundo_30k', 'rotulo': '30k'},
}


def perfil(argv=None):
    for a in (argv if argv is not None else sys.argv[1:]):
        if a.startswith('mundo='):
            return PERFIS[a.split('=', 1)[1]]
    return PERFIS['8k']


def args_sem_perfil(argv=None):
    return [a for a in (argv if argv is not None else sys.argv[1:]) if not a.startswith('mundo=')]


def salvar_mapa(P=None, extras=('/Game/EclipseZero/Mundo/Terreno/',)):
    """Salva SÓ o mapa do perfil (pacote do mapa + atores/objetos externos do World Partition) e os assets do terreno.
    Nunca 'Save All': o editor é compartilhado entre sessões, e texturas do Fab ficam sujas só por carregar
    (pedido do coordenador da fila do editor, 2026-12-12). Devolve {'salvos': n, 'ok': bool, 'fora': n_sujos_ignorados}."""
    import unreal
    P = P or perfil()
    mapa = P['mapa']
    rel = mapa[len('/Game/'):]
    prefixos = (mapa, '/Game/__ExternalActors__/' + rel + '/', '/Game/__ExternalObjects__/' + rel + '/') + tuple(extras)
    L = unreal.EditorLoadingAndSavingUtils
    todos = list(L.get_dirty_map_packages()) + list(L.get_dirty_content_packages())
    meus = [p for p in todos if p.get_name() == mapa or p.get_name().startswith(prefixos)]
    ok = L.save_packages(meus, True) if meus else True
    return {'salvos': len(meus), 'ok': bool(ok), 'fora': len(todos) - len(meus)}
