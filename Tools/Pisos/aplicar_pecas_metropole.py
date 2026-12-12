"""Aplica as PEÇAS modulares cyberpunk (Tools/Blender/gerar_pecas.py, importar_pecas.py) na Metrópole Tecnológica
(construir_metropole.py + aplicar_pisos_metropole.py), editor com o PIE parado (abre o mapa se preciso):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Pisos/aplicar_pecas_metropole.py [desfazer] [mapa=8k]
Em cada uma das 9 zonas (calçada a +8 cm sobre a rua da caverna):
  - meio-fio técnico (SM_MeioFioTec) no contorno, topo rente à calçada (+8 cm), cantoneira de aço virada para a rua;
  - canaleta com grade (SM_CanaletaGrade) na rua, colada ao meio-fio, 1,2 cm acima do asfalto (o piso é uma grade
    contínua: não dá para afundar a canaleta), com um fundo escuro fino por baixo da grade (parece vazada);
  - a faixa antiga de "meio-fio claro" (caixa 1,2 m × 12 cm) some (sem visual e sem colisão) e o contorno de neon vira
    uma linha de LED rente ao piso logo atrás do meio-fio (prompt 03: luz integrada como detalhe, sem exagero).
Ruas da caverna: tampas de manutenção (SM_TampaManutencao) numa grade de ~24 m (metade sorteada); algumas também no
Distrito Industrial e nos Subníveis.
Distrito Industrial: 2 plataformas de carga de 48 cm (prompt 03 §4) com degraus técnicos (SM_DegrausTec) e borda de
meio-fio técnico (cantoneira para fora).
Concreto mais escuro só na Metrópole (a caverna tem exposição +0,6 e o concreto claro das peças estourava em
branco): MIs filhas com BaseColorFactor 0,42 em /Game/EclipseZero/Environment/Ground/Cyberpunk/Metropole/Pecas
(EZPieceInstancer.Materials; nos degraus, override do ator). A demo e as MIs originais não mudam.
Cada peça só entra onde traços de cima acham o chão esperado (nada atravessando torre, poste ou estrutura do
original). Peças repetidas por AEZPieceInstancer (HISM). Tags EZ_Pecas_Metropole + EZC_metropole (reconstruir a
Metrópole apaga; depois rodar aplicar_pisos_metropole.py e este). As caixas mudadas ficam em
Saved/bak_pisos/metropole_pecas[_8k].json; 'desfazer' remove as peças e devolve as caixas.
Imprime PECAS_METROPOLE {json}."""
import json
import math
import os
import random
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
PASTA_MI_P = '/Game/EclipseZero/Environment/Ground/Cyberpunk/Metropole/Pecas'
ESCURO = {'concreto': 0.42}   # slot -> fator da cor base
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SL = unreal.SystemLibrary
TAG = 'EZ_Pecas_Metropole'
PECAS = '/Game/EclipseZero/Environment/Ground/ModularMeshes/Pecas/'
G = '/Game/EclipseZero/Environment/Ground/'
PROF = -25000.0           # piso da caverna (construir_metropole.py)
CALC = 8.0                # topo da calçada das zonas (cm acima do piso da caverna)
SOBE_CAN = 1.2            # canaleta acima do asfalto
SOBE_TAMPA = 0.6
DOCA_H = 48.0             # plataforma de carga = 3 degraus de 16 cm
args = sys.argv[1:]
desfazer = 'desfazer' in args
mapa8k = 'mapa=8k' in args
MAPA = '/Game/EclipseZero/Maps/L_Eclipse_Mundo_8k' if mapa8k else '/Game/EclipseZero/Maps/L_Eclipse_Mundo'
LISTA = RAIZ + 'Saved/bak_pisos/metropole_pecas%s.json' % ('_8k' if mapa8k else '')
r = {'erros': [], 'desfazer': desfazer, 'mapa': MAPA.split('/')[-1]}
V = unreal.Vector

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0] != MAPA:
    unreal.EditorLoadingAndSavingUtils.load_map(MAPA)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
guids = [d.get_editor_property('guid') for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
         if str(d.get_editor_property('label')).startswith(('Metropole_', 'Piso_Metro_', 'metro_', 'PecasMetro_'))]
