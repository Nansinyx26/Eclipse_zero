"""Calcula a pegada da espada do Kael (editor, PIE parado, depois de
'Tools/Testes/foto_pose_editor.py pose <Idle_Kael> 0.2 mao'):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/ajustar_pegada.py [aplicar]
Medição de 2026-11-28: o eixo do cabo passava pela base dos dedos (1–5 cm dos nós) e as falanges dobradas ficavam a
4–7 cm dele (fechavam no vazio). Aqui:
1. eixo do cabo no espaço da mão (hand_r) e a malha com dedos na pose de referência (dedos abertos);
2. para cada deslocamento da espada no plano da mão (normal da palma × largura, passos de 0,5 cm), escolhe por dedo
   os ângulos das 3 falanges (busca 1D em sequência, passos de 2,5°) para que articulação 02, 03 e a ponta fiquem a
   RAIO cm do eixo; pontua pela soma dos erros + nós longe de ~3 cm;
3. grava Saved/pegada.json (deslocamento e ângulos). 'aplicar': soma o deslocamento ao WeaponHandTransform das
   fichas (backup em Saved/bak_dedos/) — depois rodar fechar_mao_kael.py todas (lê os ângulos) e regenerar o
   guardar v2. Imprime PEGADA_AJUSTE {json}."""
import json
import math
import os
import shutil
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
APE = unreal.AnimPoseExtensions
A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MALHA = '/Game/EclipseZero/Characters/Heroes/Kael/Dedos/kael_rig_dedos'
DEDOS = ['thumb', 'index', 'middle', 'ring', 'pinky']
RAIO = 2.0                      # cabo de ~4 cm de diâmetro
r = {}

p = next(a for a in A.get_all_level_actors() if a.get_actor_label() == 'EZ_Pose')
w = next(a for a in A.get_all_level_actors() if a.get_actor_label() == 'EZ_Pose_Arma')
comp = p.skeletal_mesh_component
Th = comp.get_socket_transform('hand_r', unreal.RelativeTransformSpace.RTS_WORLD)
sm = w.static_mesh_component.static_mesh
bb = sm.get_bounding_box()
ext = [bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z]
k = ext.index(max(ext))
eixo_l = [unreal.Vector(1, 0, 0), unreal.Vector(0, 1, 0), unreal.Vector(0, 0, 1)][k]
tw = w.get_actor_transform()
eixo_w = tw.transform_direction(eixo_l).normal()
centro_w = tw.transform_location((bb.min + bb.max) * 0.5)
# eixo no espaço da mão
C0 = Th.inverse_transform_location(centro_w)
E = Th.inverse_transform_direction(eixo_w).normal()

# referência (dedos abertos) da malha com dedos: animação sem trilhas de dedo
OPC = unreal.AnimPoseEvaluationOptions()
OPC.set_editor_property('optional_skeletal_mesh', EAL.load_asset(MALHA))
pose = APE.get_anim_pose_at_time(EAL.load_asset('/Game/EclipseZero/Animations/Retarget/Kael/MM_Idle_Kael'), 0.0, OPC)
Hw = APE.get_bone_pose(pose, 'hand_r', unreal.AnimPoseSpaces.WORLD)


def local_na_mao(o):
    """transform do osso relativo à mão (pose de referência)."""
    return unreal.MathLibrary.make_relative_transform(APE.get_bone_pose(pose, o, unreal.AnimPoseSpaces.WORLD), Hw)


REF = {}
for d in DEDOS:
    for j in (1, 2, 3):
        o = '%s_0%d_r' % (d, j)
        REF[o] = APE.get_bone_pose(pose, o, unreal.AnimPoseSpaces.LOCAL)
# normal da palma e eixos de dobra (mesma regra do fechar_mao_kael.py), no espaço da mão
nos = {d: local_na_mao('%s_01_r' % d).translation for d in DEDOS}
largura = (nos['index'] - nos['pinky'])
dir_med = (local_na_mao('middle_02_r').translation - nos['middle']).normal()
N = largura.cross(dir_med).normal()
cen = (nos['index'] + nos['middle'] + nos['ring'] + nos['pinky']) * 0.25
if (nos['thumb'] - cen).dot(N) < 0:
    N = N * -1.0
