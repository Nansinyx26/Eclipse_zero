"""Aplica o KIT DE MURALHA nas muralhas de Aurora (P2 aprovado pelo usuário; editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Muralhas/aplicar_muralhas_aurora.py auditar|aplicar|desfazer
- Lê as caixas de muro (altura >= 600, espessura <= 150) dos EZCityBlock 'aurora_praca' e 'aurora_bairro_base'
  (criadas pelo Tools/Mundo/construir_cidade.py: praça com muros norte/oeste/leste e 2 vãos no leste; bairro com
  3 muros; o lado sul de cada um é aberto).
- 'auditar' só calcula e imprime o plano + conflitos com outros atores de Aurora (nada muda).
- 'aplicar':
    * backup das caixas originais em Saved/bak_muralhas/muros_aurora_original.json (gravado uma vez só);
    * as caixas de muro NÃO saem da lista (o Tools/Pisos/aplicar_pisos_aurora.py usa índices de caixa): ficam
      neutralizadas (1 cm, 3 m abaixo do chão, sem colisão);
    * kit por trecho: retas de 8 m (escala X ajustada ao trecho), torre redonda em cada quina e ponta (centro na
      linha da face de fora), portão em cada vão (sem folhas nem grade: passagem aberta), contrafortes do lado de
      fora a cada 2 retas nos muros que não dão para a rua entre a praça e o bairro;
    * lado SUL (aberto no construir_cidade.py; o usuário pediu fechado em 2026-12-06): muro só do kit, com portão
      aberto nas ruas (praça x = 0,5: rua até Carmesin; bairro x = 0,3: rua de ligação com a praça);
    * sem torre a < 8 m de uma estrutura alta (torre da Aurora) ou de um portão (a quina sudoeste do bairro tapava
      a passagem leste da praça): ali a quina fica em ângulo reto;
    * face de DENTRO do kit alinhada com a face de dentro do muro antigo (o espaço interno não muda);
    * atores com a tag EZ_Muralha_Aurora e rótulo Muralha_Aurora_*; salva só esses pacotes e os dos 2 blocos.
- 'desfazer': apaga os atores do kit e devolve as caixas do backup.
Se o construir_cidade.py for rodado de novo, ele recria as caixas de muro: rode este 'aplicar' depois (as caixas
ficam escondidas dentro do kit de qualquer forma). Imprime MURALHA_AURORA {json}."""
import json
import math
import os
import sys

import unreal

TAG = 'EZ_Muralha_Aurora'
KIT = '/Game/EclipseZero/Buildings/Muralhas/'
MALHA = {'Reta': KIT + 'Reta/SM_Muralha_Reta', 'Torre': KIT + 'Torre_Redonda/SM_Muralha_Torre_Redonda',
         'Portao': KIT + 'Portao/SM_Muralha_Portao', 'Contraforte': KIT + 'Contraforte/SM_Muralha_Contraforte'}
BLOCOS = ('aurora_praca', 'aurora_bairro_base')
BAK = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Saved/bak_muralhas/muros_aurora_original.json'
T = 240.0            # espessura da reta do kit (cm)
MOD = 800.0          # comprimento da reta do kit (cm)
VAO_MAX = 1500.0     # vão entre trechos de um mesmo muro que vira portão
AFUNDA = 20.0        # o kit desce 20 cm (talude no chão, sem fresta)
# Lado SUL (aberto no construir_cidade.py): fechado só pelo kit (sem caixa nova no bloco), com portão aberto onde as
# ruas cruzam: (centro como fração do lado, meia largura do vão em cm, sem contrafortes?).
#   praça: a rua que desce até Carmesin sai em x = 0,5 do lado;
#   bairro: a rua de ligação com a praça entra em x = 0,3 (e corre rente ao muro sul por fora → sem contrafortes).
SUL = {'aurora_praca': ([(0.5, 300.0)], False), 'aurora_bairro_base': ([(0.3, 350.0)], True)}
E_MURO = 120.0       # espessura dos muros antigos (construir_cidade.py)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acao = sys.argv[1] if len(sys.argv) > 1 else 'auditar'
r = {'acao': acao, 'erros': [], 'pecas': {}, 'conflitos': []}


def meus():
    return [x for x in EAS.get_all_level_actors() if TAG in [str(t) for t in x.tags]]


def eh_muro(b):
    s = b.get_editor_property('size')
    return s.z >= 600 and min(s.x, s.y) <= 150 and max(s.x, s.y) >= 300


