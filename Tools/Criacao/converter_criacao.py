"""Converte as peças da criação de personagem do original para GLB com esqueleto (só lê o original):
    python -I Tools/Criacao/converter_criacao.py [id ...]

Fonte: js/assets/criacao/<id>.js e js/assets/criacao/atl/<id>.js, gerados pelo conversor do próprio jogo
(tools/importar_criacao.py) a partir dos GLB de assets/Criar_Personagem: malhas com pele no esqueleto do jogo, JÁ
ENCAIXADAS em cada um dos 4 corpos (sem atravessar, validado no original), com cor, material e normais.

Saída (Data/Criacao/):
- <corpo>/<id>.glb: a peça no corpo, com o esqueleto do corpo (nomes do manequim UE5: root, pelvis, spine_01, head,
  hair, upperarm/lowerarm/hand, thigh/calf/foot _l/_r). Ossos das mechas com física (cFR…) viram o osso "hair"
  (cabelo preso à cabeça até a física entrar).
- Rostos, barbas e bigodes: 14 morph targets (7 controles do rosto, em +2 e −2), pela mesma fórmula do original
  (Criacao3D.deformarRosto, js/criacao/montagem.js), com as medidas do corpo.
- tex/<id>_tex.jpg (cor), _mat.jpg (R metal, G aspereza, B relevo), _nrm.jpg (normais), _iris.png (rostos).
- catalogo.json: o que foi gerado, por corpo.
Coordenadas: o espaço do modelo do original já é o da Unreal (X frente, Y direita, Z cima); 34 unidades = 1 m.
No glTF (Y para cima, metros): (x, y, z) → (x, z, y) / 34.
"""
import base64
import json
import math
import os
import struct
import sys

ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/'
CRIA = ORIGEM + 'js/assets/criacao/'
SAIDA = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Criacao/'
U = 1.0 / 34.0
CORPOS = ['corpo_m', 'corpo_f', 'corpo_am', 'corpo_af']
NOMES = {'hips': 'pelvis', 'torso': 'spine_01', 'head': 'head', 'hair': 'hair',
         'armLu': 'upperarm_l', 'armLf': 'lowerarm_l', 'handL': 'hand_l', 'armRu': 'upperarm_r', 'armRf': 'lowerarm_r',
         'handR': 'hand_r', 'thighL': 'thigh_l', 'shinL': 'calf_l', 'footL': 'foot_l', 'thighR': 'thigh_r',
         'shinR': 'calf_r', 'footR': 'foot_r'}
PAI = {'pelvis': 'root', 'spine_01': 'pelvis', 'head': 'spine_01', 'hair': 'head',
       'upperarm_l': 'spine_01', 'lowerarm_l': 'upperarm_l', 'hand_l': 'lowerarm_l',
       'upperarm_r': 'spine_01', 'lowerarm_r': 'upperarm_r', 'hand_r': 'lowerarm_r',
       'thigh_l': 'pelvis', 'calf_l': 'thigh_l', 'foot_l': 'calf_l', 'thigh_r': 'pelvis', 'calf_r': 'thigh_r', 'foot_r': 'calf_r'}
JUNTAS = ['root', 'pelvis', 'spine_01', 'head', 'hair', 'upperarm_l', 'lowerarm_l', 'hand_l', 'upperarm_r', 'lowerarm_r',
          'hand_r', 'thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r']
FORMA = ['rLargura', 'rMandibula', 'rQueixo', 'rNariz', 'rBoca', 'rOlhos', 'rSobrancelha']


def carregar(caminho):
    """O objeto da peça (linha do CRIA3D[...] = {...}) e as imagens (linhas .tex/.mat/.nrm/.iris)."""
    with open(caminho, encoding='utf-8') as f:
        texto = f.read()
    i = texto.index('] = {') + 4
    dados = json.loads(texto[i:].split('\n', 1)[0].rstrip().rstrip(';'))
    imagens = {}
    for linha in texto.split('\n'):
        for k in ('tex', 'mat', 'nrm', 'iris'):
            marca = '].%s = "' % k
            if marca in linha:
                imagens[k] = linha.split(marca, 1)[1].rsplit('"', 1)[0]
    return dados, imagens


