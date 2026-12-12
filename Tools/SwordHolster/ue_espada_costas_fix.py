"""Espada nas costas afastada do manto e das ombreiras (brief P2, 2026-12-06).
    MSYS_NO_PATHCONV=1 python -I Tools/UnrealRemote/ez_remote.py Tools/SwordHolster/ue_espada_costas_fix.py usar|voltar|estado
Não mexe no socket Sword_Back da malha do corpo (continua (0,-27,163) cm, topo 6 graus para trás). A correção vai no
WeaponBackTransform do DA_Hero_Kael_V2, que AEZHeroCharacter::AttachWeapon aplica relativo ao socket.
Encaixe medido no Blender (Tools/SwordHolster/medir_espada_costas.py -- 4, pose de referência, 20 mil pontos da espada):
- RECUO_CM 6,7: o centro do cabo sai de y -27 para y -33,7 (6,7 cm mais para trás, longe das costas);
- INCLINA_GRAUS -4: a ponta vai um pouco para trás (o manto abre embaixo); antes a ponta vinha para a frente (+6).
Resultado esperado: folga mínima de 4 cm com o manto _fix (antes -16,1 cm, atravessando) e com a Fantasy_Armor
(ombreiras/costas, antes 1,3 cm).
- usar: backup do DA em Saved/Backups/espada_costas_2026-12-06/ e o transform anterior em transform_anterior.json.
- voltar: devolve o transform anterior.
PIE precisa estar parado. Imprime EZ_ESPADA_COSTAS {json}.
"""
import json
import math
import os
import shutil
import sys

import unreal

sys.stdout.reconfigure(encoding="utf-8")
EAL = unreal.EditorAssetLibrary
ML = unreal.MathLibrary
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
CORPO = '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh'
BK_DIR = RAIZ + 'Saved/Backups/espada_costas_2026-12-06/'
MEMO = BK_DIR + 'transform_anterior.json'
COSTAS_CM = (0.0, -27.0, 163.0)   # centro do cabo no socket atual (ue_sockets_corpo.py)
RECUO_CM = 6.7
INCLINA_GRAUS = -4.0
modo = sys.argv[1] if len(sys.argv) > 1 else 'estado'
r = {'modo': modo}

if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_ESPADA_COSTAS ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit

d = EAL.load_asset(FICHA)
corpo = EAL.load_asset(CORPO)
mod = unreal.SkeletonModifier()
mod.set_skeletal_mesh(corpo)


def V(x, y, z):
    return unreal.Vector(x, y, z)


def tf_json(t):
    p, q, s = t.translation, t.rotation.rotator(), t.scale3d
    return {'pos': [round(p.x, 3), round(p.y, 3), round(p.z, 3)],
            'rot_roll_pitch_yaw': [round(q.roll, 3), round(q.pitch, 3), round(q.yaw, 3)],
            'escala': [round(s.x, 3), round(s.y, 3), round(s.z, 3)]}


def json_tf(j):
    return unreal.Transform(V(*j['pos']), unreal.Rotator(roll=j['rot_roll_pitch_yaw'][0], pitch=j['rot_roll_pitch_yaw'][1],
                                                         yaw=j['rot_roll_pitch_yaw'][2]), V(*j['escala']))


def socket_comp():
    s = corpo.find_socket(d.get_editor_property('weapon_back_bone'))
    if not s:   # sem socket: AttachToComponent usa o osso direto
        return mod.get_bone_transform(str(d.get_editor_property('weapon_back_bone')), True), 'osso'
    local = unreal.Transform(s.get_editor_property('relative_location'), s.get_editor_property('relative_rotation'),
                             s.get_editor_property('relative_scale'))
    osso = mod.get_bone_transform(str(s.get_editor_property('bone_name')), True)
    return ML.compose_transforms(local, osso), 'socket'


def estado(tag):
    t = d.get_editor_property('weapon_back_transform')
    sc, tipo = socket_comp()
    comp = ML.compose_transforms(t, sc)
    lam = ML.transform_direction(comp, V(1, 0, 0))   # +X da espada = lâmina
    ponta = ML.transform_location(comp, V(87.71, 0, 0))
    r[tag] = {'weapon_back_bone': str(d.get_editor_property('weapon_back_bone')), 'anexo': tipo,
              'weapon_back_transform': tf_json(t),
              'cabo_comp_cm': [round(comp.translation.x, 2), round(comp.translation.y, 2), round(comp.translation.z, 2)],
              'ponta_comp_cm': [round(ponta.x, 2), round(ponta.y, 2), round(ponta.z, 2)],
              'inclina_graus': round(math.degrees(math.asin(max(-1.0, min(1.0, lam.y)))), 2)}


estado('antes')
if modo == 'usar':
    os.makedirs(BK_DIR, exist_ok=True)
    bk = BK_DIR + 'DA_Hero_Kael_V2.uasset'
    if not os.path.exists(bk):
        shutil.copy2(RAIZ + 'Content/' + FICHA[len('/Game/'):] + '.uasset', bk)
    r['backup'] = bk
    if not os.path.exists(MEMO):
        with open(MEMO, 'w', encoding='utf-8') as f:
            json.dump(r['antes']['weapon_back_transform'], f)
    b = math.radians(INCLINA_GRAUS)
    dir_lamina = V(0.0, math.sin(b), -math.cos(b))
    desejado = unreal.Transform(V(COSTAS_CM[0], COSTAS_CM[1] - RECUO_CM, COSTAS_CM[2]),
                                ML.make_rot_from_xz(dir_lamina, V(1.0, 0.0, 0.0)), V(1, 1, 1))
    sc, _ = socket_comp()
    rel = ML.make_relative_transform(desejado, sc)
    escala = d.get_editor_property('weapon_back_transform').scale3d
    d.set_editor_property('weapon_back_transform', unreal.Transform(rel.translation, rel.rotation.rotator(), escala))
    r['salvo'] = EAL.save_asset(FICHA, only_if_is_dirty=False)
elif modo == 'voltar':
    if not os.path.exists(MEMO):
        r['erro'] = 'sem transform_anterior.json'
    else:
        with open(MEMO, encoding='utf-8') as f:
            d.set_editor_property('weapon_back_transform', json_tf(json.load(f)))
        r['salvo'] = EAL.save_asset(FICHA, only_if_is_dirty=False)
estado('depois')
print('EZ_ESPADA_COSTAS ' + json.dumps(r, ensure_ascii=False))