def blocos():
    out = {}
    for a in EAS.get_all_level_actors():
        if isinstance(a, unreal.EZCityBlock) and a.get_actor_label() in BLOCOS:
            out[a.get_actor_label()] = a
    return out


def caixa_dict(i, b):
    c, s, k = b.get_editor_property('center'), b.get_editor_property('size'), b.get_editor_property('color')
    return {'i': i, 'center': [c.x, c.y, c.z], 'size': [s.x, s.y, s.z], 'yaw': b.get_editor_property('yaw'),
            'color': [k.r, k.g, k.b, k.a], 'glow': b.get_editor_property('glow'),
            'collision': b.get_editor_property('collision'), 'cylinder': b.get_editor_property('cylinder'),
            'ceiling': b.get_editor_property('ceiling'), 'cloth': b.get_editor_property('cloth')}


def ler_muros(bl, lista_bak=None):
    """Muros (no espaço do bloco) a partir das caixas atuais ou do backup."""
    caixas = list(bl.get_editor_property('boxes'))
    piso = max((b for b in caixas if b.get_editor_property('size').z <= 20),
               key=lambda b: b.get_editor_property('size').x * b.get_editor_property('size').y)
    pc = piso.get_editor_property('center')
    muros = []
    fonte = lista_bak if lista_bak is not None else [caixa_dict(i, b) for i, b in enumerate(caixas) if eh_muro(b)]
    for d in fonte:
        (cx, cy, cz), (sx, sy, sz) = d['center'], d['size']
        if sx >= sy:
            muros.append({'i': d['i'], 'eixo': 'X', 'linha': cy, 'a': cx - sx / 2, 'b': cx + sx / 2, 'esp': sy,
                          'n': 1.0 if cy > pc.y else -1.0, 'h': sz})
        else:
            muros.append({'i': d['i'], 'eixo': 'Y', 'linha': cx, 'a': cy - sy / 2, 'b': cy + sy / 2, 'esp': sx,
                          'n': 1.0 if cx > pc.x else -1.0, 'h': sz})
    return muros, piso


def muros_sul(nome, piso):
    """Muro sul novo (+Y = sul): de quina a quina do piso, cortado nos vãos das ruas."""
    if nome not in SUL:
        return []
    vaos, sem_cf = SUL[nome]
    c, s = piso.get_editor_property('center'), piso.get_editor_property('size')
    wx, wy = s.x - 200.0, s.y - 200.0                  # o piso tem 1 m de sobra em cada lado
    x0, x1 = c.x - wx / 2 - E_MURO, c.x + wx / 2 + E_MURO
    linha = c.y + wy / 2 + E_MURO / 2
    cortes = sorted((c.x - wx / 2 + f * wx - m, c.x - wx / 2 + f * wx + m) for f, m in vaos)
    out, x = [], x0
    for a, b in cortes + [(x1, x1)]:
        if a > x:
            out.append({'i': None, 'eixo': 'X', 'linha': linha, 'a': x, 'b': a, 'esp': E_MURO, 'n': 1.0, 'h': 650.0,
                        'sul': True, 'sem_cf': sem_cf})
        x = b
    return out


def linhas(muros):
    """Junta os trechos colineares: cada linha tem extensão [a, b] e os vãos entre os trechos."""
    g = {}
    for m in muros:
        g.setdefault((m['eixo'], round(m['linha']), m['n']), []).append(m)
    out = []
    for (eixo, _, n), ms in g.items():
        ms.sort(key=lambda m: m['a'])
        vaos = [(ms[k]['b'], ms[k + 1]['a']) for k in range(len(ms) - 1) if 0 < ms[k + 1]['a'] - ms[k]['b'] <= VAO_MAX]
        out.append({'eixo': eixo, 'linha': ms[0]['linha'], 'n': n, 'a': ms[0]['a'], 'b': ms[-1]['b'],
                    'esp': ms[0]['esp'], 'vaos': vaos, 'sul': any(m.get('sul') for m in ms),
                    'sem_cf': any(m.get('sem_cf') for m in ms)})
    return out


def mundo(O, eixo, ao_longo, atravessado):
    """Ponto do bloco (sem giro) → mundo."""
    if eixo == 'X':
        return unreal.Vector(O.x + ao_longo, O.y + atravessado, O.z - AFUNDA)
    return unreal.Vector(O.x + atravessado, O.y + ao_longo, O.z - AFUNDA)


