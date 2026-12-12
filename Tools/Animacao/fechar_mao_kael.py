"""Grava o FECHAR DA MÃO DIREITA (segurando a espada) nas animações do Kael (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/fechar_mao_kael.py [teste|todas] [voltar]
Os ossos dos dedos (thumb..pinky_01..03_r, Tools/Blender/rig_dedos_corpo.py) não têm trilha nas animações: ficam na
pose de referência (mão aberta). Aqui cada animação com a espada na mão ganha trilhas dos 15 ossos da mão direita:
rotação local = referência × giro no eixo de dobra de cada falange (eixo = direção do dedo × normal da palma; a palma
é o lado do polegar), translação da referência da malha kael_rig_dedos.
Ângulos: dedos 75°/85°/55°, polegar 25°/35°/30°. 'teste' = só a guarda de combate (Idle_Kael); 'todas' = guarda,
golpes, variações de combate, locomoção armada (amostras do LocomotionBlendSpace) e o guardar v2 (fecha até o engate,
abre até 0,8 s). Backup de cada .uasset em Saved/bak_dedos/ antes da 1ª mudança; 'voltar' restaura dos backups
(feche o editor antes de copiar de volta — aqui só lista). Imprime FECHAR_MAO {json}."""
import json
import math
import os
import shutil
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
APE = unreal.AnimPoseExtensions
MALHA = '/Game/EclipseZero/Characters/Heroes/Kael/Dedos/kael_rig_dedos'
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH'
DEDOS = ['thumb', 'index', 'middle', 'ring', 'pinky']
ANG = {'thumb': (25, 35, 30)}
ANG_DEDO = (75, 85, 55)
GUARDAR = '/Game/EclipseZero/Animations/Kael/Espada/A_Kael_guardar_espada_v5'
SACAR = '/Game/EclipseZero/Animations/Kael/Espada/A_Kael_sacar_espada'
modo = sys.argv[1] if len(sys.argv) > 1 else 'teste'
r = {'animacoes': {}, 'erros': []}
mesh = EAL.load_asset(MALHA)
OPC = unreal.AnimPoseEvaluationOptions()
OPC.set_editor_property('optional_skeletal_mesh', mesh)


def arquivo(caminho):
    return RAIZ + 'Content/' + caminho.split('.')[0][len('/Game/'):] + '.uasset'


def backup(caminho):
    a = arquivo(caminho)
    d = RAIZ + 'Saved/bak_dedos/' + caminho.split('.')[0][len('/Game/'):] + '.uasset'
    if os.path.exists(a) and not os.path.exists(d):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(a, d)


def v(t):
    return unreal.Vector(t.x, t.y, t.z)


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def eixo_ang(e, ang):
    s = math.sin(ang / 2)
    return (e.x * s, e.y * s, e.z * s, math.cos(ang / 2))


# ---- eixos de dobra em espaço local (da pose de referência da malha com dedos, avaliada numa animação sem trilhas)
# referência = idle DESARMADO (sem trilhas de dedo); a guarda de combate já tem os dedos fechados
base = EAL.load_asset('/Game/EclipseZero/Animations/Retarget/Kael/MM_Idle_Kael')
pose0 = APE.get_anim_pose_at_time(base, 0.0, OPC)


def wpos(o):
    return APE.get_bone_pose(pose0, o, unreal.AnimPoseSpaces.WORLD).translation


lado = 'r'
nos = {d: wpos('%s_01_%s' % (d, lado)) for d in DEDOS}
largura = nos['index'] - nos['pinky']
dir_med = (wpos('middle_02_r') - nos['middle']).normal()
normal = largura.cross(dir_med).normal()
centro = (nos['index'] + nos['middle'] + nos['ring'] + nos['pinky']) * 0.25
if (nos['thumb'] - centro).dot(normal) < 0:      # a palma é o lado do polegar
    normal = normal * -1.0
REF, EIXOS = {}, {}
for d in DEDOS:
    for k in range(3):
        o = '%s_0%d_%s' % (d, k + 1, lado)
        w = APE.get_bone_pose(pose0, o, unreal.AnimPoseSpaces.WORLD)
        loc = APE.get_bone_pose(pose0, o, unreal.AnimPoseSpaces.LOCAL)
        prox = '%s_0%d_%s' % (d, k + 2, lado) if k < 2 else None
        dirf = ((wpos(prox) - w.translation) if prox else (w.translation - wpos('%s_0%d_%s' % (d, k, lado)))).normal()
        h = dirf.cross(normal).normal()                          # girar +θ em h leva o dedo para a palma
        hl = w.rotation.unrotate_vector(h)                       # eixo no espaço do próprio osso
        REF[o] = loc
        EIXOS[o] = (hl, math.radians((ANG.get(d) or ANG_DEDO)[k]))