Wd = largura.normal()
EIXO_DOBRA = {}
for d in DEDOS:
    for j in (1, 2, 3):
        o = '%s_0%d_r' % (d, j)
        t = local_na_mao(o)
        prox = local_na_mao('%s_0%d_r' % (d, j + 1)).translation if j < 3 else None
        ant = local_na_mao('%s_0%d_r' % (d, j - 1)).translation if j > 1 else None
        dirf = ((prox - t.translation) if prox else (t.translation - ant)).normal()
        EIXO_DOBRA[o] = t.rotation.unrotate_vector(dirf.cross(N).normal())


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def dobrado(o, ang):
    ref = REF[o]
    h = EIXO_DOBRA[o]
    s = math.sin(ang / 2)
    q = qmul((ref.rotation.x, ref.rotation.y, ref.rotation.z, ref.rotation.w), (h.x * s, h.y * s, h.z * s, math.cos(ang / 2)))
    return unreal.Transform(ref.translation, unreal.Quat(q[0], q[1], q[2], q[3]).rotator(), unreal.Vector(1, 1, 1))


def pontos(d, angs):
    """articulações 02, 03 e ponta no espaço da mão para os ângulos dados."""
    t1 = unreal.MathLibrary.compose_transforms(dobrado('%s_01_r' % d, angs[0]), unreal.Transform())
    t2 = unreal.MathLibrary.compose_transforms(dobrado('%s_02_r' % d, angs[1]), t1)
    t3 = unreal.MathLibrary.compose_transforms(dobrado('%s_03_r' % d, angs[2]), t2)
    seg = REF['%s_03_r' % d].translation                  # 02→03 no espaço do 02: a ponta segue a mesma direção
    ponta = t3.transform_location(seg * 0.85)
    return [t2.translation, t3.translation, ponta]


def dist_eixo(pt, c):
    rel = pt - c
    return (rel - E * rel.dot(E)).length()


def melhor_dedo(d, c):
    angs = [0.0, 0.0, 0.0]
    lim = math.radians(65 if d == 'thumb' else 105)
    for j in range(3):
        melhor = None
        for i in range(0, int(math.degrees(lim) / 2.5) + 1):
            a = math.radians(i * 2.5)
            tent = list(angs)
            tent[j] = a
            erro = abs(dist_eixo(pontos(d, tent)[j], c) - RAIO * (1.3 if j == 0 else 1.0))
            if melhor is None or erro < melhor[0]:
                melhor = (erro, a)
        angs[j] = melhor[1]
    pts = pontos(d, angs)
    return angs, sum(abs(dist_eixo(q, c) - RAIO) for q in pts[1:])


# ---- rotação da espada na mão: cabo deitado na palma, em diagonal de 15° com a fileira de nós (antes: 30° para fora
# do plano da palma, os dedos não conseguiam envolver). Gira em torno do ponto do cabo mais perto da palma.
E_ant = E
Ep = (E - N * E.dot(N)).normal()
Ws = Wd if Ep.dot(Wd) >= 0 else Wd * -1.0
perp = (Ep - Ws * Ep.dot(Ws))
perp = perp.normal() if perp.length() > 1e-4 else N.cross(Ws).normal()
E_alvo = (Ws * math.cos(math.radians(15)) + perp * math.sin(math.radians(15))).normal()
palma = cen + N * 2.0
rel0 = palma - C0
P = C0 + E * rel0.dot(E)                              # pivô: ponto do cabo mais perto da palma
eixo_r = E.cross(E_alvo)
ang_r = math.acos(max(-1.0, min(1.0, E.dot(E_alvo))))
if eixo_r.length() > 1e-6:
    eixo_r = eixo_r.normal()
    s_ = math.sin(ang_r / 2)
    QR = unreal.Quat(eixo_r.x * s_, eixo_r.y * s_, eixo_r.z * s_, math.cos(ang_r / 2))
else:
    QR = unreal.Quat(0, 0, 0, 1)
E = E_alvo
C0 = P
r['rotacao_graus'] = round(math.degrees(ang_r), 1)