def yaw_de(eixo, n):
    # kit: X local = comprimento, +Y local = lado de fora
    if eixo == 'X':
        return 0.0 if n > 0 else 180.0
    return -90.0 if n > 0 else 90.0


def planejar():
    bls = blocos()
    if len(bls) != 2:
        r['erros'].append('blocos achados: %s' % list(bls))
    bak = None
    if os.path.exists(BAK):
        with open(BAK, encoding='utf-8') as f:
            bak = json.load(f)
    plano, todas = [], []
    for nome, bl in bls.items():
        O = bl.get_actor_location()
        r.setdefault('z_blocos_m', {})[nome] = round(O.z / 100, 2)
        if abs(bl.get_actor_rotation().yaw) > 0.1:
            r['erros'].append('%s girado: o plano assume giro 0' % nome)
        muros, piso = ler_muros(bl, bak['blocos'][nome]['muros'] if bak and nome in bak.get('blocos', {}) else None)
        muros += muros_sul(nome, piso)
        for L in linhas(muros):
            L['bloco'], L['O'] = nome, O
            # centro do kit: face de dentro alinhada com a do muro antigo
            L['centro'] = L['linha'] + L['n'] * (T / 2 - L['esp'] / 2)
            L['fora'] = L['linha'] + L['n'] * (T - L['esp'] / 2)          # linha da face de fora do kit
            todas.append(L)
    # muros da rua entre a praça e o bairro: as faces de fora se olham a menos de 15 m → sem contrafortes
    for L in todas:
        L['rua'] = False
        for M in todas:
            if M is L or M['eixo'] != L['eixo'] or M['bloco'] == L['bloco'] or M['n'] != -L['n']:
                continue
            fl = (L['O'].x if L['eixo'] == 'Y' else L['O'].y) + L['fora']
            fm = (M['O'].x if M['eixo'] == 'Y' else M['O'].y) + M['fora']
            ol = (L['O'].y if L['eixo'] == 'Y' else L['O'].x)
            om = (M['O'].y if M['eixo'] == 'Y' else M['O'].x)
            sobre = min(ol + L['b'], om + M['b']) - max(ol + L['a'], om + M['a'])
            if 0 < (fm - fl) * L['n'] < 1500 and sobre > 1000:
                L['rua'] = True
    # torres: nas pontas de cada linha, centro na linha da face de fora; quinas (pontas a < 6 m) viram uma torre só
    pontas = []
    for L in todas:
        for lado, fim in (('a', L['a']), ('b', L['b'])):
            pontas.append((mundo(L['O'], L['eixo'], fim, L['fora']), L, lado))
    torres = []
    for p, L, lado in pontas:
        perto = [t for t in torres if math.hypot(t['p'].x - p.x, t['p'].y - p.y) < 600]
        if perto:
            t = perto[0]
            t['quina'] = True
            t['pontas'].append((L, lado))
            if t['L']['eixo'] != L['eixo']:        # quina: encontro das duas linhas de face de fora
                lx = t['L'] if t['L']['eixo'] == 'Y' else L
                ly = t['L'] if t['L']['eixo'] == 'X' else L
                t['p'] = unreal.Vector(lx['O'].x + lx['fora'], ly['O'].y + ly['fora'], p.z)
        else:
            torres.append({'p': p, 'L': L, 'quina': False, 'pontas': [(L, lado)]})
    # estruturas altas dos blocos (a torre da Aurora, 8,8 m, marco da praça): sem torre do kit colada nelas
    altos = []
    for nome, bl in bls.items():
        O = bl.get_actor_location()
        for b in bl.get_editor_property('boxes'):
            if b.get_editor_property('size').z >= 800:
                c = b.get_editor_property('center')
                altos.append((O.x + c.x, O.y + c.y))
    # portões (centro de cada vão): torre a menos de 8 m de um portão tapa a passagem (ex.: quina sudoeste do bairro,
    # na saída da passagem leste da praça) → sem torre ali
    portoes = [mundo(L['O'], L['eixo'], (va + vb) / 2, L['centro']) for L in todas for va, vb in L['vaos']]
    for t in torres:
        if not t['quina']:
            # ponta aberta: 2,5 m para fora ao longo do muro (não entra nos prédios do fim da fachada)
            L, lado = t['pontas'][0]
            d = -250.0 if lado == 'a' else 250.0
            if L['eixo'] == 'X':
                t['p'] = unreal.Vector(t['p'].x + d, t['p'].y, t['p'].z)
            else:
                t['p'] = unreal.Vector(t['p'].x, t['p'].y + d, t['p'].z)
        t['pula'] = (any(math.hypot(t['p'].x - ax, t['p'].y - ay) < 800 for ax, ay in altos) or
                     any(math.hypot(t['p'].x - g.x, t['p'].y - g.y) < 800 for g in portoes))
        if t['pula']:
            # sem torre: as pontas dos muros vão até a quina de fora
            for L, lado in t['pontas']:
                v = (t['p'].x - L['O'].x) if L['eixo'] == 'X' else (t['p'].y - L['O'].y)
                if lado == 'a' and v < L['a']:
                    L['a'] = v
                if lado == 'b' and v > L['b']:
                    L['b'] = v
    r['torres_puladas'] = sum(1 for t in torres if t['pula'])
    torres = [t for t in torres if not t['pula']]
    for k, t in enumerate(torres):
        plano.append(('Torre_%d%s' % (k, '_quina' if t['quina'] else '_ponta'), 'Torre', t['p'], 0.0, 1.0))
    # retas, portões e contrafortes por linha
    for j, L in enumerate(todas):
        yaw = yaw_de(L['eixo'], L['n'])
        base = '%s_%s%s' % ('P' if L['bloco'] == 'aurora_praca' else 'B', L['eixo'], j)
        cortes = []
        for k, (va, vb) in enumerate(L['vaos']):
            g = (va + vb) / 2
            plano.append(('%s_Portao%d' % (base, k), 'Portao', mundo(L['O'], L['eixo'], g, L['centro']), yaw, 1.0))
            cortes.append((g - 550, g + 550))
        trechos, x = [], L['a']
        for ca, cb in sorted(cortes):
            trechos.append((x, ca))
            x = cb
        trechos.append((x, L['b']))
        for t, (ta, tb) in enumerate(trechos):
            Lr = tb - ta
            if Lr < 100:
                continue
            n = max(1, int(round(Lr / MOD)))
            sx = max(0.75, Lr / (n * MOD))     # trecho curto: no máximo 25% mais estreita (sobra some na torre/portão)
            for i in range(n):
                c = ta + (i + 0.5) * Lr / n
                plano.append(('%s_Reta%d_%d' % (base, t, i), 'Reta', mundo(L['O'], L['eixo'], c, L['centro']), yaw, sx))
            if not L['rua'] and not L['sem_cf']:
                for i in range(2, n, 2):
                    c = ta + i * Lr / n
                    if any(math.hypot(tt['p'].x - mundo(L['O'], L['eixo'], c, L['fora']).x,
                                      tt['p'].y - mundo(L['O'], L['eixo'], c, L['fora']).y) < 700 for tt in torres):
                        continue
                    # contraforte: centro 1,2 m para fora do centro da reta (encostado na face de fora)
                    plano.append(('%s_Contraforte%d_%d' % (base, t, i), 'Contraforte',
                                  mundo(L['O'], L['eixo'], c, L['centro'] + L['n'] * 120), yaw, 1.0))
    r['linhas'] = [{'bloco': L['bloco'], 'eixo': L['eixo'], 'n': L['n'], 'de_m': round(L['a'] / 100, 1),
                    'ate_m': round(L['b'] / 100, 1), 'vaos_m': [[round(a / 100, 1), round(b / 100, 1)] for a, b in L['vaos']],
                    'rua': L['rua'], 'sul_novo': L['sul']} for L in todas]
    return plano, bls


