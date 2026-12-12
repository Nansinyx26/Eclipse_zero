"""Gera texturas PBR de PISO a partir de GEOMETRIA REAL (pedras modeladas), ladrilháveis sem costura
(Docs/sistemas/PAVIMENTACAO_CIDADES.md, etapa P2). Roda no Blender em segundo plano:
    "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P Tools/Blender/gerar_pisos.py -- <padrao> <pasta_saida> [resolucao] [semente]
Padrões: paralelepipedo, lajes, blocos, espinha, terra, terra_pedras, madeira, castelo, fortaleza
Como funciona:
  - layout periódico no ladrilho T×T (as peças que cruzam a borda ganham cópias em ±T: a borda casa sem costura);
  - cada peça: cubo com contorno irregular -> bisel -> subdivisão -> deslocamento manual com ruído próprio da peça
    (lascas, desgaste, poros/buracos nas lajes); desnível e inclinação pequenos; as cópias compartilham a malha;
  - juntas: grade de terra/areia mais baixa com ruído periódico (soma de ondas com período T);
  - bake Cycles "selecionado para ativo" num plano: cor (DIFFUSE/COLOR), normal tangente DirectX (G invertido, padrão
    da Unreal), aspereza, AO (5 cm) e altura (emissão = Z normalizado).
Saída em <pasta_saida>/<padrao>/: T_<Nome>_BC.png (sRGB), T_<Nome>_N.png, T_<Nome>_ARH.png (R=AO, G=aspereza,
B=altura 8 bits), T_<Nome>_H.png (altura 16 bits, para o Nanite Tessellation) e info.json (ladrilho em cm, faixa de
altura em cm). Imprime PISOS {json}."""
import json
import math
import os
import random
import sys
import time

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PADRAO = args[0] if args else 'paralelepipedo'
SAIDA = args[1] if len(args) > 1 else 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Pisos'
RES = int(args[2]) if len(args) > 2 else 2048
SEMENTE = int(args[3]) if len(args) > 3 else 7
rng = random.Random(SEMENTE)
t0 = time.time()

# perfil de cada padrão: ladrilho (m), espessura da peça, bisel, contorno irregular, desnível, inclinação, ruído,
# poros, paleta (cor linear base, variação), aspereza, junta (cor), altura da junta
PERFIS = {
    'paralelepipedo': dict(cupula=0.003, lascas=0.006, T=2.0, esp=0.07, bisel=(0.010, 0.018), irreg=0.13, desnivel=0.007, incl=2.0, rugas=0.0035,
                           poros=0.0, cor=(0.135, 0.125, 0.115), var=0.5, asp=(0.6, 0.88), junta=(0.085, 0.072, 0.06), zj=-0.022),
    'lajes': dict(cupula=0.0025, lascas=0.007, T=4.0, esp=0.09, bisel=(0.018, 0.035), irreg=0.035, desnivel=0.010, incl=1.4, rugas=0.0045,
                  poros=1.0, cor=(0.36, 0.35, 0.33), var=0.30, asp=(0.66, 0.9), junta=(0.11, 0.095, 0.075), zj=-0.03),
    'castelo': dict(cupula=0.001, lascas=0.0025, T=2.0, esp=0.09, bisel=(0.010, 0.02), irreg=0.02, desnivel=0.004, incl=0.6, rugas=0.0025,
                    poros=0.4, cor=(0.50, 0.48, 0.44), var=0.18, asp=(0.6, 0.82), junta=(0.2, 0.19, 0.17), zj=-0.018),
    'fortaleza': dict(cupula=0.003, lascas=0.006, T=4.0, esp=0.10, bisel=(0.014, 0.028), irreg=0.03, desnivel=0.008, incl=1.0, rugas=0.004,
                      poros=0.6, cor=(0.055, 0.055, 0.06), var=0.35, asp=(0.7, 0.92), junta=(0.04, 0.038, 0.035), zj=-0.03),
    'blocos': dict(cupula=0.0008, lascas=0.0012, T=2.0, esp=0.07, bisel=(0.005, 0.009), irreg=0.008, desnivel=0.0025, incl=0.4, rugas=0.0015,
                   poros=0.2, cor=(0.25, 0.25, 0.24), var=0.22, asp=(0.62, 0.85), junta=(0.12, 0.11, 0.1), zj=-0.012),
    'espinha': dict(cupula=0.0015, lascas=0.002, T=1.92, esp=0.06, bisel=(0.006, 0.010), irreg=0.015, desnivel=0.003, incl=0.8, rugas=0.0018,
                    poros=0.0, cor=(0.24, 0.135, 0.095), var=0.35, asp=(0.58, 0.85), junta=(0.11, 0.095, 0.08), zj=-0.012),
    'madeira': dict(cupula=0.0, lascas=0.0008, T=2.0, esp=0.05, bisel=(0.003, 0.006), irreg=0.004, desnivel=0.004, incl=0.5, rugas=0.0012,
                    poros=0.0, cor=(0.13, 0.10, 0.078), var=0.2, asp=(0.6, 0.85), junta=(0.02, 0.018, 0.016), zj=-0.03),
    'terra': dict(cupula=0.006, lascas=0.003, T=2.0, esp=0.04, bisel=(0.008, 0.015), irreg=0.12, desnivel=0.004, incl=8.0, rugas=0.004,
                  poros=0.0, cor=(0.14, 0.125, 0.11), var=0.4, asp=(0.75, 0.95), junta=(0.13, 0.10, 0.075), zj=-0.004),
    'terra_pedras': dict(cupula=0.025, lascas=0.009, T=2.0, esp=0.12, bisel=(0.02, 0.04), irreg=0.18, desnivel=0.012, incl=6.0, rugas=0.005,
                         poros=0.0, cor=(0.18, 0.17, 0.155), var=0.4, asp=(0.68, 0.9), junta=(0.12, 0.092, 0.07), zj=-0.006),
    # --- cyberpunk (prompt 03): sub = níveis de subdivisão (0 = aresta viva, metal), forma = cubo|rocha,
    #     asp_junta = aspereza da superfície de baixo (placa da chapa, ligante do asfalto)
    'asfalto': dict(cupula=0.0015, lascas=0.0008, T=2.0, esp=0.012, bisel=(0.001, 0.002), irreg=0.25, desnivel=0.0008,
                    incl=25.0, rugas=0.0006, poros=0.0, cor=(0.26, 0.255, 0.25), var=0.45, asp=(0.55, 0.8),
                    junta=(0.06, 0.059, 0.061), zj=-0.0028, forma='rocha', sub=1, asp_junta=0.85, amp_junta=0.0004),
    'concreto': dict(cupula=0.0, lascas=0.0015, T=4.0, esp=0.12, bisel=(0.002, 0.004), irreg=0.003, desnivel=0.0015,
                     incl=0.15, rugas=0.0007, poros=0.5, cor=(0.30, 0.30, 0.29), var=0.10, asp=(0.7, 0.9),
                     junta=(0.05, 0.05, 0.05), zj=-0.01, sub=1, amp_junta=0.0008),
    'concreto_rachado': dict(cupula=0.0, lascas=0.004, T=4.0, esp=0.12, bisel=(0.002, 0.005), irreg=0.006, desnivel=0.004,
                             incl=0.3, rugas=0.0009, poros=0.6, cor=(0.25, 0.25, 0.24), var=0.14, asp=(0.72, 0.92),
                             junta=(0.06, 0.055, 0.05), zj=-0.012, sub=1),
    'chapa': dict(cupula=0.0015, lascas=0.0, T=1.2, esp=0.004, bisel=(0.0008, 0.0012), irreg=0.0, desnivel=0.0,
                  incl=0.0, rugas=0.0001, poros=0.0, cor=(0.11, 0.115, 0.12), var=0.06, asp=(0.35, 0.55),
                  junta=(0.10, 0.105, 0.11), zj=-0.0035, sub=1, asp_junta=0.5, amp_junta=0.0002),
    'painel': dict(cupula=0.0, lascas=0.0005, T=2.0, esp=0.03, bisel=(0.002, 0.004), irreg=0.0, desnivel=0.0015,
                   incl=0.1, rugas=0.0002, poros=0.0, cor=(0.055, 0.06, 0.07), var=0.15, asp=(0.4, 0.7),
                   junta=(0.015, 0.015, 0.018), zj=-0.02, sub=0, amp_junta=0.0003),
    'grade': dict(cupula=0.0, lascas=0.0003, T=1.0, esp=0.05, bisel=(0.002, 0.003), irreg=0.0, desnivel=0.0,
                  incl=0.0, rugas=0.0003, poros=0.0, cor=(0.045, 0.042, 0.04), var=0.2, asp=(0.45, 0.75),
                  junta=(0.008, 0.008, 0.008), zj=-0.09, sub=0, amp_junta=0.001),
    'industrial': dict(cupula=0.0, lascas=0.0003, T=2.0, esp=0.02, bisel=(0.002, 0.003), irreg=0.0, desnivel=0.001,
                       incl=0.08, rugas=0.0002, poros=0.0, cor=(0.16, 0.165, 0.17), var=0.12, asp=(0.35, 0.65),
                       junta=(0.03, 0.03, 0.03), zj=-0.008, sub=0, amp_junta=0.0003),
    'subterraneo': dict(cupula=0.0, lascas=0.0008, T=1.2, esp=0.02, bisel=(0.002, 0.004), irreg=0.01, desnivel=0.002,
                        incl=0.4, rugas=0.0005, poros=0.15, cor=(0.20, 0.21, 0.22), var=0.18, asp=(0.45, 0.75),
                        junta=(0.04, 0.038, 0.035), zj=-0.006, sub=1, amp_junta=0.0008),
}
P = PERFIS[PADRAO]
T = P['T']


