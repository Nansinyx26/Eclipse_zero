"""KIT MODULAR DE MURALHA MEDIEVAL (refinamento AAA, prioridade 2; Blender 5.2 em segundo plano):
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/Muralhas/gerar_kit_muralha.py -- [peça ...]
Geometria REAL de alvenaria (não textura sobre caixa): cada pedra é um bloco com chanfro, saliente do núcleo de
argamassa, com tamanho, recuo e giro levemente diferentes; fiadas desencontradas; base em talude; cordão de pedra na
altura da passarela; parapeito com merlões, seteiras e capeamento; lajes na passarela.
Peças (metros, origem no chão, no centro da peça; X = comprimento, Y = espessura, +Y = lado de fora):
  muralha_reta     8 × 2,4 m, passarela a 7 m, parapeito externo de 1,7 m com 5 merlões (seteira em 2)
  contraforte      pilar em talude de 1,6 m de largura encostado do lado de fora (até 6,2 m)
  torre_redonda    raio 3,4 m, 13 m, base em talude, mísulas e coroa de merlões, seteiras
  portao           corpo de 11 m × 3,2 m com arco de aduelas (4 × 5,6 m), pilastras, nicho de brasão e parapeito
  portao_folhas    duas folhas de madeira com ferragens (abrem para dentro) — peça separada para o mecanismo
  portao_grade     grade levadiça de ferro (desliza para cima) — peça separada
Materiais (slots): 0 PedraMuralha, 1 Argamassa, 2 Ferro, 3 Madeira.
Vertex color: R = tom de cada pedra (0–1, sorteio), G = sujeira (perto do chão e sob o cordão), B = musgo (manchas).
Os mesmos dados vão em UV1 = (tom, sujeira) e UV2 = (musgo, 0), que é o que o material lê (a importação da Unreal
descartou as cores de vértice; ver BUGS 2026-11-30).
UV: projeção de caixa a 1 m por repetição, com deslocamento sorteado por pedra (a textura não se repete igual).
Saída: Data/Muralhas/SM_Muralha_<Peca>.glb"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
SAIDA = RAIZ + 'Data/Muralhas/'
os.makedirs(SAIDA, exist_ok=True)
pedidos = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MAT = ['PedraMuralha', 'Argamassa', 'Ferro', 'Madeira']


class Malha:
    """Acumula blocos num bmesh único com material, vertex color e UV por bloco."""

    def __init__(self, nome, semente):
        self.nome = nome
        self.bm = bmesh.new()
        self.cor = self.bm.loops.layers.color.new('Col')
        self.uv = self.bm.loops.layers.uv.new('UVMap')
        # os mesmos dados do vertex color em UVs extras: a importação glTF da Unreal (Interchange) descartou as cores
        # de vértice (has_vertex_colors = false); UV sempre chega. UV1 = (tom, sujeira), UV2 = (musgo, 0)
        self.dados = self.bm.loops.layers.uv.new('Dados')
        self.musgo = self.bm.loops.layers.uv.new('Musgo')
        self.rnd = random.Random(semente)

    def bloco(self, centro, tam, rot=Matrix.Identity(3), mat=0, chanfro=0.03, tom=None, sujeira=0.0, musgo=0.0, uv_esc=1.0):
        """Caixa (tam em metros) com chanfro, girada por rot, no centro dado."""
        r = self.rnd
        res = bmesh.ops.create_cube(self.bm, size=1.0)
        vs = res['verts']
        S = Matrix.Diagonal((tam[0], tam[1], tam[2])).to_4x4()
        bmesh.ops.transform(self.bm, matrix=S, verts=vs)
        if chanfro > 0:
            arestas = list({e for v in vs for e in v.link_edges})
            c = min(chanfro, min(tam) * 0.3)
            out = bmesh.ops.bevel(self.bm, geom=arestas, offset=c, segments=2, affect='EDGES', profile=0.6)
            # o chanfro troca vértices e faces: o bloco = tudo ligado aos vértices que restaram + os novos
            vs = [v for v in vs if v.is_valid] + list(out.get('verts', []))
        faces = list({f for v in vs for f in v.link_faces})
        vs = list({v for f in faces for v in f.verts})
        M = Matrix.Translation(Vector(centro)) @ rot.to_4x4()
        bmesh.ops.transform(self.bm, matrix=M, verts=vs)
        tom = r.random() if tom is None else tom
        ou, ov = r.random() * 4.0, r.random() * 4.0
        for f in faces:
            f.material_index = mat
            n = f.normal
            ax = max(range(3), key=lambda k: abs(n[k]))
            for lp in f.loops:
                p = lp.vert.co
                if ax == 0:
                    u, v = p.y, p.z
                elif ax == 1:
                    u, v = p.x, p.z
                else:
                    u, v = p.x, p.y
                lp[self.uv].uv = (u / uv_esc + ou, v / uv_esc + ov)
                suj = min(1.0, sujeira + max(0.0, 1.2 - p.z) * 0.35)
                lp[self.cor] = (tom, suj, musgo, 1.0)
                lp[self.dados].uv = (tom, suj)
                lp[self.musgo].uv = (musgo, 0.0)
        return faces

    def cilindro(self, centro, raio, altura, segs=48, mat=1, tom=0.5):
        """Cilindro (núcleo da torre) com UV cilíndrico a 1 m por repetição."""
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs, radius1=raio, radius2=raio,
                                    depth=altura)
        vs = res['verts']
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(Vector(centro)), verts=vs)
        faces = list({f for v in vs for f in v.link_faces})
        for f in faces:
            f.material_index = mat
            topo = abs(f.normal.z) > 0.5
            for lp in f.loops:
                p = lp.vert.co
                if topo:
                    u, v = p.x, p.y
                else:
                    u, v = math.atan2(p.y - centro[1], p.x - centro[0]) * raio, p.z
                lp[self.uv].uv = (u, v)
                suj = min(1.0, max(0.0, 1.2 - p.z) * 0.35)
                lp[self.cor] = (tom, suj, 0.0, 1.0)
                lp[self.dados].uv = (tom, suj)
                lp[self.musgo].uv = (0.0, 0.0)
        return faces

    def salvar(self):
        me = bpy.data.meshes.new(self.nome)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for n in MAT:
            m = bpy.data.materials.get(n) or bpy.data.materials.new(n)
            me.materials.append(m)
        ob = bpy.data.objects.new(self.nome, me)
        bpy.context.scene.collection.objects.link(ob)
        for p in me.polygons:
            p.use_smooth = False
        # cor de vértice ativa e de render (o exportador glTF só leva a ativa) e o UV de textura como principal
        if 'Col' in me.color_attributes:
            me.color_attributes.active_color = me.color_attributes['Col']
            me.color_attributes.render_color_index = list(me.color_attributes).index(me.color_attributes['Col'])
        me.uv_layers.active = me.uv_layers['UVMap']
        me.uv_layers['UVMap'].active_render = True
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        caminho = SAIDA + self.nome + '.glb'
        bpy.ops.export_scene.gltf(filepath=caminho, use_selection=True, export_format='GLB', export_vertex_color='ACTIVE',
                                  export_attributes=True, export_yup=True, export_apply=True)
        tri = sum(len(p.vertices) - 2 for p in me.polygons)
        print('PECA', self.nome, 'tri', tri, caminho)
        bpy.data.objects.remove(ob)


def fiadas(m, x0, x1, z0, z1, y_face, lado, alturas=(0.42, 0.5, 0.58), comp=(0.55, 1.35), saliencia=(0.015, 0.05),
           prof=0.5, talude=0.0, mat=0, musgo_p=0.04):
    """Paramento de pedras numa face vertical (plano y = y_face, normal = lado ±1) entre x0..x1 e z0..z1.
    talude = quanto a face avança para fora na base (m), diminuindo até z1."""
    r = m.rnd
    z = z0
    deslocado = 0.0
    while z < z1 - 0.05:
        h = min(r.choice(alturas), z1 - z)
        x = x0 - deslocado
        deslocado = r.uniform(0.2, 0.6)
        while x < x1 - 0.03:
            L = r.uniform(*comp)
            xa, xb = max(x, x0), min(x + L, x1)
            if xb - xa > 0.12:
                t = (talude * (1 - (z + h * 0.5 - z0) / max(0.01, (z1 - z0)))) if talude else 0.0
                sal = r.uniform(*saliencia) + t
                cx = (xa + xb) * 0.5 + r.uniform(-0.005, 0.005)
                cy = y_face + lado * (sal - prof * 0.5)
                cz = z + h * 0.5
                rot = (Matrix.Rotation(r.uniform(-0.012, 0.012), 3, 'Z') @ Matrix.Rotation(r.uniform(-0.01, 0.01), 3, 'X'))
                musgo = r.random() * 0.8 if (r.random() < musgo_p and z < z0 + 2.0) else 0.0
                m.bloco((cx, cy, cz), (xb - xa - 0.012, prof, h - 0.012), rot, mat, chanfro=r.uniform(0.02, 0.045), musgo=musgo)
            x += L
        z += h


def merloes(m, x0, x1, z0, y_centro, esp, alt=1.15, larg=1.0, vao=0.72, seteira_cada=2):
    """Merlões com capeamento sobre o parapeito; seteira (fresta vertical) em alguns."""
    r = m.rnd
    n = max(1, int((x1 - x0 + vao) // (larg + vao)))
    total = n * larg + (n - 1) * vao
    x = (x0 + x1) * 0.5 - total * 0.5
    for i in range(n):
        if seteira_cada and i % seteira_cada == 1:
            meia = (larg - 0.12) * 0.5
            for s in (-1, 1):
                cx = x + larg * 0.5 + s * (0.06 + meia * 0.5)
                m.bloco((cx, y_centro, z0 + alt * 0.5), (meia, esp, alt), mat=0, chanfro=0.03)
        else:
            # merlão em 2 fiadas
            m.bloco((x + larg * 0.5, y_centro, z0 + alt * 0.27), (larg, esp, alt * 0.54 - 0.01), mat=0, chanfro=0.035)
            m.bloco((x + larg * 0.5 + r.uniform(-0.02, 0.02), y_centro, z0 + alt * 0.77), (larg - 0.04, esp - 0.04, alt * 0.46 - 0.01), mat=0, chanfro=0.035)
        # capeamento (pedra de topo mais larga, chanfrada)
        m.bloco((x + larg * 0.5, y_centro, z0 + alt + 0.07), (larg + 0.08, esp + 0.1, 0.14), mat=0, chanfro=0.04, sujeira=0.0)
        x += larg + vao


def muralha_reta():
    m = Malha('SM_Muralha_Reta', 11)
    L, E, H = 8.0, 2.4, 7.0
    x0, x1 = -L / 2, L / 2
    # núcleo de argamassa (aparece só nas juntas)
    m.bloco((0, 0, H / 2), (L, E - 0.08, H), mat=1, chanfro=0)
    # base em talude (1,4 m) e paramentos dos dois lados
    for lado in (1, -1):
        y = lado * (E / 2 - 0.05)
        fiadas(m, x0, x1, 0.0, 1.4, y, lado, alturas=(0.62, 0.7), comp=(0.9, 1.6), talude=0.28, prof=0.6)
        fiadas(m, x0, x1, 1.4, H - 0.35, y, lado)
        # cordão (moldura) sob a passarela, só do lado de fora
        if lado == 1:
            xx = x0
            while xx < x1 - 0.05:
                Lc = min(m.rnd.uniform(1.0, 1.8), x1 - xx)
                m.bloco((xx + Lc / 2, y + 0.1, H - 0.17), (Lc - 0.01, 0.42, 0.32), mat=0, chanfro=0.05)
                xx += Lc
        else:
            fiadas(m, x0, x1, H - 0.35, H, y, lado, alturas=(0.35,))
    # passarela: lajes
    xx = x0
    while xx < x1 - 0.05:
        Lc = min(m.rnd.uniform(0.8, 1.3), x1 - xx)
        yy = -E / 2 + 0.6
        while yy < E / 2 - 0.62:
            Wc = min(m.rnd.uniform(0.5, 0.8), E / 2 - 0.62 - yy)
            m.bloco((xx + Lc / 2, yy + Wc / 2, H + 0.04), (Lc - 0.02, Wc - 0.02, 0.1), mat=0, chanfro=0.015)
            yy += Wc
        xx += Lc
    # parapeito externo (0,6 m) até 0,9 m e merlões; parapeito interno baixo (0,55 m)
    ye = E / 2 - 0.3
    fiadas(m, x0, x1, H, H + 0.9, ye + 0.3, 1, alturas=(0.45,), prof=0.6)
    m.bloco((0, ye, H + 0.45), (L, 0.5, 0.9), mat=1, chanfro=0)
    merloes(m, x0 + 0.1, x1 - 0.1, H + 0.9, ye, 0.6)
    yi = -E / 2 + 0.25
    m.bloco((0, yi, H + 0.27), (L, 0.4, 0.54), mat=1, chanfro=0)
    fiadas(m, x0, x1, H, H + 0.55, yi - 0.2, -1, alturas=(0.55,), prof=0.4)
    xx = x0
    while xx < x1 - 0.05:
        Lc = min(m.rnd.uniform(1.0, 1.6), x1 - xx)
        m.bloco((xx + Lc / 2, yi, H + 0.6), (Lc - 0.01, 0.5, 0.12), mat=0, chanfro=0.03)
        xx += Lc
    m.salvar()


def contraforte():
    m = Malha('SM_Muralha_Contraforte', 23)
    Wb, D0, H = 1.6, 1.3, 6.2
    z = 0.0
    while z < H:
        h = m.rnd.choice((0.5, 0.58, 0.62))
        k = z / H
        d = D0 * (1 - 0.55 * k)
        w = Wb * (1 - 0.15 * k)
        # duas pedras por fiada, alternando a junta
        corte = m.rnd.uniform(0.35, 0.65)
        for (a, b) in ((-w / 2, -w / 2 + w * corte), (-w / 2 + w * corte, w / 2)):
            m.bloco(((a + b) / 2, d / 2, z + h / 2), (b - a - 0.012, d, h - 0.012), mat=0, chanfro=0.035)
        z += h
    # topo inclinado (pedra de capa)
    cap = m.bloco((0, D0 * 0.22, H + 0.16), (Wb * 0.9, D0 * 0.55, 0.3), Matrix.Rotation(math.radians(-28), 3, 'X'), mat=0, chanfro=0.05)
    m.salvar()


def torre_redonda():
    m = Malha('SM_Muralha_Torre_Redonda', 37)
    R, H = 3.4, 13.0
    # núcleo de argamassa CILÍNDRICO atrás do anel de pedras (face interna das pedras a R − 0,525; externa a R + 0,025).
    # Era uma caixa de 2R − 0,3: as quinas (raio 4,6 m) atravessavam o anel e a torre saía quadrada e lisa (2026-12-05)
    m.cilindro((0, 0, H / 2), R - 0.3, H, segs=48, mat=1)
    z = 0.0
    while z < H - 0.6:
        h = m.rnd.choice((0.45, 0.5, 0.58))
        k = max(0.0, 1 - z / 2.2)
        raio = R + 0.35 * k                                  # talude na base
        n = int(2 * math.pi * raio / m.rnd.uniform(0.85, 1.1))
        a0 = m.rnd.random()
        for i in range(n):
            a = (i + a0) / n * 2 * math.pi
            larg = 2 * math.pi * raio / n - 0.012
            # seteiras: frestas em 4 direções, em duas alturas
            if 4.0 < z < 5.6 or 8.0 < z < 9.6:
                if any(abs(((a - s) + math.pi) % (2 * math.pi) - math.pi) < 0.09 for s in (0.4, 0.4 + math.pi / 2, 0.4 + math.pi, 0.4 + 3 * math.pi / 2)):
                    continue
            rot = Matrix.Rotation(a + math.pi / 2, 3, 'Z')
            c = (math.cos(a) * (raio - 0.25), math.sin(a) * (raio - 0.25), z + h / 2)
            m.bloco(c, (larg, 0.55, h - 0.012), rot, 0, chanfro=0.03, musgo=(m.rnd.random() * 0.7 if (z < 1.5 and m.rnd.random() < 0.06) else 0.0))
        z += h
    # mísulas (consolas) sob a coroa e anel de cordão
    zc = H - 0.6
    n = 22
    for i in range(n):
        a = i / n * 2 * math.pi
        rot = Matrix.Rotation(a + math.pi / 2, 3, 'Z')
        for k, (sal, alt) in enumerate(((0.15, 0.25), (0.32, 0.22), (0.5, 0.2))):
            c = (math.cos(a) * (R + sal - 0.15), math.sin(a) * (R + sal - 0.15), zc - 0.6 + k * 0.22)
            m.bloco(c, (0.34, 0.3 + sal, alt), rot, 0, chanfro=0.03)
    # piso da coroa (projeta 0,55 m) + merlões em volta
    Rc = R + 0.55
    m.bloco((0, 0, zc + 0.1), (2 * Rc, 2 * Rc, 0.2), mat=0, chanfro=0.05)
    nm = 12
    for i in range(nm):
        a = i / nm * 2 * math.pi
        rot = Matrix.Rotation(a + math.pi / 2, 3, 'Z')
        c = (math.cos(a) * (Rc - 0.3), math.sin(a) * (Rc - 0.3), zc + 0.2 + 0.6)
        m.bloco(c, (1.05, 0.55, 1.2), rot, 0, chanfro=0.04)
        c2 = (math.cos(a) * (Rc - 0.3), math.sin(a) * (Rc - 0.3), zc + 0.2 + 1.27)
        m.bloco(c2, (1.13, 0.65, 0.14), rot, 0, chanfro=0.04)
        # parapeito baixo entre os merlões
        ab = a + math.pi / nm
        rotb = Matrix.Rotation(ab + math.pi / 2, 3, 'Z')
        cb = (math.cos(ab) * (Rc - 0.3), math.sin(ab) * (Rc - 0.3), zc + 0.2 + 0.4)
        m.bloco(cb, (0.75, 0.55, 0.8), rotb, 0, chanfro=0.035)
    m.salvar()


def portao():
    m = Malha('SM_Muralha_Portao', 51)
    L, E, H = 11.0, 3.2, 8.4
    vao, alt_v = 4.0, 5.6                          # vão do arco (largura) e altura até o topo do arco
    r_arco = vao / 2
    z_arranque = alt_v - r_arco
    x0, x1 = -L / 2, L / 2
    # núcleo com o vão aberto
    for (a, b) in ((x0, -vao / 2 - 0.05), (vao / 2 + 0.05, x1)):
        m.bloco(((a + b) / 2, 0, H / 2), (b - a, E - 0.08, H), mat=1, chanfro=0)
    m.bloco((0, 0, (alt_v + 0.6 + H) / 2), (vao + 0.2, E - 0.08, H - alt_v - 0.6), mat=1, chanfro=0)
    for lado in (1, -1):
        y = lado * (E / 2 - 0.05)
        for (a, b) in ((x0, -vao / 2 - 0.75), (vao / 2 + 0.75, x1)):
            fiadas(m, a, b, 0, 1.4, y, lado, alturas=(0.62, 0.7), comp=(0.8, 1.4), talude=0.25, prof=0.6)
            fiadas(m, a, b, 1.4, H - 0.4, y, lado)
        # pilastras que emolduram o arco (pedras grandes alternadas)
        for s in (-1, 1):
            z = 0.0
            while z < z_arranque:
                h = 0.62
                larg = 0.72 if int(z / h) % 2 == 0 else 0.55
                cx = s * (vao / 2 + larg / 2)
                m.bloco((cx, y + lado * 0.08, z + h / 2), (larg, 0.75, h - 0.012), mat=0, chanfro=0.05)
                z += h
            # impostas (pedra de arranque saliente)
            m.bloco((s * (vao / 2 + 0.45), y + lado * 0.14, z_arranque + 0.12), (1.0, 0.85, 0.24), mat=0, chanfro=0.05)
        # aduelas do arco (pedras em leque) + fecho (pedra-chave) maior
        n = 15
        for i in range(n):
            a0 = math.pi * i / n
            a1 = math.pi * (i + 1) / n
            am = (a0 + a1) / 2
            chave = (i == n // 2)
            prof_r = 0.95 if chave else 0.75
            rr = r_arco + prof_r / 2
            c = (math.cos(am) * rr, y + lado * (0.1 if chave else 0.06), z_arranque + 0.24 + math.sin(am) * rr)
            larg = (a1 - a0) * r_arco * 1.0 - 0.015
            rot = Matrix.Rotation(-(am - math.pi / 2), 3, 'Y')
            m.bloco(c, (larg + (0.1 if chave else 0), 0.8, prof_r), rot, 0, chanfro=0.04)
        # paramento acima do arco
        fiadas(m, -vao / 2 - 0.75, vao / 2 + 0.75, alt_v + 0.95, H - 0.4, y, lado)
        # cordão
        xx = x0
        while xx < x1 - 0.05:
            Lc = min(m.rnd.uniform(1.0, 1.8), x1 - xx)
            m.bloco((xx + Lc / 2, y + lado * 0.1, H - 0.2), (Lc - 0.01, 0.45, 0.36), mat=0, chanfro=0.05)
            xx += Lc
    # nicho do brasão (lado de fora, acima do arco): moldura + escudo em relevo
    yb = E / 2 + 0.05
    zb = alt_v + 1.55
    for (cx, cz, w, h) in ((0, zb + 0.75, 1.7, 0.18), (0, zb - 0.75, 1.7, 0.18), (-0.78, zb, 0.18, 1.5), (0.78, zb, 0.18, 1.5)):
        m.bloco((cx, yb + 0.12, cz), (w, 0.3, h), mat=0, chanfro=0.03)
    m.bloco((0, yb + 0.05, zb + 0.15), (0.9, 0.16, 0.7), mat=0, chanfro=0.12)
    m.bloco((0, yb + 0.05, zb - 0.32), (0.6, 0.16, 0.42), Matrix.Rotation(math.radians(45), 3, 'Y'), mat=0, chanfro=0.1)
    # sulco da grade levadiça no vão (dentro das pilastras)
    for s in (-1, 1):
        m.bloco((s * (vao / 2 + 0.02), 0.6, alt_v / 2), (0.12, 0.16, alt_v), mat=2, chanfro=0)
    # teto da passagem (abóbada simples em aduelas)
    n = 9
    for i in range(n):
        a0 = math.pi * i / n
        a1 = math.pi * (i + 1) / n
        am = (a0 + a1) / 2
        rr = r_arco + 0.1
        c = (math.cos(am) * rr, 0, z_arranque + 0.24 + math.sin(am) * rr)
        rot = Matrix.Rotation(-(am - math.pi / 2), 3, 'Y')
        m.bloco(c, ((a1 - a0) * r_arco - 0.015, E - 1.8, 0.2), rot, 1, chanfro=0.01)
    # passarela e parapeitos (como a muralha)
    xx = x0
    while xx < x1 - 0.05:
        Lc = min(m.rnd.uniform(0.8, 1.3), x1 - xx)
        m.bloco((xx + Lc / 2, 0, H + 0.04), (Lc - 0.02, E - 1.2, 0.1), mat=0, chanfro=0.015)
        xx += Lc
    ye = E / 2 - 0.3
    fiadas(m, x0, x1, H, H + 0.9, ye + 0.3, 1, alturas=(0.45,), prof=0.6)
    m.bloco((0, ye, H + 0.45), (L, 0.5, 0.9), mat=1, chanfro=0)
    merloes(m, x0 + 0.1, x1 - 0.1, H + 0.9, ye, 0.6, seteira_cada=3)
    m.salvar()


def portao_folhas():
    m = Malha('SM_Muralha_Portao_Folhas', 61)
    vao, alt = 4.0, 5.6
    r = vao / 2
    for s in (-1, 1):
        # tábuas verticais (madeira) com topo em arco
        n = 7
        for i in range(n):
            x = s * (i + 0.5) * (r / n)
            topo = (alt - r) + math.sqrt(max(0.0, r * r - x * x)) - 0.05
            m.bloco((x, 0, topo / 2), (r / n - 0.015, 0.12, topo), mat=3, chanfro=0.01)
        # travessas e ferragens
        for z in (0.8, 2.3, 3.8):
            m.bloco((s * r / 2, -0.09, z), (r - 0.1, 0.06, 0.22), mat=3, chanfro=0.01)
            m.bloco((s * r / 2, 0.08, z), (r - 0.15, 0.025, 0.1), mat=2, chanfro=0.005)
            for k in range(5):
                m.bloco((s * (0.15 + k * (r - 0.3) / 4), 0.1, z), (0.05, 0.03, 0.05), mat=2, chanfro=0.01)
    m.salvar()


def portao_grade():
    m = Malha('SM_Muralha_Portao_Grade', 71)
    vao, alt = 4.0, 5.6
    for i in range(11):
        x = -vao / 2 + 0.15 + i * (vao - 0.3) / 10
        m.bloco((x, 0, alt / 2), (0.07, 0.07, alt), mat=2, chanfro=0.01)
        m.bloco((x, 0, -0.08), (0.05, 0.05, 0.16), mat=2, chanfro=0.0)       # pontas
    for z in (0.6, 1.6, 2.6, 3.6, 4.6):
        m.bloco((0, 0.05, z), (vao - 0.1, 0.06, 0.08), mat=2, chanfro=0.01)
    m.salvar()


PECAS = {'muralha_reta': muralha_reta, 'contraforte': contraforte, 'torre_redonda': torre_redonda, 'portao': portao,
         'portao_folhas': portao_folhas, 'portao_grade': portao_grade}
bpy.ops.wm.read_factory_settings(use_empty=True)
for nome in (pedidos or list(PECAS)):
    PECAS[nome]()