def caixa_mundo(tipo, pos, yaw, sx):
    m = unreal.load_asset(MALHA[tipo])
    b = m.get_bounds()
    o, e = b.origin, b.box_extent
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ex, ey = e.x * sx, e.y
    wx = abs(ex * c) + abs(ey * s)
    wy = abs(ex * s) + abs(ey * c)
    cx = pos.x + o.x * sx * c - o.y * s
    cy = pos.y + o.x * sx * s + o.y * c
    return (cx - wx, cy - wy, pos.z + o.z - e.z, cx + wx, cy + wy, pos.z + o.z + e.z)


def conflitos(plano):
    outros = []
    for a in EAS.get_all_level_actors():
        tags = [str(t) for t in a.tags]
        if 'EZC_aurora' not in tags or TAG in tags or a.get_actor_label() in BLOCOS:
            continue
        o, e = a.get_actor_bounds(False)
        if max(e.x, e.y) > 4000 or o.z < -3000:       # plataformas grandes e interiores (60 m abaixo)
            continue
        outros.append((a.get_actor_label(), (o.x - e.x, o.y - e.y, o.z - e.z, o.x + e.x, o.y + e.y, o.z + e.z)))
    for nome, tipo, pos, yaw, sx in plano:
        A = caixa_mundo(tipo, pos, yaw, sx)
        for lab, B in outros:
            dx = min(A[3], B[3]) - max(A[0], B[0])
            dy = min(A[4], B[4]) - max(A[1], B[1])
            dz = min(A[5], B[5]) - max(A[2], B[2])
            if dx > 30 and dy > 30 and dz > 30:
                r['conflitos'].append([nome, lab, round(dx / 100, 1), round(dy / 100, 1)])