def normalizar(vals, total):
    k = total / sum(vals)
    return [v * k for v in vals]


def fileiras(alt, comp, juntas, deslocar=True, partir=0.0):
    """Fileiras (assentamento corrido): alturas e comprimentos sorteados, normalizados para fechar em T."""
    pecas = []
    hs = []
    while sum(hs) < T:
        hs.append(rng.uniform(*alt))
    hs = normalizar(hs, T)
    y = 0.0
    for h in hs:
        ws = []
        while sum(ws) < T:
            ws.append(rng.uniform(*comp))
        ws = normalizar(ws, T)
        x = rng.uniform(0, T) if deslocar else 0.0
        for w in ws:
            j = rng.uniform(*juntas)
            if partir and rng.random() < partir and w > 0.35:
                # laje partida em duas na outra direção (assentamento irregular, como nas ruas antigas)
                f = rng.uniform(0.35, 0.65)
                pecas.append(dict(cx=x + w / 2, cy=y + h * f / 2, w=w - j, d=h * f - j))
                pecas.append(dict(cx=x + w / 2, cy=y + h * f + h * (1 - f) / 2, w=w - j, d=h * (1 - f) - j))
            else:
                pecas.append(dict(cx=x + w / 2, cy=y + h / 2, w=w - j, d=h - j))
            x += w
        y += h
    return pecas


def espinha():
    """Espinha-de-peixe (rede: t1 = (b, b), t2 = (a, -a)); T = 1,92 m fecha o período com a = 0,24 e b = 0,08."""
    a, b, j = 0.24, 0.08, 0.008
    pecas = []
    for p in range(-30, 60):
        for q in range(-12, 24):
            ox, oy = p * b + q * a, p * b - q * a
            for (x0, y0, w, d) in ((ox, oy, a, b), (ox + a, oy - (a - b), b, a)):
                cx, cy = x0 + w / 2, y0 + d / 2
                if -0.3 < cx < T + 0.3 and -0.3 < cy < T + 0.3:
                    pecas.append(dict(cx=cx % T, cy=cy % T, w=w - j, d=d - j))
    # a rede repete exatamente em T: remove duplicatas do módulo
    vistos, unicas = set(), []
    for pc in pecas:
        k = (round(pc['cx'], 4), round(pc['cy'], 4), round(pc['w'], 3))
        if k not in vistos:
            vistos.add(k)
            unicas.append(pc)
    return unicas


