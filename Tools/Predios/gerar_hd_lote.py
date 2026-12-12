"""Gera as versões HD (fonte inteira, sem redução) de várias estruturas, uma por vez, com o Blender em modo fundo.
Não precisa do editor. Lê o mapa id -> fonte em Saved/auditoria_aaa/fontes_alta_resolucao.txt e roda
Tools/Blender/estruturas_hd.py para cada id cujo SourceArt/Estruturas_HD/<id>.glb ainda não existe (não sobrescreve).
    python -I Tools/Predios/gerar_hd_lote.py <id> [<id> ...]
Imprime uma linha HD_LOTE {json} por id (tri, dims, segundos ou erro).
"""
import json
import os
import re
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/'
BLENDER = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
SCRIPT = os.path.join(RAIZ, 'Tools', 'Blender', 'estruturas_hd.py')
SAIDA = os.path.join(RAIZ, 'SourceArt', 'Estruturas_HD')
fontes = {}
for linha in open(os.path.join(RAIZ, 'Saved', 'auditoria_aaa', 'fontes_alta_resolucao.txt'), encoding='utf-8'):
    m = re.match(r'(\S+)\s.*fonte=(.+?\.glb) \(', linha)
    if m:
        fontes[m.group(1)] = m.group(2)
os.makedirs(SAIDA, exist_ok=True)
for eid in sys.argv[1:]:
    r = {'id': eid}
    dst = os.path.join(SAIDA, eid + '.glb')
    if eid not in fontes:
        r['erro'] = 'sem fonte no mapa'
    elif os.path.exists(dst):
        r['ja_existe'] = True
    else:
        t0 = time.time()
        p = subprocess.run([BLENDER, '-b', '--factory-startup', '--python', SCRIPT, '--', ORIGEM + fontes[eid], dst],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        info = [l for l in p.stdout.splitlines() if l.startswith('HD_ESTRUTURA ')]
        r['segundos'] = round(time.time() - t0)
        if info and os.path.exists(dst):
            d = json.loads(info[-1][13:])
            r.update({'tri': d.get('tri'), 'dims': d.get('dims'), 'imagens': d.get('imagens'),
                      'mb': round(os.path.getsize(dst) / 1e6)})
        else:
            r['erro'] = 'blender falhou: ' + (p.stderr or p.stdout)[-400:]
    print('HD_LOTE ' + json.dumps(r, ensure_ascii=False), flush=True)
