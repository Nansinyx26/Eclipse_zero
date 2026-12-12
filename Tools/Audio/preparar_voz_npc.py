"""Prepara a DUBLAGEM de um morador do jogo original para a Unreal (DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md §3.4),
SEM a Unreal aberta:
    python -I Tools/Audio/preparar_voz_npc.py <id> [<id> ...]      (ex.: aur_bento)   |   todos
Para cada fala da ficha (tools/dublagem/falas.json do original: ola, temas, rumores, extras) calcula o código
= FNV-1a de 32 bits sobre as unidades UTF-16 do texto (o mesmo cálculo do js/mundo/vozes.js e do gerar_falas.py),
acha dublagem/npcs/<id>/<código>.mp3 e converte para WAV mono 48 kHz 16 bits (ffmpeg) em
Data/Audio/VO/NPCs/<id>/<código>.wav — fora do Content; o original não é tocado (só leitura).
Grava Data/Audio/VO/NPCs/<id>/falas.json: [{codigo, tipo, texto, duracao_s, wav}] + a voz usada no original.
A importação para /Game/EclipseZero/Audio/VO/NPCs/<id>/ é feita depois, no editor. Imprime VOZ_NPC {json}."""
import json
import os
import re
import subprocess
import sys

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
ORIG = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/'
FFMPEG = 'C:/Users/Nan/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-8.1.1-full_build/bin/ffmpeg.exe'


def codigo(txt):
    """FNV-1a de 32 bits sobre as unidades UTF-16 do texto (igual ao original)."""
    h = 0x811c9dc5
    b = txt.encode('utf-16-le')
    for i in range(0, len(b), 2):
        h ^= b[i] | (b[i + 1] << 8)
        h = (h * 0x01000193) & 0xffffffff
    return '%08x' % h


povo = {p['id']: p for p in json.load(open(ORIG + 'tools/dublagem/falas.json', encoding='utf-8'))['povo']}
_t = open(ORIG + 'js/assets/vozes_npcs.js', encoding='utf-8').read()
MANIF = json.loads(re.search(r'const VOZES_NPC = (\{.*?\});', _t, re.S).group(1))
ids = sys.argv[1:] or ['aur_bento']
if ids == ['todos']:
    ids = sorted(povo)
res = {}
for nid in ids:
    p = povo.get(nid)
    r = {'falas': 0, 'convertidas': 0, 'sem_audio': [], 'erros': []}
    if not p:
        r['erros'].append('morador sem ficha de dublagem')
        res[nid] = r
        continue
    m = MANIF.get(nid, {})
    dur = dict(m.get('falas') or {})
    dur.update(m.get('extras') or {})
    dest = RAIZ + 'Data/Audio/VO/NPCs/%s/' % nid
    os.makedirs(dest, exist_ok=True)
    tabela = []
    for tipo in ('ola', 'temas', 'rumores', 'extras'):
        for txt in p.get(tipo) or []:
            if not isinstance(txt, str) or not txt.strip():
                continue
            r['falas'] += 1
            c = codigo(txt)
            mp3 = ORIG + 'dublagem/npcs/%s/%s.mp3' % (nid, c)
            wav = dest + c + '.wav'
            if not os.path.exists(mp3):
                r['sem_audio'].append(txt[:40])
                continue
            if not os.path.exists(wav) or os.path.getmtime(wav) < os.path.getmtime(mp3):
                p_ = subprocess.run([FFMPEG, '-v', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', '48000', '-sample_fmt', 's16', wav],
                                    capture_output=True, text=True)
                if p_.returncode != 0:
                    r['erros'].append('%s: %s' % (c, p_.stderr.strip()[:120]))
                    continue
            r['convertidas'] += 1
            tabela.append({'codigo': c, 'tipo': tipo, 'texto': txt, 'duracao_s': dur.get(c), 'wav': wav[len(RAIZ):]})
    json.dump({'id': nid, 'nome': p.get('nome'), 'voz_original': m.get('voz'), 'falas': tabela},
              open(dest + 'falas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    r['duracao_total_s'] = round(sum(f['duracao_s'] or 0 for f in tabela), 2)
    res[nid] = r
print('VOZ_NPC ' + json.dumps(res, ensure_ascii=True))
