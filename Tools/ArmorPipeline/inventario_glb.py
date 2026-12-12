"""Inventário dos GLB de armadura/espada (Fase 0, só leitura; Python do sistema):
    python Tools/ArmorPipeline/inventario_glb.py
Lê o JSON de cada SourceArt/Armor/Raw/*.glb: triângulos e vértices (contas dos acessores, valem também com Draco),
extensões, texturas (tipo e tamanho pelo cabeçalho da imagem quando é PNG/WebP/JPEG), materiais, escala dos nós e
caixa (min/max do POSITION). Grava Saved/ArmorPipeline/inventario_glb.json e imprime uma tabela."""
import glob
import json
import os
import struct

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAI = os.path.join(RAIZ, 'Saved', 'ArmorPipeline')
os.makedirs(SAI, exist_ok=True)


def tamanho_imagem(b):
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', b[16:24])
    if b[:4] == b'RIFF' and b[8:12] == b'WEBP':
        ch = b[12:16]
        if ch == b'VP8X':
            w = 1 + int.from_bytes(b[24:27], 'little'); h = 1 + int.from_bytes(b[27:30], 'little'); return (w, h)
        if ch == b'VP8 ':
            w, h = struct.unpack('<HH', b[26:30]); return (w & 0x3fff, h & 0x3fff)
        if ch == b'VP8L':
            v = int.from_bytes(b[21:25], 'little'); return ((v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1)
    if b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF: i += 1; continue
            m = b[i + 1]
            if m in (0xC0, 0xC2):
                h, w = struct.unpack('>HH', b[i + 5:i + 9]); return (w, h)
            i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0]
    return None


res = []
for f in sorted(glob.glob(os.path.join(RAIZ, 'SourceArt', 'Armor', 'Raw', '*.glb'))):
    d = open(f, 'rb').read()
    jl = struct.unpack('<I', d[12:16])[0]
    j = json.loads(d[20:20 + jl])
    binoff = 20 + jl + 8
    tri = vert = 0
    mins, maxs = [1e9] * 3, [-1e9] * 3
    for m in j.get('meshes', []):
        for p in m['primitives']:
            if 'indices' in p:
                tri += j['accessors'][p['indices']]['count'] // 3
            pa = j['accessors'][p['attributes']['POSITION']]
            vert += pa['count']
            if 'min' in pa:
                mins = [min(a, b) for a, b in zip(mins, pa['min'])]; maxs = [max(a, b) for a, b in zip(maxs, pa['max'])]
    imgs = []
    for im in j.get('images', []):
        bv = j['bufferViews'][im['bufferView']] if 'bufferView' in im else None
        tam = tamanho_imagem(d[binoff + bv.get('byteOffset', 0): binoff + bv.get('byteOffset', 0) + 64]) if bv else None
        imgs.append([im.get('mimeType'), tam])
    escalas = [n.get('scale') for n in j.get('nodes', []) if n.get('scale')]
    mats = []
    for mt in j.get('materials', []):
        pbr = mt.get('pbrMetallicRoughness', {})
        mats.append({'nome': mt.get('name'), 'cor': 'baseColorTexture' in pbr, 'mr': 'metallicRoughnessTexture' in pbr,
                     'normal': 'normalTexture' in mt, 'emissivo': 'emissiveTexture' in mt, 'doisLados': mt.get('doubleSided', False)})
    ext = [round(b - a, 3) for a, b in zip(mins, maxs)]
    # simetria em X: compara metade positiva e negativa da caixa
    res.append({'arquivo': os.path.basename(f), 'MB': round(len(d) / 1e6, 1), 'tri': tri, 'vert': vert, 'v_por_tri': round(vert / max(1, tri), 2),
                'extensoes': j.get('extensionsUsed', []), 'imagens': imgs, 'materiais': mats, 'escalas_nos': escalas[:3],
                'skins': len(j.get('skins', [])), 'animacoes': len(j.get('animations', [])), 'caixa_min': [round(v, 3) for v in mins],
                'caixa_max': [round(v, 3) for v in maxs], 'tamanho': ext, 'gerador': j.get('asset', {}).get('generator')})
json.dump(res, open(os.path.join(SAI, 'inventario_glb.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for r in res:
    print('%-32s %6.1fMB tri %9d v/t %4.2f ext %-48s img %s tam %s esc %s' % (r['arquivo'][:32], r['MB'], r['tri'], r['v_por_tri'],
          ','.join(e.replace('KHR_', '').replace('EXT_', '') for e in r['extensoes'])[:48],
          [f"{m.split('/')[-1] if m else '?'}{t[0] if t else ''}" for m, t in r['imagens']], r['tamanho'], r['escalas_nos'][:1]))