def salvar(pacotes):
    try:
        r['salvo'] = unreal.EditorLoadingAndSavingUtils.save_packages(pacotes, False)
    except Exception as ex:
        r['erros'].append('salvar: %s' % ex)


velhos = [x.get_package() for x in meus()]
if acao == 'desfazer':
    for x in meus():
        EAS.destroy_actor(x)
    bls = blocos()
    if os.path.exists(BAK):
        with open(BAK, encoding='utf-8') as f:
            bak = json.load(f)
        for nome, bl in bls.items():
            caixas = list(bl.get_editor_property('boxes'))
            for d in bak['blocos'].get(nome, {}).get('muros', []):
                b = caixas[d['i']]
                b.set_editor_property('center', unreal.Vector(*d['center']))
                b.set_editor_property('size', unreal.Vector(*d['size']))
                b.set_editor_property('collision', d['collision'])
                caixas[d['i']] = b
            bl.set_editor_property('boxes', caixas)
            bl.rebuild()
        r['restaurado'] = True
    salvar(velhos + [bl.get_package() for bl in bls.values()])
else:
    plano, bls = planejar()
    contagem = {}
    for _, tipo, _, _, _ in plano:
        contagem[tipo] = contagem.get(tipo, 0) + 1
    r['pecas'] = contagem
    r['escalas_reta'] = sorted({round(p[4], 3) for p in plano if p[1] == 'Reta'})
    conflitos(plano)
    if acao == 'aplicar' and not r['erros']:
        # backup (uma vez só: a 1ª aplicação guarda as caixas originais)
        if not os.path.exists(BAK):
            dados = {'blocos': {}}
            for nome, bl in bls.items():
                dados['blocos'][nome] = {'muros': [caixa_dict(i, b) for i, b in enumerate(bl.get_editor_property('boxes'))
                                                   if eh_muro(b)]}
            os.makedirs(os.path.dirname(BAK), exist_ok=True)
            with open(BAK, 'w', encoding='utf-8') as f:
                json.dump(dados, f, indent=1)
            r['backup'] = BAK
        for x in meus():
            EAS.destroy_actor(x)
        # neutraliza as caixas de muro (mantém os índices)
        for nome, bl in bls.items():
            caixas = list(bl.get_editor_property('boxes'))
            n = 0
            for i, b in enumerate(caixas):
                if eh_muro(b):
                    b.set_editor_property('center', unreal.Vector(b.get_editor_property('center').x,
                                                                  b.get_editor_property('center').y, -300.0))
                    b.set_editor_property('size', unreal.Vector(1, 1, 1))
                    b.set_editor_property('collision', False)
                    caixas[i] = b
                    n += 1
            bl.set_editor_property('boxes', caixas)
            bl.rebuild()
            r.setdefault('caixas_neutralizadas', {})[nome] = n
        for nome, tipo, pos, yaw, sx in plano:
            ator = EAS.spawn_actor_from_class(unreal.StaticMeshActor, pos, unreal.Rotator(0, 0, yaw))
            ator.set_actor_label('Muralha_Aurora_' + nome)
            ator.set_actor_scale3d(unreal.Vector(sx, 1, 1))
            ator.static_mesh_component.set_static_mesh(unreal.load_asset(MALHA[tipo]))
            ator.tags = [unreal.Name(TAG)]
            ator.set_folder_path('EclipseZero/Aurora/Muralhas')
        salvar(velhos + [x.get_package() for x in meus()] + [bl.get_package() for bl in bls.values()])
        r['atores'] = len(meus())
print('MURALHA_AURORA ' + json.dumps(r, ensure_ascii=False))