unreal.WorldPartitionBlueprintLibrary.load_actors(guids)
todos = ATORES.get_all_level_actors()
blocos = {a.get_actor_label(): a for a in todos if isinstance(a, unreal.EZCityBlock)}
n_rem = 0
for a in todos:
    if TAG in [str(t) for t in a.tags]:
        ATORES.destroy_actor(a)
        n_rem += 1
r['removidos'] = n_rem


def vec(v):
    return [round(v.x, 2), round(v.y, 2), round(v.z, 2)]


def estado(b):
    return {'center': vec(b.get_editor_property('center')), 'size': vec(b.get_editor_property('size')),
            'collision': b.get_editor_property('collision'), 'collision_only': b.get_editor_property('collision_only')}


def aplicar_estado(b, e):
    b.set_editor_property('center', V(*e['center']))
    b.set_editor_property('size', V(*e['size']))
    b.set_editor_property('collision', e['collision'])
    b.set_editor_property('collision_only', e['collision_only'])


# 1) devolve as caixas mudadas numa rodada anterior (só se ainda estão como este script deixou)
n_dev = 0
if os.path.exists(LISTA):
    por_bloco = {}
    for rot, i, antes, depois in json.load(open(LISTA, encoding='utf-8')):
        por_bloco.setdefault(rot, []).append((i, antes, depois))
    for rot, itens in por_bloco.items():
        bl = blocos.get(rot)
        if not bl:
            continue
        caixas = list(bl.get_editor_property('boxes'))
        mudou = False
        for i, antes, depois in itens:
            if i < len(caixas) and estado(caixas[i]) == depois:
                aplicar_estado(caixas[i], antes)
                mudou = True
                n_dev += 1
        if mudou:
            bl.modify()
            bl.set_editor_property('boxes', caixas)
            bl.rebuild()
r['caixas_devolvidas'] = n_dev
if desfazer and os.path.exists(LISTA):
    os.remove(LISTA)


def malha(nome):
    for p in EAL.list_assets(PECAS + nome, recursive=True):
        o = EAL.load_asset(p)
        if isinstance(o, unreal.StaticMesh):
            return o
    r['erros'].append('malha não achada: ' + nome)
    return None


def lado_aco(sm):
    """Sinal (eixo Y local da malha na Unreal) do lado da cantoneira: a seção cujo Y médio mais se afasta do centro."""
    melhor, sinal = 0.0, 1.0
    for s in range(sm.get_num_sections(0)):
        v = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(sm, 0, s)[0]
        if not v:
            continue
        my = sum(p.y for p in v) / len(v)
        if abs(my) > melhor:
            melhor, sinal = abs(my), (1.0 if my > 0 else -1.0)
    return sinal


def sobe_y(sm, zmin):
    v = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(sm, 0, 0)[0]
    ys = [p.y for p in v if p.z > zmin]
    return 1.0 if ys and sum(ys) / len(ys) > 0 else -1.0