def espalhadas(n, tam, topo):
    """Pedras soltas meio enterradas: o topo fica entre topo[0] e topo[1] (m) acima de zero (a terra fica perto de 0)."""
    pecas = []
    for _ in range(n):
        s = rng.uniform(*tam)
        pecas.append(dict(cx=rng.uniform(0, T), cy=rng.uniform(0, T), w=s * rng.uniform(0.7, 1.3), d=s * rng.uniform(0.7, 1.3),
                          z=rng.uniform(*topo), yaw=rng.uniform(0, 360)))
    return pecas



def grade_regular(nx, ny, w, d, junta, deslocar=0.0):
    """Peças iguais em grade (deslocar = fração do passo nas fileiras ímpares)."""
    pw, pd = T / nx, T / ny
    return [dict(cx=(c + 0.5 + (deslocar if r % 2 else 0.0)) * pw % T, cy=(r + 0.5) * pd, w=w - junta, d=d - junta)
            for r in range(ny) for c in range(nx)]


def rebites(pecas_base, recuo, tam):
    """Rebites redondos (forma rocha) perto dos 4 cantos de cada peça."""
    out = []
    for pc in pecas_base:
        for sx in (-1, 1):
            for sy in (-1, 1):
                out.append(dict(cx=(pc['cx'] + sx * (pc['w'] / 2 - recuo)) % T, cy=(pc['cy'] + sy * (pc['d'] / 2 - recuo)) % T,
                                w=tam, d=tam, e=tam * 0.45, z=0.0025, yaw=0.0, forma='rocha'))
    return out


def chapa():
    """Chapa xadrez: saliências alongadas em xadrez (±45 graus), passo 3 cm."""
    passo = 0.03
    n = int(round(T / passo))
    return [dict(cx=(i + 0.5) * passo, cy=(j + 0.5) * passo, w=0.022, d=0.0065, yaw=45.0 if (i + j) % 2 else -45.0, z=0.0)
            for i in range(n) for j in range(n)]


def painel():
    """Módulos de 1 m: moldura (4 barras de 12 cm) e placa central com ranhura de 6 mm em volta; rebites na moldura;
    em 1 de cada 4 módulos a placa central vira grelha de ventilação; linha de guia luminosa (emissiva) na moldura
    de baixo de metade dos módulos. Junta de 12 mm entre módulos."""
    out = []
    mod = 1.0
    for r in range(2):
        for c in range(2):
            x0, y0 = c * mod + 0.006, r * mod + 0.006
            L = mod - 0.012
            fb, g = 0.12, 0.006
            cxm, cym = x0 + L / 2, y0 + L / 2
            # moldura (lados com a ranhura g entre as peças)
            out += [dict(cx=cxm, cy=y0 + fb / 2, w=L, d=fb - g, yaw=0.0, z=0.0),
                    dict(cx=cxm, cy=y0 + L - fb / 2, w=L, d=fb - g, yaw=0.0, z=0.0),
                    dict(cx=x0 + fb / 2, cy=cym, w=fb - g, d=L - 2 * fb - g, yaw=0.0, z=0.0),
                    dict(cx=x0 + L - fb / 2, cy=cym, w=fb - g, d=L - 2 * fb - g, yaw=0.0, z=0.0)]
            for sx in (-1, 1):
                for sy in (-1, 1):
                    out.append(dict(cx=cxm + sx * (L / 2 - fb / 2), cy=cym + sy * (L / 2 - fb / 2), w=0.016, d=0.016,
                                    e=0.007, z=0.0025, yaw=0.0, forma='rocha'))
            central = L - 2 * fb - g
            if (r, c) == (1, 0):
                n = 9
                for k in range(n):
                    out.append(dict(cx=cxm, cy=cym - central / 2 + (k + 0.5) * central / n, w=central, d=central / n * 0.55,
                                    yaw=0.0, z=-0.004, e=0.02))
            else:
                out.append(dict(cx=cxm, cy=cym, w=central, d=central, yaw=0.0, z=-0.0015))
            if (r + c) % 2 == 0:
                out.append(dict(cx=cxm, cy=y0 + fb / 2, w=L * 0.7, d=0.018, e=0.006, z=0.0008, yaw=0.0, emis=True))
    return out


def grade_drenagem():
    """Grade de drenagem: barras de 1,8 cm a cada 3,5 cm e travessas a cada 20 cm, vão fundo."""
    out = []
    n = int(round(T / 0.035))
    for i in range(n):
        out.append(dict(cx=(i + 0.5) * T / n, cy=T / 2, w=0.018, d=T, yaw=0.0, z=0.0))
    for j in range(int(round(T / 0.2))):
        out.append(dict(cx=T / 2, cy=(j + 0.5) * 0.2, w=T, d=0.012, e=0.035, yaw=0.0, z=-0.004))
    return out


def industrial():
    base = grade_regular(2, 4, 1.0, 0.5, 0.004, deslocar=0.5)
    return base + rebites(base, 0.035, 0.014)


LAYOUT = {
    'asfalto': lambda: espalhadas(4500, (0.004, 0.014), (-0.0012, 0.0012)),
    'concreto': lambda: fileiras((1.2, 2.0), (1.4, 2.6), (0.006, 0.009), partir=0.15),
    'concreto_rachado': lambda: fileiras((0.9, 1.6), (1.0, 2.0), (0.003, 0.008), partir=0.75),
    'chapa': chapa,
    'painel': painel,
    'grade': grade_drenagem,
    'industrial': industrial,
    'subterraneo': lambda: grade_regular(4, 4, 0.3, 0.3, 0.008),
    'paralelepipedo': lambda: fileiras((0.085, 0.125), (0.09, 0.19), (0.010, 0.020)),
    'lajes': lambda: fileiras((0.36, 0.72), (0.45, 1.05), (0.010, 0.026), partir=0.22),
    'castelo': lambda: fileiras((0.40, 0.40), (0.60, 0.90), (0.006, 0.010)),
    'fortaleza': lambda: fileiras((0.45, 0.62), (0.55, 1.0), (0.012, 0.022), partir=0.12),
    'blocos': lambda: [dict(cx=(c * 0.4 + (0.2 if r % 2 else 0) + 0.2) % T, cy=r * 0.2 + 0.1, w=0.394, d=0.194)
                       for r in range(10) for c in range(5)],
    'espinha': espinha,
    'madeira': lambda: fileiras((0.17, 0.25), (0.7, 1.9), (0.006, 0.010), deslocar=True),
    'terra': lambda: espalhadas(220, (0.015, 0.055), (-0.001, 0.005)),
    'terra_pedras': lambda: espalhadas(48, (0.09, 0.30), (0.004, 0.022)) + espalhadas(170, (0.02, 0.06), (-0.001, 0.006)),
}