if 'punho' in sys.argv[1:]:
    # v4: o PUNHO define o cabo. Mão fechada com ângulos anatômicos fixos; o centro da curva de cada dedo (média de nó,
    # falanges e ponta) forma o "túnel"; reta pelos 4 centros = eixo do cabo; a espada gira até essa reta e desliza até
    # o centro do CABO (geometria da malha: parte estreita entre a guarda e o pomo) ficar no meio do punho.
    PUNHO = {'index': (70, 90, 55), 'middle': (75, 95, 60), 'ring': (80, 100, 62), 'pinky': (85, 100, 65),
             'thumb': (35, 40, 30)}
    sol = {d: [math.radians(x) for x in PUNHO[d]] for d in DEDOS}
    cents = []
    for d in DEDOS[1:]:
        pts = [nos[d]] + pontos(d, sol[d])
        cents.append(sum(pts, unreal.Vector(0, 0, 0)) * (1.0 / len(pts)))
    media = sum(cents, unreal.Vector(0, 0, 0)) * 0.25
    E2 = (cents[0] - cents[-1]).normal()               # indicador → mínimo (reta pelos centros; 4 pontos quase alinhados)
    if E2.dot(E) < 0:
        E2 = E2 * -1.0
    # geometria do cabo (mesmo cálculo do modo 'fechar')
    sec = []
    for i in range(sm.get_num_sections(0)):
        sec += list(unreal.ProceduralMeshLibrary.get_section_from_static_mesh(sm, 0, i)[0])
    zs = [[v.x, v.y, v.z][k] for v in sec]
    zmin, zmax = min(zs), max(zs)
    nb = 60
    larg = [0.0] * nb
    for v in sec:
        z = [v.x, v.y, v.z][k]
        rad = math.sqrt(sum(x * x for i2, x in enumerate([v.x, v.y, v.z]) if i2 != k))
        larg[min(nb - 1, int((z - zmin) / (zmax - zmin) * nb))] = max(larg[min(nb - 1, int((z - zmin) / (zmax - zmin) * nb))], rad)
    guarda = max(range(nb), key=lambda b: larg[b])
    fim = 0 if guarda < nb / 2 else nb - 1
    b_cabo = [b for b in range(min(fim, guarda), max(fim, guarda) + 1) if abs(b - guarda) > 1]
    # o cabo de verdade = as fatias perto da guarda (o pomo fica na ponta): metade do trecho mais perto da guarda
    b_cabo = sorted(b_cabo, key=lambda b: abs(b - guarda))[:max(1, len(b_cabo) // 2)]
    zc = zmin + (sum(b_cabo) / len(b_cabo) + 0.5) / nb * (zmax - zmin)
    pl = [0.0, 0.0, 0.0]
    pl[k] = zc
    cabo_h = Th.inverse_transform_location(tw.transform_location(unreal.Vector(*pl)))
    # rotação E → E2 em torno do ponto do cabo; depois translação até o centro do punho
    eixo_r = E.cross(E2)
    ang_r = math.acos(max(-1.0, min(1.0, E.dot(E2))))
    if eixo_r.length() > 1e-6:
        eixo_r = eixo_r.normal()
        s_ = math.sin(ang_r / 2)
        QR = unreal.Quat(eixo_r.x * s_, eixo_r.y * s_, eixo_r.z * s_, math.cos(ang_r / 2))
    else:
        QR = unreal.Quat(0, 0, 0, 1)
    P = cabo_h
    t_ = media - P                                     # cabo (já girado em torno de si) vai para o centro do punho
    if 'deslizar' in sys.argv[1:]:
        # v5: só desliza no eixo atual (a inclinação já foi corrigida); os ossos de dedo do Meshy são irregulares e o
        # "túnel" do punho não é confiável para girar a espada. Centro do cabo vai para baixo dos nós dos dedos.
        QR = unreal.Quat(0, 0, 0, 1)
        s_punho = sum((nos[d] - C0).dot(E) for d in DEDOS if d != 'thumb') / 4
        t_ = E * (s_punho - (cabo_h - C0).dot(E))
        E2 = E
        ang_r = 0.0
        media = C0 + E * s_punho
    E = E2
    c = media
    dist = {d: [round(dist_eixo(q, c), 1) for q in [nos[d]] + pontos(d, sol[d])] for d in DEDOS}
    r['punho'] = {'rotacao_graus': round(math.degrees(ang_r), 1), 'translacao_cm': round(t_.length(), 1),
                  'raio_cabo_cm': round(sum(larg[b] for b in b_cabo) / len(b_cabo) * tw.scale3d.x, 1)}
    r['angulos_graus'] = {d: list(PUNHO[d]) for d in DEDOS}
    r['distancias_cm'] = dist
    json.dump(r, open(RAIZ + 'Saved/pegada.json', 'w', encoding='utf-8'), indent=1)
    if 'aplicar' in sys.argv[1:]:
        for f in ('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH', '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael'):
            arq = RAIZ + 'Content/' + f[len('/Game/'):] + '.uasset'
            bak = RAIZ + 'Saved/bak_dedos/' + os.path.basename(arq) + '.antes_punho'
            if not os.path.exists(bak):
                shutil.copy2(arq, bak)
            da = EAL.load_asset(f)
            mt = da.get_editor_property('weapon_hand_transform')
            piv = unreal.Transform(P - QR.rotate_vector(P) + t_, QR.rotator(), unreal.Vector(1, 1, 1))
            da.set_editor_property('weapon_hand_transform', unreal.MathLibrary.compose_transforms(mt, piv))
            EAL.save_loaded_asset(da, False)
        r['aplicado'] = True
    print('PEGADA_AJUSTE ' + json.dumps(r, ensure_ascii=False))
    raise SystemExit

if 'fechar' in sys.argv[1:]:
    # v3 (2026-11-28, "dedos ainda abertos / polegar errado" + mão na guarda, não no cabo):
    # 1) CABO pela geometria da espada: perfil de largura ao longo do eixo; guarda = fatia mais larga; cabo = parte
    #    estreita entre a guarda e a ponta mais próxima dela (pomo). Desliza a espada no eixo até o centro do cabo ficar
    #    sob o punho (média dos nós indicador..mínimo).
    # 2) FECHAR como mão de verdade: as 3 falanges dobram juntas (proporção dedo 90/100/65°, polegar 50/50/40°) até
    #    algum ponto encostar no cabo (raio RAIO); depois as falanges da ponta continuam sozinhas até encostar.
    sec = []
    for i in range(sm.get_num_sections(0)):
        sec += list(unreal.ProceduralMeshLibrary.get_section_from_static_mesh(sm, 0, i)[0])
    eixo_idx = k
    zs = [[v.x, v.y, v.z][eixo_idx] for v in sec]
    zmin, zmax = min(zs), max(zs)
    nb = 60
    larg = [0.0] * nb
    for v in sec:
        z = [v.x, v.y, v.z][eixo_idx]
        rad = math.sqrt(sum(x * x for i2, x in enumerate([v.x, v.y, v.z]) if i2 != eixo_idx))
        b = min(nb - 1, int((z - zmin) / (zmax - zmin) * nb))
        larg[b] = max(larg[b], rad)
    guarda = max(range(nb), key=lambda b: larg[b])
    # pomo = a ponta do eixo mais perto da guarda (a lâmina é o lado longo)
    lado_pomo = -1 if guarda < nb / 2 else 1
    fim = 0 if lado_pomo < 0 else nb - 1
    b_cabo = [b for b in (range(fim, guarda) if lado_pomo < 0 else range(guarda + 1, fim + 1))]
    # cabo = fatias estreitas entre a guarda (com 1 fatia de folga) e o pomo
    b_cabo = [b for b in b_cabo if abs(b - guarda) > 1]
    zc = zmin + (sum(b_cabo) / len(b_cabo) + 0.5) / nb * (zmax - zmin) if b_cabo else zmin
    ponto_l = [0.0, 0.0, 0.0]
    ponto_l[eixo_idx] = zc
    cabo_h = Th.inverse_transform_location(tw.transform_location(unreal.Vector(*ponto_l)))
    s_cabo = (cabo_h - C0).dot(E)
    s_punho = sum((nos[d] - C0).dot(E) for d in DEDOS if d != 'thumb') / 4
    desliza = E * (s_punho - s_cabo)
    r['perfil_cm'] = {'guarda_fatia': guarda, 'fatias_cabo': len(b_cabo), 'largura_guarda': round(larg[guarda] * tw.scale3d.x, 1),
                      'largura_cabo': round(sum(larg[b] for b in b_cabo) / max(1, len(b_cabo)) * tw.scale3d.x, 1) if b_cabo else None}
    r['desliza_no_eixo_cm'] = round(s_punho - s_cabo, 1)
    MAX = {'thumb': (50, 50, 40)}

    def fechar(c, passo=0.05):
        """fecha os 5 dedos em volta do eixo que passa por c; devolve (ângulos, penetração inicial)."""
        def colide(d, angs):
            return any(dist_eixo(q, c) < RAIO for q in pontos(d, angs))
        sol, penetra = {}, 0
        for d in DEDOS:
            if colide(d, [0.0, 0.0, 0.0]):
                penetra += 1
            mx = [math.radians(x) for x in MAX.get(d, (90, 100, 65))]
            t = 0.0
            while t < 1.0 and not colide(d, [m * (t + passo) for m in mx]):
                t += passo
            angs = [m * t for m in mx]
            for j in (1, 2):                          # pontas continuam fechando até encostar
                lim = math.radians(110 if d != 'thumb' else 60)
                while angs[j] < lim and not colide(d, [angs[i] + (math.radians(5) if i == j else 0) for i in range(3)]):
                    angs[j] += math.radians(5)
            sol[d] = angs
        return sol, penetra

    def nota(sol, penetra):
        n = penetra * 400.0
        for d in DEDOS:
            alvo = 100 if d == 'thumb' else 200
            n += abs(math.degrees(sum(sol[d])) - alvo) * (0.7 if d == 'thumb' else 1.0)
        return n
    # posição do cabo na mão: em direção à palma (N) e em direção às pontas dos dedos (dir_med)
    melhor_c = None
    for a_ in [x * 0.5 for x in range(-4, 7)]:
        for f_ in [x * 0.5 for x in range(-2, 9)]:
            cc = C0 + N * a_ + dir_med * f_
            s_, p_ = fechar(cc, 0.1)
            n_ = nota(s_, p_)
            if melhor_c is None or n_ < melhor_c[0]:
                melhor_c = (n_, a_, f_)
    _, a_, f_ = melhor_c
    desloca_perp = N * a_ + dir_med * f_
    c = C0 + desloca_perp
    sol, _pen = fechar(c)
    r['cabo_na_mao_cm'] = {'para_palma': a_, 'para_dedos': f_, 'atravessa_no_inicio': _pen}
    desliza = desliza + desloca_perp
    dist = {d: [round(dist_eixo(q, c), 1) for q in pontos(d, sol[d])] for d in DEDOS}
    r['angulos_graus'] = {d: [round(math.degrees(x), 1) for x in sol[d]] for d in DEDOS}
    r['dobra_total_graus'] = {d: round(math.degrees(sum(sol[d])), 0) for d in DEDOS}
    r['distancias_cm'] = dist
    json.dump(r, open(RAIZ + 'Saved/pegada.json', 'w', encoding='utf-8'), indent=1)
    if 'aplicar' in sys.argv[1:]:
        for f in ('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH', '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael'):
            arq = RAIZ + 'Content/' + f[len('/Game/'):] + '.uasset'
            bak = RAIZ + 'Saved/bak_dedos/' + os.path.basename(arq) + '.antes_cabo'
            if not os.path.exists(bak):
                shutil.copy2(arq, bak)
            da = EAL.load_asset(f)
            mt = da.get_editor_property('weapon_hand_transform')
            mt.translation = mt.translation + desliza
            da.set_editor_property('weapon_hand_transform', mt)
            EAL.save_loaded_asset(da, False)
        r['aplicado'] = True
    print('PEGADA_AJUSTE ' + json.dumps(r, ensure_ascii=False))
    raise SystemExit

if 'dedos' in sys.argv[1:]:
    # só os dedos, com o encaixe já aplicado: busca completa (passos de 7,5°) que prefere dobra distribuída e natural
    # (as 3 falanges dobrando, sem garra) mantendo falange 03 e ponta encostadas no cabo
    c = C0
    sol, dist = {}, {}
    for d in DEDOS:
        lim = 60 if d == 'thumb' else 100
        passos = [math.radians(x) for x in range(0, lim + 1, 7)]
        melhor_d = None
        for a1 in passos:
            for a2 in passos:
                for a3 in passos:
                    pts = pontos(d, [a1, a2, a3])
                    e = sum((dist_eixo(q, c) - RAIO) ** 2 for q in pts)
                    med = (a1 + a2 + a3) / 3
                    e += 2.0 * sum((x - med) ** 2 for x in (a1, a2, a3))          # distribuída
                    e += sum(3.0 for x in (a1, a2, a3) if x < math.radians(12) and d != 'thumb')   # sem falange reta
                    if melhor_d is None or e < melhor_d[0]:
                        melhor_d = (e, [a1, a2, a3])
        sol[d] = melhor_d[1]
        dist[d] = [round(dist_eixo(q, c), 1) for q in pontos(d, sol[d])]
    r['rotacao_restante_graus'] = r.get('rotacao_graus')
    r['angulos_graus'] = {d: [round(math.degrees(x), 1) for x in sol[d]] for d in DEDOS}
    r['distancias_cm'] = dist
    r['nos_cm'] = {d: round(dist_eixo(nos[d], c), 1) for d in DEDOS}
    json.dump(r, open(RAIZ + 'Saved/pegada.json', 'w', encoding='utf-8'), indent=1)
    print('PEGADA_AJUSTE ' + json.dumps(r, ensure_ascii=False))
    raise SystemExit

melhor = None
for a in [x * 0.5 for x in range(-2, 11)]:          # ao longo da normal da palma (cm)
    for b in [x * 0.5 for x in range(-4, 5)]:       # ao longo da largura (cm)
        c = C0 + N * a + Wd * b
        tot, sol = 0.0, {}
        for d in DEDOS:
            angs, erro = melhor_dedo(d, c)
            sol[d] = angs
            tot += erro * (0.5 if d == 'thumb' else 1.0)
        nos_err = sum(abs(dist_eixo(nos[d], c) - 3.2) for d in DEDOS if d != 'thumb')
        tot += nos_err * 0.7
        if melhor is None or tot < melhor[0]:
            melhor = (tot, a, b, sol)
tot, a, b, sol = melhor
desloc = N * a + Wd * b                               # mover o eixo do cabo = mover a espada na mão
r['deslocamento_cm'] = {'palma': a, 'largura': b, 'vetor_mao': [round(desloc.x, 2), round(desloc.y, 2), round(desloc.z, 2)]}
r['angulos_graus'] = {d: [round(math.degrees(x), 1) for x in sol[d]] for d in DEDOS}
c = C0 + desloc
r['distancias_cm'] = {d: [round(dist_eixo(q, c), 1) for q in pontos(d, sol[d])] for d in DEDOS}
r['nos_cm'] = {d: round(dist_eixo(nos[d], c), 1) for d in DEDOS}
r['erro_total'] = round(tot, 2)
json.dump(r, open(RAIZ + 'Saved/pegada.json', 'w', encoding='utf-8'), indent=1)

if 'aplicar' in sys.argv[1:]:
    for f in ('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH', '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael'):
        arq = RAIZ + 'Content/' + f[len('/Game/'):] + '.uasset'
        bak = RAIZ + 'Saved/bak_dedos/' + os.path.basename(arq) + '.antes_pegada'
        if not os.path.exists(bak):
            os.makedirs(os.path.dirname(bak), exist_ok=True)
            shutil.copy2(arq, bak)
        da = EAL.load_asset(f)
        mt = da.get_editor_property('weapon_hand_transform')
        # no espaço da mão: x' = R(x − P) + P + desloc  →  compõe depois do encaixe atual
        piv = unreal.Transform(P - QR.rotate_vector(P) + desloc, QR.rotator(), unreal.Vector(1, 1, 1))
        novo = unreal.MathLibrary.compose_transforms(mt, piv)
        da.set_editor_property('weapon_hand_transform', novo)
        r.setdefault('encaixe_novo', str(novo))
        EAL.save_loaded_asset(da, False)
    r['aplicado'] = True
print('PEGADA_AJUSTE ' + json.dumps(r, ensure_ascii=False))