def materiais_metro(sm):
    """Lista por slot: MI escura (filha da MI importada) nos slots de concreto; None nos outros."""
    mats = []
    for st in sm.get_editor_property('static_materials'):
        mi = st.get_editor_property('material_interface')
        slot = str(st.get_editor_property('material_slot_name'))
        f = next((v for k, v in ESCURO.items() if slot.endswith('_' + k)), None)
        if f is None or mi is None:
            mats.append(None)
            continue
        nm = 'MI_%s_Metro' % slot[2:]
        cam = PASTA_MI_P + '/' + nm
        novo = EAL.load_asset(cam) if EAL.does_asset_exist(cam) else             AT.create_asset(nm, PASTA_MI_P, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(novo, mi)
        MEL.set_material_instance_vector_parameter_value(novo, 'BaseColorFactor', unreal.LinearColor(f, f, f * 1.04, 1.0))
        MEL.update_material_instance(novo)
        EAL.save_loaded_asset(novo, False)
        mats.append(novo)
    return mats


MF, CAN, TAMPA, ESC = malha('MeioFioTec'), malha('CanaletaGrade'), malha('TampaManutencao'), malha('DegrausTec')
S_ACO = lado_aco(MF) if MF else 1.0
MATS = {sm.get_name(): materiais_metro(sm) for sm in (MF, CAN, TAMPA, ESC) if sm}
r['lado_cantoneira_local_y'] = S_ACO
GRADE8 = next((EAL.load_asset(p) for p in EAL.list_assets(G + 'ModularMeshes', recursive=True)
               if p.split('.')[0].endswith('/SM_Piso_Grade_8m')), None)
MI_IND = G + 'Cyberpunk/Metropole/MI_Piso_Metro_industrial'
COR = EAL.load_asset('/Game/EclipseZero/Materials/M_EZCor')

# obstáculos sem colisão (traços não acham): caixas de limite dos StaticMeshActor das zonas que não colidem
sem_colisao = []
for a in todos:
    if isinstance(a, unreal.StaticMeshActor) and a.get_actor_label().startswith('metro_'):
        if a.static_mesh_component.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION:
            o, e = a.get_actor_bounds(False)
            sem_colisao.append((o.x - e.x, o.y - e.y, o.x + e.x, o.y + e.y))
r['estruturas_sem_colisao'] = len(sem_colisao)


def chao(x, y):
    """Altura (cm acima do piso da caverna) do primeiro acerto de cima para baixo; None = nada."""
    for x0, y0, x1, y1 in sem_colisao:
        if x0 <= x <= x1 and y0 <= y <= y1:
            return 9999.0
    hit = SL.line_trace_single(w, V(x, y, PROF + 3500), V(x, y, PROF - 100), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                               True, [], unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return None
    t = hit.to_tuple()
    return t[4].z - PROF if t[0] else None


def livre(pontos, alvo, tol=3.0):
    for x, y in pontos:
        h = chao(x, y)
        if h is None or abs(h - alvo) > tol:
            return False
    return True


def yaw_para(nx, ny, s=1.0):
    """Yaw que leva o eixo local s·Y para a direção (nx, ny)."""
    return math.degrees(math.atan2(-nx * s, ny * s))


def tf(x, y, z, yaw, sx=1.0):
    return unreal.Transform(location=V(x, y, z), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            scale=V(sx, 1.0, 1.0))


def instanciador(rotulo, sm, origem, transforms, cull=0.0):
    if not transforms:
        return None
    a = ATORES.spawn_actor_from_class(unreal.EZPieceInstancer, origem)
    a.set_actor_label(rotulo)
    a.tags = [unreal.Name(TAG), unreal.Name('EZC_metropole')]
    a.set_editor_property('mesh', sm)
    a.set_editor_property('materials', MATS.get(sm.get_name(), []))
    a.set_editor_property('transforms', transforms)
    a.set_editor_property('cull_distance', cull)
    a.rebuild()
    return a


def caixa(cx, cy, cz, sx, sy, sz, cor, brilho=0.0, colisao=False):
    b = unreal.EZCityBox()
    b.set_editor_property('center', V(cx, cy, cz))
    b.set_editor_property('size', V(sx, sy, sz))
    b.set_editor_property('color', unreal.LinearColor(cor[0], cor[1], cor[2], 1.0))
    b.set_editor_property('glow', brilho)
    b.set_editor_property('collision', colisao)
    return b


def bloco(rotulo, origem, caixas):
    if not caixas:
        return None
    a = ATORES.spawn_actor_from_class(unreal.EZCityBlock, origem)
    a.set_editor_property('base_material', COR)
    a.set_editor_property('boxes', caixas)
    a.rebuild()
    a.set_actor_label(rotulo)
    a.tags = [unreal.Name(TAG), unreal.Name('EZC_metropole')]
    return a


def ao_longo(c, nx, ny, d, L, passo=200.0):
    """Centros (x, y) e escala X das peças de 2 m ao longo de um lado: normal (nx, ny), a d do centro c, comprimento L."""
    n = max(1, math.ceil(L / passo - 1e-6))
    esc = L / (n * passo)
    tx, ty = -ny, nx                                   # tangente
    return [(c[0] + nx * d + tx * (-L / 2 + (k + 0.5) * L / n), c[1] + ny * d + ty * (-L / 2 + (k + 0.5) * L / n))
            for k in range(n)], esc, (tx, ty)


LADOS = ((0.0, 1.0), (0.0, -1.0), (1.0, 0.0), (-1.0, 0.0))
caverna = blocos.get('Metropole_Caverna')
postes = []
if caverna:
    o = caverna.get_actor_location()
    for b in caverna.get_editor_property('boxes'):
        s = b.get_editor_property('size')
        if b.get_editor_property('cylinder') and s.x < 50 and s.z > 500:
            c = b.get_editor_property('center')
            postes.append((o.x + c.x, o.y + c.y))
r['postes_caverna'] = len(postes)


def perto_poste(x, y, folga):
    return any(math.hypot(x - px, y - py) < folga for px, py in postes)


def aplicar():
    global lista
    lista = []
    zonas = {}
    rnd = random.Random(29)
    cont = {'meio_fio': 0, 'meio_fio_pulados': 0, 'canaleta': 0, 'canaleta_pulada': 0, 'tampas_ruas': 0, 'tampas_zonas': 0,
            'led': 0, 'faixa_antiga_removida': 0}
    for rot in sorted(blocos):
        if not rot.startswith('Metropole_metro_'):
            continue
        zid = rot[len('Metropole_'):]
        bl = blocos[rot]
        o = bl.get_actor_location()
        caixas = list(bl.get_editor_property('boxes'))
        tam = caixas[0].get_editor_property('size').x
        zonas[zid] = (o.x, o.y, tam)
        # faixa clara antiga (meio-fio de caixa) e contorno de neon
        for i, b in enumerate(caixas):
            s, c = b.get_editor_property('size'), b.get_editor_property('center')
            antes = estado(b)
            if abs(s.z - 12) < 0.5 and abs(c.z - 14) < 0.5 and abs(min(s.x, s.y) - 120) < 0.5 and b.get_editor_property('collision'):
                b.set_editor_property('collision', False)
                b.set_editor_property('collision_only', True)
                cont['faixa_antiga_removida'] += 1
            elif abs(s.z - 6) < 0.5 and abs(c.z - 12) < 0.5 and abs(min(s.x, s.y) - 25) < 0.5 and not b.get_editor_property('collision'):
                ao_x = s.x > s.y                              # faixa ao longo de X (lados ±Y)
                nx_, ny_ = (0.0, math.copysign(1.0, c.y)) if ao_x else (math.copysign(1.0, c.x), 0.0)
                d = tam / 2 - 28.0
                b.set_editor_property('center', V(nx_ * d, ny_ * d, CALC + 0.75))
                b.set_editor_property('size', V(tam - 56.0, 8.0, 1.5) if ao_x else V(8.0, tam - 56.0, 1.5))
                cont['led'] += 1
            else:
                continue
            lista.append([rot, i, antes, estado(b)])
        bl.modify()
        bl.set_editor_property('boxes', caixas)
        bl.rebuild()

    for zid, (zx, zy, tam) in zonas.items():
        t_mf, t_can, fundo = [], [], []
        for nx, ny in LADOS:
            # meio-fio: lados ±Y inteiros, lados ±X entre eles
            L = tam if nx == 0.0 else tam - 36.0
            cs, esc, (tx, ty) = ao_longo((zx, zy), nx, ny, tam / 2 - 9.0, L)
            yaw = yaw_para(nx, ny, S_ACO)
            for x, y in cs:
                meio = 100.0 * esc
                pts = [(x, y), (x + tx * meio * 0.9, y + ty * meio * 0.9), (x - tx * meio * 0.9, y - ty * meio * 0.9)]
                if livre(pts, CALC) and not perto_poste(x, y, 140.0):
                    t_mf.append(tf(x - zx, y - zy, CALC - 15.0, yaw, esc))
                    cont['meio_fio'] += 1
                else:
                    cont['meio_fio_pulados'] += 1
            # canaleta: lados ±Y passam dos cantos (cobrem o canto), lados ±X entre eles
            L = tam + 80.0 if nx == 0.0 else tam
            cs, esc, (tx, ty) = ao_longo((zx, zy), nx, ny, tam / 2 + 20.0, L)
            yaw = yaw_para(nx, ny)
            corrida = []
            for k, p in enumerate(cs + [None]):
                ok = False
                if p is not None:
                    x, y = p
                    meio = 100.0 * esc
                    pts = [(x, y), (x + tx * meio * 0.9, y + ty * meio * 0.9), (x - tx * meio * 0.9, y - ty * meio * 0.9)]
                    ok = livre(pts, 0.0) and not perto_poste(x, y, 140.0)
                    if ok:
                        t_can.append(tf(x - zx, y - zy, SOBE_CAN, yaw, esc))
                        cont['canaleta'] += 1
                        corrida.append((x, y))
                    else:
                        cont['canaleta_pulada'] += 1
                if not ok and corrida:
                    # fundo escuro sob a grade: uma caixa por trecho contínuo
                    (xa, ya), (xb, yb) = corrida[0], corrida[-1]
                    comp = math.hypot(xb - xa, yb - ya) + 200.0 * esc
                    cx, cy = (xa + xb) / 2 - zx, (ya + yb) / 2 - zy
                    fundo.append(caixa(cx, cy, 0.375, comp if nx == 0.0 else 23.5, 23.5 if nx == 0.0 else comp, 0.25,
                                       (0.004, 0.004, 0.005)))
                    corrida = []
        instanciador('PecasMetro_%s_MeioFio' % zid, MF, V(zx, zy, PROF), t_mf)
        instanciador('PecasMetro_%s_Canaleta' % zid, CAN, V(zx, zy, PROF), t_can)
        bloco('PecasMetro_%s_FundoCanaleta' % zid, V(zx, zy, PROF), fundo)

    # tampas nas ruas da caverna
    t_tampas = []
    if caverna:
        cc = caverna.get_actor_location()
        cv = caverna.get_editor_property('boxes')[0].get_editor_property('size')
        passo = 2400.0
        nxs, nys = int((cv.x - 600) / passo), int((cv.y - 600) / passo)
        for i in range(nxs + 1):
            for j in range(nys + 1):
                if rnd.random() > 0.5:
                    continue
                x = cc.x - (nxs * passo) / 2 + i * passo + rnd.uniform(-300, 300)
                y = cc.y - (nys * passo) / 2 + j * passo + rnd.uniform(-300, 300)
                if any(abs(x - zx) < tam / 2 + 250 and abs(y - zy) < tam / 2 + 250 for zx, zy, tam in zonas.values()):
                    continue
                pts = [(x, y)] + [(x + dx, y + dy) for dx in (-60, 60) for dy in (-60, 60)]
                if livre(pts, 0.0) and not perto_poste(x, y, 150.0):
                    t_tampas.append(tf(x - cc.x, y - cc.y, SOBE_TAMPA, rnd.choice((0.0, 90.0))))
                    cont['tampas_ruas'] += 1
        instanciador('PecasMetro_Ruas_Tampas', TAMPA, V(cc.x, cc.y, PROF), t_tampas, 9000.0)

    # tampas dentro do Distrito Industrial e dos Subníveis
    for zid in ('metro_industrial', 'metro_subnivel'):
        if zid not in zonas:
            continue
        zx, zy, tam = zonas[zid]
        lim = tam / 2 - 2600.0
        t_z, tent = [], 0
        while len(t_z) < 6 and tent < 200:
            tent += 1
            x, y = zx + rnd.uniform(-lim, lim), zy + rnd.uniform(-lim, lim)
            pts = [(x, y)] + [(x + dx, y + dy) for dx in (-60, 60) for dy in (-60, 60)]
            if livre(pts, CALC):
                t_z.append(tf(x - zx, y - zy, CALC + SOBE_TAMPA, rnd.choice((0.0, 90.0))))
        cont['tampas_zonas'] += len(t_z)
        instanciador('PecasMetro_%s_Tampas' % zid, TAMPA, V(zx, zy, PROF), t_z, 9000.0)

    # plataformas de carga com degraus técnicos no Distrito Industrial
    docas = []
    if 'metro_industrial' in zonas and GRADE8:
        zx, zy, tam = zonas['metro_industrial']
        bl = blocos['Metropole_metro_industrial']
        postes_z = [(zx + b.get_editor_property('center').x, zy + b.get_editor_property('center').y)
                    for b in bl.get_editor_property('boxes')
                    if b.get_editor_property('cylinder') and b.get_editor_property('size').x < 50]
        LX, LY, PROFE = 1000.0, 500.0, 90.0
        lim = tam / 2 - 2700.0
        cands = [(zx + i * 400.0, zy + j * 400.0) for i in range(-int(lim / 400), int(lim / 400) + 1)
                 for j in range(-int(lim / 400), int(lim / 400) + 1)]
        cands.sort(key=lambda p: (abs(math.hypot(p[0] - zx, p[1] - zy) - tam * 0.22), p[0], p[1]))
        for px, py in cands:
            if len(docas) >= 2:
                break
            # pegada: plataforma + escada + 1,5 m livres na frente e 1 m em volta
            x0, x1, y0, y1 = px - LX / 2 - 100, px + LX / 2 + 100, py - LY / 2 - PROFE - 150, py + LY / 2 + 100
            if any(not (x1 + 300 < dx0 or x0 - 300 > dx1 or y1 + 300 < dy0 or y0 - 300 > dy1) for dx0, dx1, dy0, dy1 in
                   [d['caixa'] for d in docas]):
                continue
            if any(x0 - 150 < qx < x1 + 150 and y0 - 150 < qy < y1 + 150 for qx, qy in postes_z):
                continue
            pts = [(x, y) for x in [x0 + k * 100 for k in range(int((x1 - x0) / 100) + 1)]
                   for y in [y0 + k * 100 for k in range(int((y1 - y0) / 100) + 1)]]
            if not livre(pts, CALC):
                continue
            docas.append({'centro': (px, py), 'caixa': (x0, x1, y0, y1)})
        corpo, borda = [], []
        s_esc = sobe_y(ESC, 40.0)
        for k, d in enumerate(docas):
            px, py = d['centro']
            lx, ly = px - zx, py - zy
            corpo.append(caixa(lx, ly, (CALC + DOCA_H - 1.0) / 2, LX, LY, CALC + DOCA_H - 1.0, (0.085, 0.085, 0.095), colisao=True))
            topo = CALC + DOCA_H
            a = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, V(px, py, PROF + topo), unreal.Rotator(roll=0, pitch=0, yaw=0))
            a.set_actor_label('PecasMetro_Doca%d_Piso' % (k + 1))
            a.tags = [unreal.Name(TAG), unreal.Name('EZC_metropole')]
            a.set_actor_scale3d(V(LX / 800.0, LY / 800.0, 1.0))
            a.static_mesh_component.set_editor_property('static_mesh', GRADE8)
            a.static_mesh_component.set_editor_property('override_materials', [EAL.load_asset(MI_IND)])
            a.static_mesh_component.set_collision_profile_name('NoCollision')
            # borda de aço: meio-fio técnico com o topo rente ao piso da plataforma, vão de 2 m na frente para a escada
            for nx, ny in LADOS:
                L = LX if nx == 0.0 else LY - 36.0
                dd = (LY if nx == 0.0 else LX) / 2 - 9.0
                cs, esc, _ = ao_longo((px, py), nx, ny, dd, L)
                for x, y in cs:
                    if ny < 0 and abs(x - px) < 150.0:
                        continue
                    borda.append(tf(x - zx, y - zy, topo - 15.0, yaw_para(nx, ny, S_ACO), esc))
            ey = py - LY / 2 - PROFE
            e = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, V(px, ey, PROF + CALC),
                                              unreal.Rotator(roll=0, pitch=0, yaw=0.0 if s_esc > 0 else 180.0))
            e.set_actor_label('PecasMetro_Doca%d_Degraus' % (k + 1))
            e.tags = [unreal.Name(TAG), unreal.Name('EZC_metropole')]
            e.static_mesh_component.set_editor_property('static_mesh', ESC)
            e.static_mesh_component.set_editor_property('override_materials', MATS.get(ESC.get_name(), []))
            d['centro_m'] = [round(px / 100, 1), round(py / 100, 1)]
            d['degrau_base_cm'] = [round(px), round(ey + 15)]
            d['topo_cm'] = round(PROF + topo)
        bloco('PecasMetro_Docas_Corpo', V(zx, zy, PROF), corpo)
        instanciador('PecasMetro_Docas_Borda', MF, V(zx, zy, PROF), borda)
    r['docas'] = [{k: v for k, v in d.items() if k in ('centro_m', 'degrau_base_cm', 'topo_cm')} for d in docas]
    r['contagem'] = cont
    r['zonas'] = len(zonas)


lista = []
if not desfazer and MF and CAN and TAMPA and ESC:
    aplicar()
    os.makedirs(os.path.dirname(LISTA), exist_ok=True)
    json.dump(lista, open(LISTA, 'w', encoding='utf-8'), ensure_ascii=False)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('PECAS_METROPOLE ' + json.dumps(r, ensure_ascii=False))