# ----------------------------------------------------------------------------------------------- cena e Cycles
bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene
cena.render.engine = 'CYCLES'
try:
    pref = bpy.context.preferences.addons['cycles'].preferences
    for tipo in ('OPTIX', 'CUDA'):
        try:
            pref.compute_device_type = tipo
            pref.get_devices()
            usa = [d for d in pref.devices if d.type == tipo]
            if usa:
                for d in pref.devices:
                    d.use = d.type == tipo
                cena.cycles.device = 'GPU'
                break
        except Exception:
            continue
except Exception:
    pass
cena.world = bpy.data.worlds.new('Mundo')
cena.world.light_settings.distance = 0.05          # AO de fresta (5 cm)
col = cena.collection


def gerar_ondas(n, kmax, amp):
    """fBm periódico (período T): oitavas de ruído de valor em grades L×L que dão a volta (L = 4..kmax), interpolação
    suave; a soma de senos de antes criava "dunas" (faixas de interferência) visíveis na terra."""
    oitavas = []
    L, a_ = 4, amp
    while L <= kmax * 2:
        oitavas.append((L, a_, [[rng.uniform(-1, 1) for _ in range(L)] for _ in range(L)]))
        L, a_ = L * 2, a_ * 0.55
    return oitavas


def onda_periodica(x, y, oitavas):
    v = 0.0
    for L, a_, g in oitavas:
        u, w_ = (x / T) % 1.0 * L, (y / T) % 1.0 * L
        i, j = int(u), int(w_)
        fu, fw = u - i, w_ - j
        fu, fw = fu * fu * (3 - 2 * fu), fw * fw * (3 - 2 * fw)
        i1, j1 = (i + 1) % L, (j + 1) % L
        i, j = i % L, j % L
        v += a_ * ((g[i][j] * (1 - fu) + g[i1][j] * fu) * (1 - fw) + (g[i][j1] * (1 - fu) + g[i1][j1] * fu) * fw)
    return v