# ------------------------------------------------------------------ matrizes (3×4, linha a linha, como no original)
def inversa(M):
    a, b, c, d, e, f, g, h, i = M[0], M[1], M[2], M[4], M[5], M[6], M[8], M[9], M[10]
    A, B, C = e * i - f * h, -(d * i - f * g), d * h - e * g
    det = a * A + b * B + c * C or 1e-9
    k = 1.0 / det
    o = [0.0] * 12
    o[0], o[1], o[2] = A * k, -(b * i - c * h) * k, (b * f - c * e) * k
    o[4], o[5], o[6] = B * k, (a * i - c * g) * k, -(a * f - c * d) * k
    o[8], o[9], o[10] = C * k, -(a * h - b * g) * k, (a * e - b * d) * k
    o[3] = -(o[0] * M[3] + o[1] * M[7] + o[2] * M[11])
    o[7] = -(o[4] * M[3] + o[5] * M[7] + o[6] * M[11])
    o[11] = -(o[8] * M[3] + o[9] * M[7] + o[10] * M[11])
    return o


def ortonormal(M):
    """Rotação sem escala (colunas X, Y, Z ortonormais) e a mesma origem: uma junta limpa para a Unreal."""
    x = [M[0], M[4], M[8]]
    y = [M[1], M[5], M[9]]

    def nor(v):
        l = math.sqrt(sum(c * c for c in v)) or 1.0
        return [c / l for c in v]

    def cruz(a, b):
        return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    x = nor(x)
    z = nor(cruz(x, y))
    y = cruz(z, x)
    return [x[0], y[0], z[0], M[3], x[1], y[1], z[1], M[7], x[2], y[2], z[2], M[11]]


def mul(A, B):
    o = [0.0] * 12
    for r in range(3):
        for c in range(4):
            o[r * 4 + c] = sum(A[r * 4 + k] * B[k * 4 + c] for k in range(3)) + (A[r * 4 + 3] if c == 3 else 0.0)
    return o


def para_gltf(M):
    """Matriz do espaço do original/Unreal → glTF (troca Y↔Z, metros), em coluna principal 4×4."""
    S = [0, 2, 1]
    G = [[0.0] * 4 for _ in range(4)]
    for r in range(3):
        for c in range(3):
            G[r][c] = M[S[r] * 4 + S[c]]
        G[r][3] = M[S[r] * 4 + 3] * U
    G[3][3] = 1.0
    return [G[r][c] for c in range(4) for r in range(4)]


IDENT = [1.0, 0, 0, 0, 0, 1.0, 0, 0, 0, 0, 1.0, 0]


def juntas_do_corpo(corpo_inv):
    """Pose de ligação (mundo) de cada junta da Unreal a partir das inversas do corpo."""
    W = {'root': IDENT}
    for orig, nome in NOMES.items():
        W[nome] = ortonormal(inversa(corpo_inv[orig])) if orig in corpo_inv else None
    if W['hair'] is None:
        W['hair'] = W['head']
    return W


# ------------------------------------------------------------------ malha
def b64(s):
    return base64.b64decode(s)


