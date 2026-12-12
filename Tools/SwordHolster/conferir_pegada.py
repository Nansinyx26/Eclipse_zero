"""Confere no PIE onde a espada está em relação à mão (ou às costas) do Kael v2, em números, e esconde/mostra peças
que tapam a câmera nos closes (só no mundo do PIE; nada é salvo):
    python -I Tools/UnrealRemote/ez_remote.py Tools/SwordHolster/conferir_pegada.py [esconder <trecho,...> | mostrar]
Sem argumento: mede. 'esconder manto,fantasy_armor' esconde as peças do herói cujo nome da malha contém um dos trechos;
'mostrar' volta todas as EZ_* e a ArmorVisual que estavam visíveis (lembra em Saved/SwordHolster/escondidas.json).
Medidas (cm, espaço local de hand_r: -X = dedos, +Y = palma, +Z = lado do polegar/indicador):
- grip: centro da pegada (socket Grip da espada); mcp: média das articulações index/middle/ring/pinky_01;
- guarda/pomo: precisam ficar fora da mão (guarda além do indicador em +Z, pomo além do mínimo em -Z);
- lamina_x_antebraco: ângulo entre a lâmina e o antebraço (lowerarm_r -> hand_r).
Imprime EZ_PEGADA {json}.
"""
import json
import math
import os
import sys

import unreal

a = sys.argv[1:]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if not w:
    print('EZ_PEGADA ' + json.dumps({'erro': 'PIE parado'}))
    raise SystemExit
h = unreal.GameplayStatics.get_player_pawn(w, 0)
ARQ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'SwordHolster/escondidas.json'


def nome_malha(c):
    m = c.get_skinned_asset() if isinstance(c, unreal.SkinnedMeshComponent) else None
    return m.get_name() if m else ''


if a[:1] == ['esconder']:
    trechos = [t.lower() for t in (a[1] if len(a) > 1 else 'manto').split(',')]
    esc = json.load(open(ARQ)) if os.path.exists(ARQ) else []
    for c in h.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.is_visible() and any(t in nome_malha(c).lower() for t in trechos):
            c.set_visibility(False, False)
            esc.append(c.get_name())
    os.makedirs(os.path.dirname(ARQ), exist_ok=True)
    json.dump(sorted(set(esc)), open(ARQ, 'w'))
    print('EZ_PEGADA ' + json.dumps({'escondidas': esc}))
    raise SystemExit
if a[:1] == ['mostrar']:
    esc = json.load(open(ARQ)) if os.path.exists(ARQ) else []
    for c in h.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_name() in esc:
            c.set_visibility(True, False)
    if os.path.exists(ARQ):
        os.remove(ARQ)
    print('EZ_PEGADA ' + json.dumps({'mostradas': esc}))
    raise SystemExit

arma = next(c for c in h.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'WeaponVisual')
pai = arma.get_attach_parent()
sock = str(arma.get_attach_socket_name())
r = {'malha': arma.get_editor_property('static_mesh').get_name(), 'preso_em': sock, 'pai': pai.get_name(),
     'anim': h.get_current_anim_name(), 'arma_na_mao': h.is_weapon_drawn()}


def L(t, v):
    p = t.inverse_transform_location(v)
    return [round(p.x, 1), round(p.y, 1), round(p.z, 1)]


S = {n: arma.get_socket_transform(n, unreal.RelativeTransformSpace.RTS_WORLD).translation
     for n in ('Grip', 'GuardCenter', 'BladeTip', 'Pommel')}
if sock == 'Sword_Grip_R':
    mao = pai.get_socket_transform('hand_r', unreal.RelativeTransformSpace.RTS_WORLD)
    mcp = unreal.Vector(0, 0, 0)
    for o in ('index_01_r', 'middle_01_r', 'ring_01_r', 'pinky_01_r'):
        mcp = mcp + pai.get_socket_location(o) * 0.25
    r['mao'] = {k: L(mao, v) for k, v in S.items()}
    r['mao']['mcp'] = L(mao, mcp)
    for o in ('index_01_r', 'pinky_01_r', 'thumb_01_r', 'thumb_03_r', 'middle_03_r'):
        r['mao'][o] = L(mao, pai.get_socket_location(o))
    lam = (S['BladeTip'] - S['Grip']).normal()
    ant = (pai.get_socket_location('hand_r') - pai.get_socket_location('lowerarm_r')).normal()
    r['lamina_x_antebraco_graus'] = round(math.degrees(math.acos(max(-1.0, min(1.0, lam.dot(ant))))), 1)
    r['guarda_alem_indicador_cm'] = round(r['mao']['GuardCenter'][2] - r['mao']['index_01_r'][2], 1)
    r['pomo_alem_minimo_cm'] = round(r['mao']['pinky_01_r'][2] - r['mao']['Pommel'][2], 1)
else:
    t = h.get_actor_transform()
    r['ator'] = {k: L(t, v) for k, v in S.items()}
    r['ponta_altura_chao_cm'] = round(S['BladeTip'].z - (h.get_actor_location().z -
                                     h.get_component_by_class(unreal.CapsuleComponent).get_scaled_capsule_half_height()), 1)
print('EZ_PEGADA ' + json.dumps(r, ensure_ascii=False))
