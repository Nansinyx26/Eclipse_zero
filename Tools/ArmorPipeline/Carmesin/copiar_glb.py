"""Copia os conjuntos de armadura Level 30 (Meshy, 7 peças por classe) da pasta do jogo web Ruínas de Carmesin para
SourceArt/Armor/Raw/Carmesin/<classe>/<peça>.glb, com nomes padronizados (python do sistema, só copia):
    python -I Tools/ArmorPipeline/Carmesin/copiar_glb.py "<pasta game_ruinas_de_carmesin-main>"
Peças: peitoral, calca, botas (par), luvas (par), capa, capuz, amuleto. Imprime COPIAR_GLB {json}."""
import json
import os
import shutil
import sys
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ORIG = os.path.join(sys.argv[1], 'assets', 'Criar_Personagem', 'Armaduras_Level_30')
DEST = os.path.join(RAIZ, 'SourceArt', 'Armor', 'Raw', 'Carmesin')
CLASSES = {'guerreiro': 'Classe_Guerreiro_nvl30', 'mago': 'Classe_Mago_nvl30', 'assassino': 'Classe_Assassino_nvl30',
           'patrulheiro': 'Classe_Patrulheiro_nvl30', 'guardiao': 'Guardião_Arcano_nvl30'}
# palavra-chave do nome original (sem acento, minúsculo) -> peça
CHAVES = [('peitoral', 'peitoral'), ('armadura', 'peitoral'), ('amardura', 'peitoral'), ('calca', 'calca'),
          ('bota', 'botas'), ('luva', 'luvas'), ('capa', 'capa'), ('capuz', 'capuz'), ('amul', 'amuleto')]


def simples(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


r = {}
for cid, pasta in CLASSES.items():
    os.makedirs(os.path.join(DEST, cid), exist_ok=True)
    r[cid] = {}
    for f in sorted(os.listdir(os.path.join(ORIG, pasta))):
        if not f.lower().endswith('.glb'):
            continue
        peca = next((p for k, p in CHAVES if k in simples(f)), None)
        if not peca or peca in r[cid]:
            r[cid].setdefault('_ignorados', []).append(f)
            continue
        alvo = os.path.join(DEST, cid, peca + '.glb')
        if not os.path.exists(alvo) or os.path.getsize(alvo) != os.path.getsize(os.path.join(ORIG, pasta, f)):
            shutil.copy2(os.path.join(ORIG, pasta, f), alvo)
        r[cid][peca] = f
    faltam = {'peitoral', 'calca', 'botas', 'luvas', 'capa', 'capuz', 'amuleto'} - set(r[cid])
    if faltam:
        r[cid]['_faltam'] = sorted(faltam)
json.dump(r, open(os.path.join(DEST, 'origem.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('COPIAR_GLB ' + json.dumps(r, ensure_ascii=False))