def decodificar(S, q):
    A, Wb, I = b64(S['a']), b64(S['w']), b64(S['i'])
    nv = len(A) // 16
    pos, nor, uv, cor, bi, bw = [], [], [], [], [], []
    for v in range(nv):
        k = v * 16
        px, py, pz, nx, ny, nz = struct.unpack_from('<6h', A, k)
        pos.append((px / q, py / q, pz / q))
        nor.append((nx / 32767.0, ny / 32767.0, nz / 32767.0))
        if S.get('cor'):
            r, g, b, m = struct.unpack_from('<4B', A, k + 12)
            cor.append((r / 255.0, g / 255.0, b / 255.0))
            uv.append((0.0, 0.0))
        else:
            u, w = struct.unpack_from('<2H', A, k + 12)
            uv.append((u / 65535.0, w / 65535.0))
        bi.append(tuple(Wb[v * 8 + j] for j in range(4)))
        bw.append(tuple(Wb[v * 8 + 4 + j] / 255.0 for j in range(4)))
    idx = list(struct.unpack('<%dH' % (len(I) // 2), I))
    return {'pos': pos, 'nor': nor, 'uv': uv, 'cor': cor, 'bi': bi, 'bw': bw, 'idx': idx, 'ossos': S['ossos'],
            'regiao': S.get('regiao') or S.get('nome')}


def deformar_rosto(P, md, f):
    """Criacao3D.deformarRosto do original (js/criacao/montagem.js), ponto a ponto."""
    hh = md['topo'] - md['pescoco']
    L, cy = md['largCabeca'], md['cy']
    frente = md['cx'] + md['profCabeca'] * 0.5
    nz, frenteP = md['nariz'], md['cx'] + md['profPescoco'] * 0.5

    def ga(d2, r):
        return math.exp(-d2 / (r * r))

    def passo(a, b, x):
        t = max(0.0, min(1.0, (x - a) / (b - a)))
        return t * t * (3 - 2 * t)
    queixo, nariz, boca = (frente - 0.3, cy, nz - 0.3 * hh), (frente - 0.9, cy, nz + 0.02 * hh), (frente - 0.4, cy, nz - 0.15 * hh)
    olhos = [(frente - 0.9, cy + s * 0.19 * L, nz + 0.16 * hh) for s in (-1, 1)]
    sobr = [(frente - 0.6, cy + s * 0.2 * L, nz + 0.27 * hh) for s in (-1, 1)]
    zJ = nz - 0.22 * hh
    out = []
    for x, y, z in P:
        w = max(passo(md['corte'] + 0.15, md['corte'] + 0.9, z), passo(frenteP + 0.1, frenteP + 0.6, x))
        if w <= 0:
            out.append((x, y, z))
            continue
        dy = y - cy
        frenteW = passo(md['cx'] - 0.1 * md['profCabeca'], md['cx'] + 0.25 * md['profCabeca'], x)
        if f.get('rLargura'):
            y += dy * 0.05 * f['rLargura'] * w * frenteW * passo(md['topo'] - 0.1 * hh, md['topo'] - 0.45 * hh, z)
        if f.get('rMandibula'):
            y += dy * 0.11 * f['rMandibula'] * w * ga((z - zJ) ** 2, 0.15 * hh) * passo(0.05 * L, 0.3 * L, abs(dy))
        if f.get('rQueixo'):
            g = w * ga((x - queixo[0]) ** 2 + (y - queixo[1]) ** 2 + (z - queixo[2]) ** 2, 0.2 * hh)
            x += 0.32 * f['rQueixo'] * g
            z -= 0.2 * f['rQueixo'] * g
        if f.get('rBoca'):
            y += dy * 0.15 * f['rBoca'] * w * frenteW * math.exp(-((z - boca[2]) ** 2) / (0.07 * hh) ** 2 - (dy * dy) / (0.25 * L) ** 2)
        if f.get('rNariz'):
            g = w * ga((x - nariz[0]) ** 2 + (y - nariz[1]) ** 2 + (z - nariz[2]) ** 2, 0.13 * hh)
            k = 0.18 * f['rNariz'] * g
            x, y, z = x + (x - nariz[0]) * k, y + (y - nariz[1]) * k, z + (z - nariz[2]) * k
        if f.get('rOlhos'):
            for e in olhos:
                g = w * ga((x - e[0]) ** 2 + (y - e[1]) ** 2 + (z - e[2]) ** 2, 0.09 * hh)
                k = 0.12 * f['rOlhos'] * g
                x, y, z = x + (x - e[0]) * k, y + (y - e[1]) * k, z + (z - e[2]) * k
        if f.get('rSobrancelha'):
            for e in sobr:
                z += 0.17 * f['rSobrancelha'] * w * ga((x - e[0]) ** 2 + (y - e[1]) ** 2 + (z - e[2]) ** 2, 0.12 * hh)
        out.append((x, y, z))
    return out


# ------------------------------------------------------------------ glTF
class Glb:
    def __init__(self):
        self.bin = bytearray()
        self.g = {'asset': {'version': '2.0', 'generator': 'EclipseZero converter_criacao.py'}, 'buffers': [], 'bufferViews': [],
                  'accessors': [], 'nodes': [], 'meshes': [], 'skins': [], 'scenes': [{'nodes': []}], 'scene': 0}

    def dados(self, raw, alvo=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        vista = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(raw)}
        if alvo:
            vista['target'] = alvo
        self.bin += raw
        self.g['bufferViews'].append(vista)
        return len(self.g['bufferViews']) - 1

    def acessor(self, valores, tipo, comp, n_comp, alvo=None, limites=False, normalizado=False):
        fmt = {5126: 'f', 5123: 'H', 5121: 'B'}[comp]
        plano = [c for v in valores for c in (v if isinstance(v, (tuple, list)) else (v,))]
        raw = struct.pack('<%d%s' % (len(plano), fmt), *plano)
        a = {'bufferView': self.dados(raw, alvo), 'componentType': comp, 'count': len(valores), 'type': tipo}
        if normalizado:
            a['normalized'] = True
        if limites:
            a['min'] = [min(v[i] for v in valores) for i in range(n_comp)]
            a['max'] = [max(v[i] for v in valores) for i in range(n_comp)]
        self.g['accessors'].append(a)
        return len(self.g['accessors']) - 1

    def salvar(self, caminho):
        while len(self.bin) % 4:
            self.bin.append(0)
        self.g['buffers'] = [{'byteLength': len(self.bin)}]
        js = json.dumps(self.g, separators=(',', ':')).encode('utf-8')
        while len(js) % 4:
            js += b' '
        total = 12 + 8 + len(js) + 8 + len(self.bin)
        with open(caminho, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, total))
            f.write(struct.pack('<II', len(js), 0x4E4F534A) + js)
            f.write(struct.pack('<II', len(self.bin), 0x004E4942) + bytes(self.bin))


def gl(p):
    return (p[0] * U, p[2] * U, p[1] * U)


def gl_n(n):
    return (n[0], n[2], n[1])


def montar_glb(peca_id, partes, W, md, morfos, caminho, inverter=False):
    G = Glb()
    # esqueleto: nós com a transformação local (pai⁻¹ · mundo)
    no_de = {}
    for nome in JUNTAS:
        pai = PAI.get(nome)
        local = W[nome] if not pai else mul(inversa(W[pai]), W[nome])
        G.g['nodes'].append({'name': nome, 'matrix': para_gltf(local)})
        no_de[nome] = len(G.g['nodes']) - 1
    for nome in JUNTAS:
        filhos = [no_de[f] for f, p in PAI.items() if p == nome]
        if filhos:
            G.g['nodes'][no_de[nome]]['children'] = filhos
    ibm = [para_gltf(inversa(W[n])) for n in JUNTAS]
    G.g['skins'].append({'joints': [no_de[n] for n in JUNTAS], 'skeleton': no_de['root'],
                         'inverseBindMatrices': G.acessor(ibm, 'MAT4', 5126, 16)})
    prims = []
    nomes_alvos = []
    for parte in partes:
        mapa = [JUNTAS.index(NOMES.get(o, 'hair')) for o in parte['ossos']]   # mechas (cFR…) → hair
        juntas = [tuple(mapa[j] if parte['bw'][v][k] > 0 else 0 for k, j in enumerate(parte['bi'][v])) for v in range(len(parte['bi']))]
        pesos = []
        for w in parte['bw']:
            s = sum(w) or 1.0
            pesos.append(tuple(c / s for c in w))
        attrs = {'POSITION': G.acessor([gl(p) for p in parte['pos']], 'VEC3', 5126, 3, 34962, True),
                 'NORMAL': G.acessor([gl_n(n) for n in parte['nor']], 'VEC3', 5126, 3, 34962),
                 'TEXCOORD_0': G.acessor(parte['uv'], 'VEC2', 5126, 2, 34962),
                 'JOINTS_0': G.acessor(juntas, 'VEC4', 5121, 4, 34962),
                 'WEIGHTS_0': G.acessor(pesos, 'VEC4', 5126, 4, 34962)}
        if parte['cor']:
            attrs['COLOR_0'] = G.acessor(parte['cor'], 'VEC3', 5126, 3, 34962)
        idx = parte['idx']
        if inverter:
            idx = [idx[i + o] for i in range(0, len(idx), 3) for o in (0, 2, 1)]
        # um material por região do corpo (tronco, braços, mãos, pernas, pés): a Unreal esconde a seção que fica
        # dentro da armadura (o original some com o que fica dentro das botas, luvas, calças e capuz)
        nome_mat = parte['regiao'] if parte.get('regiao') and peca_id.startswith('corpo_') else peca_id
        mats = G.g.setdefault('materials', [])
        if nome_mat not in [m['name'] for m in mats]:
            mats.append({'name': nome_mat, 'pbrMetallicRoughness': {'baseColorFactor': [1, 1, 1, 1], 'metallicFactor': 0.0}})
        prim = {'attributes': attrs, 'indices': G.acessor(idx, 'SCALAR', 5123, 1, 34963), 'mode': 4,
                'material': [m['name'] for m in mats].index(nome_mat)}
        if morfos:
            alvos = []
            nomes_alvos = []
            for campo in FORMA:
                for sinal, sufixo in ((2, 'mais'), (-2, 'menos')):
                    P2 = deformar_rosto(parte['pos'], md, {campo: sinal})
                    delta = [gl((b[0] - a[0], b[1] - a[1], b[2] - a[2])) for a, b in zip(parte['pos'], P2)]
                    alvos.append({'POSITION': G.acessor(delta, 'VEC3', 5126, 3, 34962, True)})
                    nomes_alvos.append('%s_%s' % (campo, sufixo))
            prim['targets'] = alvos
        prims.append(prim)
    malha = {'name': peca_id, 'primitives': prims}
    if nomes_alvos:
        malha['extras'] = {'targetNames': nomes_alvos}
        malha['weights'] = [0.0] * len(nomes_alvos)
    G.g['meshes'].append(malha)
    G.g['nodes'].append({'name': peca_id, 'mesh': 0, 'skin': 0})
    G.g['scenes'][0]['nodes'] = [no_de['root'], len(G.g['nodes']) - 1]
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    G.salvar(caminho)


def gravar_imagens(peca_id, imagens):
    os.makedirs(SAIDA + 'tex', exist_ok=True)
    feitos = []
    for k, uri in imagens.items():
        cab, dado = uri.split(',', 1)
        ext = 'png' if 'png' in cab else ('webp' if 'webp' in cab else 'jpg')
        with open(SAIDA + 'tex/%s_%s.%s' % (peca_id, k, ext), 'wb') as f:
            f.write(base64.b64decode(dado))
        feitos.append('%s_%s.%s' % (peca_id, k, ext))
    return feitos


def main():
    with open(CRIA + 'catalogo.js', encoding='utf-8') as f:
        t = f.read()
    catalogo = json.loads(t[t.index('['):t.rindex(']') + 1])
    pedidos = sys.argv[1:]
    corpos = {}
    for c in CORPOS:
        d, img = carregar(CRIA + c + '.js')
        corpos[c] = (d, img)
    rel = {'corpos': {}, 'pecas': {}, 'erros': []}
    inverter = os.environ.get('EZ_INVERTER') == '1'
    for c, (d, img) in corpos.items():
        W = juntas_do_corpo(d['inv'])
        if pedidos and c not in pedidos:
            continue
        partes = [decodificar(S, d['q']) for S in d['skins']]
        montar_glb(c, partes, W, d['medida'], False, SAIDA + '%s/%s.glb' % (c, c), inverter)
        rel['corpos'][c] = {'altura_m': round(d['altura'] * U, 3), 'texturas': gravar_imagens(c, img), 'medida': d['medida']}
    for item in catalogo:
        pid = item['id']
        if item.get('tipo') == 'corpo' or not item.get('convertido') or (pedidos and pid not in pedidos):
            continue
        if not os.path.exists(CRIA + pid + '.js'):
            continue
        try:
            d, img = carregar(CRIA + pid + '.js')
            if os.path.exists(CRIA + 'atl/' + pid + '.js'):
                x, _ = carregar(CRIA + 'atl/' + pid + '.js')
                for k, v in x.items():
                    d[k] = dict(d.get(k) or {}, **v)
            morfos = d.get('tipo') in ('rosto', 'barba')
            feitos = []
            for c, (B, _) in corpos.items():
                fonte = (d.get('porCorpo') or {}).get(c)
                if not fonte:
                    continue
                inv = dict(B['inv'], **((d.get('inv') or {}).get(c) or {}))
                partes = [decodificar(S, d['q']) for S in fonte]
                montar_glb(pid, partes, juntas_do_corpo(inv), B['medida'], morfos, SAIDA + '%s/%s.glb' % (c, pid), inverter)
                feitos.append(c)
            rel['pecas'][pid] = {'tipo': d.get('tipo'), 'vaga': d.get('vaga') or item.get('vaga'), 'nome': item.get('nome'),
                                 'classe': item.get('classe'), 'nivel': item.get('nivel'), 'corpos': feitos,
                                 'texturas': gravar_imagens(pid, img), 'morfos': morfos, 'esconde': d.get('esconde'),
                                 'iris': (d.get('ajuste') or {}).get('iris')}
        except Exception as e:
            rel['erros'].append('%s: %s' % (pid, e))
    caminho = SAIDA + 'catalogo.json'
    anterior = {}
    if pedidos and os.path.exists(caminho):
        with open(caminho, encoding='utf-8') as f:
            anterior = json.load(f)
        for k in ('corpos', 'pecas'):
            anterior.setdefault(k, {}).update(rel[k])
        anterior['erros'] = rel['erros']
        rel = anterior
    with open(caminho, 'w', encoding='utf-8') as f:
        json.dump(rel, f, ensure_ascii=False, indent=1)
    print('CONVERSAO ' + json.dumps({'corpos': len(rel['corpos']), 'pecas': len(rel['pecas']), 'erros': rel['erros'][:5]}, ensure_ascii=False))


if __name__ == '__main__':
    main()