def material_pedra(nome, cor, var, asp, madeira=False):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    at = nt.nodes.new('ShaderNodeAttribute')                  # 'tom' da peça (atributo por vértice: cópias iguais)
    at.attribute_type = 'GEOMETRY'
    at.attribute_name = 'tom'
    lc = nt.nodes.new('ShaderNodeAttribute')                  # coordenada local da peça + semente (ruído igual nas cópias)
    lc.attribute_type = 'GEOMETRY'
    lc.attribute_name = 'loc'
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 9.0 if not madeira else 2.0
    nz.inputs['Detail'].default_value = 8.0
    if madeira:
        # veio da madeira: ondas esticadas no comprimento da tábua (eixo X local)
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (0.6, 14.0, 1.0)
        nt.links.new(lc.outputs['Vector'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    else:
        nt.links.new(lc.outputs['Vector'], nz.inputs['Vector'])
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = 0.02
    # cor = base × (1 ± var·tom) × (ruído) × (fresta mais escura)
    m1 = nt.nodes.new('ShaderNodeMath')
    m1.operation = 'MULTIPLY_ADD'
    m1.inputs[1].default_value = 2 * var
    m1.inputs[2].default_value = 1 - var
    nt.links.new(at.outputs['Fac'], m1.inputs[0])
    m2 = nt.nodes.new('ShaderNodeMath')
    m2.operation = 'MULTIPLY_ADD'
    m2.inputs[1].default_value = 0.6
    m2.inputs[2].default_value = 0.7
    nt.links.new(nz.outputs['Fac'], m2.inputs[0])
    m3 = nt.nodes.new('ShaderNodeMath')
    m3.operation = 'MULTIPLY'
    nt.links.new(m1.outputs[0], m3.inputs[0])
    nt.links.new(m2.outputs[0], m3.inputs[1])
    m4 = nt.nodes.new('ShaderNodeMath')
    m4.operation = 'MULTIPLY_ADD'
    m4.inputs[1].default_value = 0.45
    m4.inputs[2].default_value = 0.55
    nt.links.new(ao.outputs['AO'], m4.inputs[0])
    m5 = nt.nodes.new('ShaderNodeMath')
    m5.operation = 'MULTIPLY'
    nt.links.new(m3.outputs[0], m5.inputs[0])
    nt.links.new(m4.outputs[0], m5.inputs[1])
    # pintas (minerais) e borda: multiplica m5 por (pintas) × (borda escura) × (topo gasto claro)
    pz = nt.nodes.new('ShaderNodeTexNoise')
    pz.inputs['Scale'].default_value = 160.0
    pz.inputs['Detail'].default_value = 2.0
    nt.links.new(lc.outputs['Vector'], pz.inputs['Vector'])
    pr = nt.nodes.new('ShaderNodeMapRange')
    pr.inputs['From Min'].default_value = 0.35
    pr.inputs['From Max'].default_value = 0.65
    pr.inputs['To Min'].default_value = 0.88 if not madeira else 0.96
    pr.inputs['To Max'].default_value = 1.10 if not madeira else 1.04
    nt.links.new(pz.outputs['Fac'], pr.inputs['Value'])
    gm = nt.nodes.new('ShaderNodeNewGeometry')
    sz = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(gm.outputs['Normal'], sz.inputs['Vector'])
    br = nt.nodes.new('ShaderNodeMapRange')
    br.inputs['From Min'].default_value = 0.7
    br.inputs['From Max'].default_value = 0.97
    br.inputs['To Min'].default_value = 0.78
    br.inputs['To Max'].default_value = 1.0
    nt.links.new(sz.outputs['Z'], br.inputs['Value'])
    pt = nt.nodes.new('ShaderNodeMapRange')
    pt.inputs['From Min'].default_value = 0.45
    pt.inputs['From Max'].default_value = 0.6
    pt.inputs['To Min'].default_value = 0.92
    pt.inputs['To Max'].default_value = 1.12
    nt.links.new(gm.outputs['Pointiness'], pt.inputs['Value'])
    x1 = nt.nodes.new('ShaderNodeMath')
    x1.operation = 'MULTIPLY'
    nt.links.new(pr.outputs['Result'], x1.inputs[0])
    nt.links.new(br.outputs['Result'], x1.inputs[1])
    x2 = nt.nodes.new('ShaderNodeMath')
    x2.operation = 'MULTIPLY'
    nt.links.new(x1.outputs[0], x2.inputs[0])
    nt.links.new(pt.outputs['Result'], x2.inputs[1])
    m6a = nt.nodes.new('ShaderNodeMath')
    m6a.operation = 'MULTIPLY'
    nt.links.new(m5.outputs[0], m6a.inputs[0])
    nt.links.new(x2.outputs[0], m6a.inputs[1])
    # manchas (umidade antiga, sujeira impregnada): ruído largo na própria pedra
    mz = nt.nodes.new('ShaderNodeTexNoise')
    mz.inputs['Scale'].default_value = 3.0
    mz.inputs['Detail'].default_value = 4.0
    nt.links.new(lc.outputs['Vector'], mz.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.38
    mr.inputs['From Max'].default_value = 0.62
    mr.inputs['To Min'].default_value = 0.74 if not madeira else 0.9
    mr.inputs['To Max'].default_value = 1.06
    nt.links.new(mz.outputs['Fac'], mr.inputs['Value'])
    # poros/buracos escuros (Voronoi F1 pequeno), só nas pedras com poros
    vz = nt.nodes.new('ShaderNodeTexVoronoi')
    vz.inputs['Scale'].default_value = 55.0
    nt.links.new(lc.outputs['Vector'], vz.inputs['Vector'])
    vr = nt.nodes.new('ShaderNodeMapRange')
    vr.inputs['From Min'].default_value = 0.0
    vr.inputs['From Max'].default_value = 0.09
    vr.inputs['To Min'].default_value = 1.0 - 0.45 * min(1.0, P['poros'])
    vr.inputs['To Max'].default_value = 1.0
    nt.links.new(vz.outputs['Distance'], vr.inputs['Value'])
    # líquen/manchas claras raras (pontos acima do limiar)
    lq = nt.nodes.new('ShaderNodeTexNoise')
    lq.inputs['Scale'].default_value = 22.0
    lq.inputs['Detail'].default_value = 3.0
    nt.links.new(lc.outputs['Vector'], lq.inputs['Vector'])
    lr = nt.nodes.new('ShaderNodeMapRange')
    lr.inputs['From Min'].default_value = 0.68
    lr.inputs['From Max'].default_value = 0.76
    lr.inputs['To Min'].default_value = 1.0
    lr.inputs['To Max'].default_value = 1.0 if madeira else 1.22
    nt.links.new(lq.outputs['Fac'], lr.inputs['Value'])
    e1 = nt.nodes.new('ShaderNodeMath')
    e1.operation = 'MULTIPLY'
    nt.links.new(mr.outputs['Result'], e1.inputs[0])
    nt.links.new(vr.outputs['Result'], e1.inputs[1])
    e2 = nt.nodes.new('ShaderNodeMath')
    e2.operation = 'MULTIPLY'
    nt.links.new(e1.outputs[0], e2.inputs[0])
    nt.links.new(lr.outputs['Result'], e2.inputs[1])
    m6 = nt.nodes.new('ShaderNodeMath')
    m6.operation = 'MULTIPLY'
    nt.links.new(m6a.outputs[0], m6.inputs[0])
    nt.links.new(e2.outputs[0], m6.inputs[1])
    # matiz: pedras um pouco mais quentes ou frias pelo 'tom'
    quente = nt.nodes.new('ShaderNodeMix')
    quente.data_type = 'RGBA'
    quente.inputs['A'].default_value = (cor[0] * 0.92, cor[1] * 0.97, cor[2] * 1.06, 1)
    quente.inputs['B'].default_value = (cor[0] * 1.08, cor[1] * 1.0, cor[2] * 0.9, 1)
    nt.links.new(nz.outputs['Fac'], quente.inputs['Factor'])
    mc = nt.nodes.new('ShaderNodeMix')
    mc.data_type = 'RGBA'
    mc.blend_type = 'MULTIPLY'
    mc.inputs['Factor'].default_value = 1.0
    nt.links.new(quente.outputs['Result'], mc.inputs['A'])
    nt.links.new(m6.outputs[0], mc.inputs['B'])
    nt.links.new(mc.outputs['Result'], bs.inputs['Base Color'])
    # aspereza: mais lisa no topo gasto, mais áspera nas frestas
    ma = nt.nodes.new('ShaderNodeMapRange')
    ma.inputs['To Min'].default_value = asp[0]
    ma.inputs['To Max'].default_value = asp[1]
    nt.links.new(nz.outputs['Fac'], ma.inputs['Value'])
    nt.links.new(ma.outputs['Result'], bs.inputs['Roughness'])
    return m


def material_junta(nome, cor):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    ca = nt.nodes.new('ShaderNodeVertexColor')                # ruído periódico gravado nos vértices
    ca.layer_name = 'ruido'
    mc = nt.nodes.new('ShaderNodeMix')
    mc.data_type = 'RGBA'
    mc.inputs['A'].default_value = (cor[0] * 0.7, cor[1] * 0.7, cor[2] * 0.7, 1)
    mc.inputs['B'].default_value = (cor[0] * 1.3, cor[1] * 1.25, cor[2] * 1.2, 1)
    nt.links.new(ca.outputs['Color'], mc.inputs['Factor'])
    # grão (areia/terra) sem costura: ruído 4D no toro — (cos 2πx/T, sin 2πx/T, cos 2πy/T) + W = sin 2πy/T
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sp.inputs['Vector'])
    R = T / (2 * math.pi)
    trig = []
    for eixo, op in (('X', 'COSINE'), ('X', 'SINE'), ('Y', 'COSINE'), ('Y', 'SINE')):
        k = nt.nodes.new('ShaderNodeMath')
        k.operation = 'MULTIPLY'
        k.inputs[1].default_value = 2 * math.pi / T
        nt.links.new(sp.outputs[eixo], k.inputs[0])
        t_ = nt.nodes.new('ShaderNodeMath')
        t_.operation = op
        nt.links.new(k.outputs[0], t_.inputs[0])
        e_ = nt.nodes.new('ShaderNodeMath')
        e_.operation = 'MULTIPLY'
        e_.inputs[1].default_value = R
        nt.links.new(t_.outputs[0], e_.inputs[0])
        trig.append(e_)
    cv = nt.nodes.new('ShaderNodeCombineXYZ')
    for i_, e_ in enumerate(trig[:3]):
        nt.links.new(e_.outputs[0], cv.inputs[i_])
    gz = nt.nodes.new('ShaderNodeTexNoise')
    gz.noise_dimensions = '4D'
    gz.inputs['Scale'].default_value = 260.0
    gz.inputs['Detail'].default_value = 2.0
    nt.links.new(cv.outputs['Vector'], gz.inputs['Vector'])
    nt.links.new(trig[3].outputs[0], gz.inputs['W'])
    gr = nt.nodes.new('ShaderNodeMapRange')
    gr.inputs['From Min'].default_value = 0.3
    gr.inputs['From Max'].default_value = 0.7
    gr.inputs['To Min'].default_value = 0.72
    gr.inputs['To Max'].default_value = 1.22
    nt.links.new(gz.outputs['Fac'], gr.inputs['Value'])
    mg = nt.nodes.new('ShaderNodeMix')
    mg.data_type = 'RGBA'
    mg.blend_type = 'MULTIPLY'
    mg.inputs['Factor'].default_value = 1.0
    nt.links.new(mc.outputs['Result'], mg.inputs['A'])
    nt.links.new(gr.outputs['Result'], mg.inputs['B'])
    nt.links.new(mg.outputs['Result'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = P.get('asp_junta', 0.95)
    return m


def ligar_altura(materiais, zmin, zmax):
    """Prepara a emissão = altura normalizada (bake EMIT) em todos os materiais."""
    for m in materiais:
        nt = m.node_tree
        bs = nt.nodes['Principled BSDF']
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = zmin
        mr.inputs['From Max'].default_value = zmax
        nt.links.new(geo.outputs['Position'], sep.inputs['Vector'])
        nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], bs.inputs['Emission Color'])
        m['_emissao'] = 1


def forca_emissao(materiais, v):
    for m in materiais:
        m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = v


# ------------------------------------------------------------------------------------------------- geometria
mat_pedra = material_pedra('Pedra', P['cor'], P['var'], P['asp'], madeira=PADRAO == 'madeira')
mat_junta = material_junta('Junta', P['junta'])


def malha_peca(pc, semente):
    """Cubo de contorno irregular -> bisel + subdivisão (modificadores, avaliados) -> deslocamento com ruído próprio."""
    r = random.Random(semente)
    sub = P.get('sub', 2)
    # +6 %: o bisel + subdivisão encolhem a peça (Catmull-Clark puxa os cantos); sem isto as juntas ficavam largas
    k_ = 1.06 if sub > 0 else 1.0
    w, d = pc['w'] * k_, pc['d'] * k_
    e = pc.get('e', P['esp'] * r.uniform(0.85, 1.15))
    bm = bmesh.new()
    rocha = pc.get('forma', P.get('forma', 'rocha' if PADRAO in ('terra', 'terra_pedras') else 'cubo')) == 'rocha'
    if rocha:
        # seixo/rocha: esfera achatada e irregular (o cubo deixava "caixas" na terra); topo em z = 0
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.5)
        for v in bm.verts:
            v.co.x *= w * r.uniform(0.85, 1.15)
            v.co.y *= d * r.uniform(0.85, 1.15)
            v.co.z = v.co.z * e * 1.6 - 0.8 * e
            v.co += Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * P['irreg'] * min(w, d) * 0.35
    else:
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= w
            v.co.y *= d
            v.co.z = (v.co.z + 0.5) * e - e
            v.co.x += r.uniform(-1, 1) * P['irreg'] * w
            v.co.y += r.uniform(-1, 1) * P['irreg'] * d
    me = bpy.data.meshes.new('tmp')
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('tmp', me)
    col.objects.link(ob)
    if not rocha:
        bv = ob.modifiers.new('bisel', 'BEVEL')
        bv.width = min(r.uniform(*P['bisel']), 0.45 * min(w, d, e))
        bv.segments = 3
    if sub > 0 or rocha:
        ss = ob.modifiers.new('sub', 'SUBSURF')
        ss.levels = max(1, sub)
        ss.render_levels = max(1, sub)
    dg = bpy.context.evaluated_depsgraph_get()
    final = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    # deslocamento: rugas (ruído), desgaste do topo (borda mais gasta), poros/buracos (Voronoi) nas lajes
    off = Vector((r.uniform(-500, 500), r.uniform(-500, 500), r.uniform(-500, 500)))
    final.calc_normals_split() if hasattr(final, 'calc_normals_split') else None
    for v in final.vertices:
        p = v.co
        n = v.normal
        k = noise.noise((p * 18.0) + off) * P['rugas'] + noise.noise((p * 55.0) + off) * P['rugas'] * 0.2
        if p.z > -0.02:
            rx, ry = p.x / max(w * 0.5, 1e-3), p.y / max(d * 0.5, 1e-3)
            k += max(0.0, 1.0 - (rx * rx + ry * ry)) * P['cupula'] * max(n.z, 0.0) * min(1.0, max(w, d) / 0.15)  # topo abaulado (proporcional ao tamanho)
            k += noise.noise((p * 35.0) + off * 1.7) * P['lascas'] * ((1.0 - abs(n.z)) + 0.25)  # bordas lascadas
        if P['poros'] > 0 and p.z > -0.004:
            dist = noise.voronoi((p * 45.0) + off)[0][0]
            k -= P['poros'] * 0.004 * max(0.0, 0.18 - dist) / 0.18
        v.co = p + n * k
    return final


def log(msg):
    print('[pisos %.1fs] %s' % (time.time() - t0, msg), flush=True)


pecas = LAYOUT[PADRAO]()
log('%d peças no layout' % len(pecas))
# malha ÚNICA com todas as peças (e as cópias da borda): o bake "selecionado para ativo" com centenas de objetos
# levava >17 min (um BVH por objeto); numa malha só leva segundos. 'tom' e 'loc' por vértice deixam as cópias iguais.
V, F, TOM, LOC, FM = [], [], [], [], []
# muitas peças (asfalto, chapa): 24 malhas-base por forma no tamanho típico, reaproveitadas com escala
INSTANCIAR = len(pecas) > 350
cache = {}
if INSTANCIAR:
    ws_ = sorted(pc['w'] for pc in pecas)
    ds_ = sorted(pc['d'] for pc in pecas)
    W0, D0 = ws_[len(ws_) // 2], ds_[len(ds_) // 2]
for i, pc in enumerate(pecas):
    if INSTANCIAR:
        chave = (pc.get('forma', P.get('forma', 'cubo')), i % 24)
        if chave not in cache:
            me = malha_peca(dict(pc, w=W0, d=D0), SEMENTE * 1000 + len(cache))
            cache[chave] = ([v.co.copy() for v in me.vertices], [tuple(pl.vertices) for pl in me.polygons])
            bpy.data.meshes.remove(me)
        co0, faces = cache[chave]
        sx, sy = pc['w'] / W0, pc['d'] / D0
        sz = (sx + sy) / 2
        co = [Vector((c.x * sx, c.y * sy, c.z * sz)) for c in co0]
    else:
        me = malha_peca(pc, SEMENTE * 1000 + i)
        co = [v.co.copy() for v in me.vertices]
        faces = [tuple(pl.vertices) for pl in me.polygons]
        bpy.data.meshes.remove(me)
    imat = 1 if pc.get('emis') else 0
    tom = rng.random()
    semente = Vector((rng.uniform(-50, 50), rng.uniform(-50, 50), rng.uniform(-50, 50)))
    yaw = pc.get('yaw', rng.uniform(-1, 1) * (4.0 if PADRAO in ('paralelepipedo', 'terra_pedras', 'terra') else 0.8))
    z = pc.get('z', rng.uniform(-1, 1) * P['desnivel'])
    rot = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(rng.uniform(-1, 1) * P['incl']), 4, 'X')         @ Matrix.Rotation(math.radians(rng.uniform(-1, 1) * P['incl']), 4, 'Y')
    raio = max(pc['w'], pc['d']) * 0.75
    for dx in (-T, 0.0, T):
        for dy in (-T, 0.0, T):
            cx, cy = pc['cx'] + dx, pc['cy'] + dy
            if cx + raio < -0.05 or cx - raio > T + 0.05 or cy + raio < -0.05 or cy - raio > T + 0.05:
                continue
            m = Matrix.Translation((cx, cy, z)) @ rot
            base = len(V)
            V.extend(m @ c for c in co)
            F.extend(tuple(base + k for k in f) for f in faces)
            FM.extend([imat] * len(faces))
            TOM.extend([tom] * len(co))
            LOC.extend(c + semente for c in co)
    if i % 50 == 0:
        log('peça %d/%d, %d vértices' % (i, len(pecas), len(V)))
me_p = bpy.data.meshes.new('pecas')
me_p.from_pydata([tuple(v) for v in V], [], F)
at_t = me_p.attributes.new('tom', 'FLOAT', 'POINT')
at_t.data.foreach_set('value', TOM)
at_l = me_p.attributes.new('loc', 'FLOAT_VECTOR', 'POINT')
at_l.data.foreach_set('vector', [x for c in LOC for x in c])
me_p.materials.append(mat_pedra)
EMISSIVO = any(FM)
mat_emis = None
if EMISSIVO:
    # linhas de guia luminosas: material próprio (índice 1); na passada E só ele emite (máscara de emissão)
    mat_emis = bpy.data.materials.new('Emissivo')
    mat_emis.use_nodes = True
    be = mat_emis.node_tree.nodes['Principled BSDF']
    be.inputs['Base Color'].default_value = (0.05, 0.06, 0.07, 1)
    be.inputs['Roughness'].default_value = 0.25
    me_p.materials.append(mat_emis)
me_p.polygons.foreach_set('material_index', FM)
for pl in me_p.polygons:
    pl.use_smooth = True
ob_p = bpy.data.objects.new('pecas', me_p)
col.objects.link(ob_p)
objetos = [ob_p]
log('malha das peças: %d vértices, %d faces' % (len(V), len(F)))

# juntas: grade de terra mais baixa, com ruído periódico (período T)
N = 240
ondas_z = gerar_ondas(0, 64, P.get('amp_junta', 0.0018 if PADRAO not in ('terra', 'terra_pedras') else 0.0045))
ondas_c = gerar_ondas(0, 64, 0.9)
bm = bmesh.new()
grade = [[bm.verts.new((-0.1 + (T + 0.2) * i / N, -0.1 + (T + 0.2) * j / N, 0)) for j in range(N + 1)] for i in range(N + 1)]
for i in range(N):
    for j in range(N):
        bm.faces.new((grade[i][j], grade[i + 1][j], grade[i + 1][j + 1], grade[i][j + 1]))
for v in bm.verts:
    v.co.z = P['zj'] + onda_periodica(v.co.x, v.co.y, ondas_z)
me_j = bpy.data.meshes.new('junta')
bm.to_mesh(me_j)
bm.free()
cl = me_j.color_attributes.new('ruido', 'FLOAT_COLOR', 'POINT')
for i, v in enumerate(me_j.vertices):
    val = 0.5 + 0.5 * math.tanh(onda_periodica(v.co.x, v.co.y, ondas_c))
    cl.data[i].color = (val, val, val, 1.0)
me_j.materials.append(mat_junta)
ob_j = bpy.data.objects.new('juntas', me_j)
col.objects.link(ob_j)
objetos.append(ob_j)

# faixa de altura (cm) para normalizar
zs = [(o.matrix_world @ Vector(c)).z for o in objetos for c in o.bound_box]
log('juntas prontas; bake começando (%s)' % cena.cycles.device)
zmin, zmax = min(zs), max(zs)
MATS = [mat_pedra, mat_junta] + ([mat_emis] if mat_emis else [])
ligar_altura(MATS, zmin, zmax)

# --------------------------------------------------------------------------------------------------- bake
bpy.ops.mesh.primitive_plane_add(size=T, location=(T / 2, T / 2, 0.0))
plano = bpy.context.active_object
pm = bpy.data.materials.new('Alvo')
pm.use_nodes = True
plano.data.materials.append(pm)
no_img = pm.node_tree.nodes.new('ShaderNodeTexImage')
pm.node_tree.nodes.active = no_img
for o in bpy.data.objects:
    o.select_set(o in objetos)
plano.select_set(True)
bpy.context.view_layer.objects.active = plano

NOME = ''.join(p.capitalize() for p in PADRAO.split('_'))
pasta = os.path.join(SAIDA, PADRAO)
os.makedirs(pasta, exist_ok=True)


def bake(tipo, nome_img, cor_srgb=False, amostras=1, prof=8, **kw):
    img = bpy.data.images.new(nome_img, RES, RES, float_buffer=prof == 16)
    img.colorspace_settings.name = 'sRGB' if cor_srgb else 'Non-Color'
    no_img.image = img
    cena.cycles.samples = amostras
    log('bake %s...' % tipo)
    bpy.ops.object.bake(type=tipo, use_selected_to_active=True, cage_extrusion=0.15, max_ray_distance=0.4, margin=0,
                        use_clear=True, **kw)
    log('bake %s pronto' % tipo)
    return img


def salvar(img, nome, prof=8):
    cena.render.image_settings.file_format = 'PNG'
    cena.render.image_settings.color_depth = str(prof)
    cena.render.image_settings.color_mode = 'RGB' if prof == 8 else 'BW'
    caminho = os.path.join(pasta, nome)
    img.save_render(caminho, scene=cena)
    return caminho


tempos = {}
forca_emissao(MATS, 0.0)
t = time.time(); img_bc = bake('DIFFUSE', 'bc', cor_srgb=True, pass_filter={'COLOR'}); tempos['cor'] = round(time.time() - t, 1)
t = time.time(); img_n = bake('NORMAL', 'n', normal_space='TANGENT', normal_r='POS_X', normal_g='NEG_Y', normal_b='POS_Z'); tempos['normal'] = round(time.time() - t, 1)
t = time.time(); img_r = bake('ROUGHNESS', 'r'); tempos['aspereza'] = round(time.time() - t, 1)
t = time.time(); img_ao = bake('AO', 'ao', amostras=48); tempos['ao'] = round(time.time() - t, 1)
forca_emissao(MATS, 1.0)
t = time.time(); img_h = bake('EMIT', 'h', prof=16); tempos['altura'] = round(time.time() - t, 1)
img_e = None
if EMISSIVO:
    # máscara de emissão: só o material das linhas emite (branco); pedra/junta emitem preto
    for m_ in MATS:
        bs_ = m_.node_tree.nodes['Principled BSDF']
        for l_ in list(bs_.inputs['Emission Color'].links):
            m_.node_tree.links.remove(l_)
        bs_.inputs['Emission Color'].default_value = (1, 1, 1, 1) if m_ is mat_emis else (0, 0, 0, 1)
    t = time.time(); img_e = bake('EMIT', 'e'); tempos['emissao'] = round(time.time() - t, 1)

# altura: renormaliza pela faixa VISÍVEL (topo das pedras até o fundo das juntas), não pela caixa inteira das peças
import numpy as np
hv = np.array(img_h.pixels[:], dtype=np.float32).reshape(-1, 4)[:, 0]
hlo, hhi = float(np.percentile(hv, 0.2)), float(np.percentile(hv, 99.8))
hn = np.clip((hv - hlo) / max(hhi - hlo, 1e-6), 0.0, 1.0)
px4 = np.ones((RES * RES, 4), dtype=np.float32)
px4[:, 0] = px4[:, 1] = px4[:, 2] = hn
img_h.pixels = px4.ravel().tolist()
faixa_cm = (hhi - hlo) * (zmax - zmin) * 100.0
log('altura visível: %.2f cm' % faixa_cm)

arq = {}
arq['BC'] = salvar(img_bc, 'T_%s_BC.png' % NOME)
arq['N'] = salvar(img_n, 'T_%s_N.png' % NOME)
arq['H'] = salvar(img_h, 'T_%s_H.png' % NOME, prof=16)
if img_e is not None:
    arq['E'] = salvar(img_e, 'T_%s_E.png' % NOME)
# ARH: R = AO, G = aspereza, B = altura (8 bits)
ao, ru, hh = list(img_ao.pixels), list(img_r.pixels), list(img_h.pixels)
arh = bpy.data.images.new('arh', RES, RES)
arh.colorspace_settings.name = 'Non-Color'
px = [0.0] * (RES * RES * 4)
px[0::4] = ao[0::4]
px[1::4] = ru[0::4]
px[2::4] = hh[0::4]
px[3::4] = [1.0] * (RES * RES)
arh.pixels = px
arq['ARH'] = salvar(arh, 'T_%s_ARH.png' % NOME)
info = {'padrao': PADRAO, 'nome': NOME, 'ladrilho_cm': round(T * 100, 1), 'relevo_cm': round(faixa_cm, 2), 'pecas': len(pecas), 'objetos': len(objetos), 'emissivo': bool(img_e is not None), 'resolucao': RES,
        'semente': SEMENTE, 'tempos_s': tempos, 'total_s': round(time.time() - t0, 1), 'arquivos': arq,
        'gpu': cena.cycles.device}
json.dump(info, open(os.path.join(pasta, 'info.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('PISOS ' + json.dumps(info, ensure_ascii=False))