r['normal_palma'] = [round(normal.x, 2), round(normal.y, 2), round(normal.z, 2)]
# ângulos por dedo calculados pela medição da pegada (Tools/Animacao/ajustar_pegada.py → Saved/pegada.json)
_pj = RAIZ + 'Saved/pegada.json'
if os.path.exists(_pj):
    _ang = json.load(open(_pj, encoding='utf-8')).get('angulos_graus', {})
    for o in list(EIXOS):
        d, j = o.split('_')[0], int(o.split('_')[1]) - 1
        if d in _ang:
            EIXOS[o] = (EIXOS[o][0], math.radians(_ang[d][j]))
    r['angulos'] = 'Saved/pegada.json'


def gravar(caminho, fechado):
    """fechado(t) → 0..1 (quanto a mão fecha no instante t)."""
    seq = EAL.load_asset(caminho)
    if not seq:
        r['erros'].append('sem anim: ' + caminho)
        return
    backup(seq.get_path_name())
    ctrl = seq.controller
    n = unreal.AnimationLibrary.get_num_keys(seq)
    dur = seq.get_play_length()
    ctrl.open_bracket(unreal.Text('Fechar mão'), False)
    for o, (hl, ang) in EIXOS.items():
        ref = REF[o]
        qr = (ref.rotation.x, ref.rotation.y, ref.rotation.z, ref.rotation.w)
        pos, rot, esc = [], [], []
        for i in range(n):
            t = dur * i / max(1, n - 1)
            q = qmul(qr, eixo_ang(hl, ang * fechado(t)))
            pos.append(ref.translation)
            rot.append(unreal.Quat(q[0], q[1], q[2], q[3]))
            esc.append(unreal.Vector(1, 1, 1))
        try:
            ctrl.add_bone_track(o, False)
        except Exception:
            try:
                ctrl.add_bone_track(o, False)
            except Exception:
                pass
        ctrl.set_bone_track_keys(o, pos, rot, esc, False)
    ctrl.close_bracket(False)
    EAL.save_loaded_asset(seq, False)
    r['animacoes'][seq.get_name()] = n


def sempre(t):
    return 1.0


def guardar(t):                      # segura até soltar (0,72 s), abre até 0,95 s (gerar_sacar_guardar.py)
    return 1.0 if t <= 0.72 else max(0.0, 1.0 - (t - 0.72) / 0.23)


def sacar(t):                        # aberta até a pega (0,36 s), fecha no cabo até 0,46 s
    return 0.0 if t <= 0.36 else min(1.0, (t - 0.36) / 0.10)


alvos = {'/Game/EclipseZero/Animations/Paragon/KwangManny/Kael/Idle_Kael': sempre}
if modo == 'espada':                 # só o sacar e o guardar
    alvos = {GUARDAR: guardar, SACAR: sacar}
if modo == 'todas':
    da = EAL.load_asset(FICHA)

    def caminho(x):
        try:
            x = x.load_synchronous() if hasattr(x, 'load_synchronous') else x
        except Exception:
            return None
        return x.get_path_name().split('.')[0] if x else None
    lista = [da.get_editor_property('combat_idle_anim'), da.get_editor_property('heavy_attack_anim'),
             da.get_editor_property('charged_attack_anim'), da.get_editor_property('dash_anim')]
    lista += list(da.get_editor_property('light_attack_anims')) + list(da.get_editor_property('combat_idle_variations'))
    lista += list(da.get_editor_property('attack_anims').values())
    bs = caminho(da.get_editor_property('locomotion_blend_space'))
    if bs:
        for s in EAL.load_asset(bs).get_editor_property('sample_data'):
            a = s.get_editor_property('animation')
            if a:
                lista.append(a)
    for x in lista:
        c = caminho(x)
        if c:
            alvos[c] = sempre
    alvos[GUARDAR] = guardar
    alvos[SACAR] = sacar
for c, f in alvos.items():
    try:
        gravar(c, f)
    except Exception as e:
        r['erros'].append('%s: %s' % (c.split('/')[-1], str(e)[:160]))
print('FECHAR_MAO ' + json.dumps(r, ensure_ascii=False))
