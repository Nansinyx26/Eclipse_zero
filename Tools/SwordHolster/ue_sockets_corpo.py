"""Sockets da espada no corpo do Kael v2 (só na malha SKM_MHC_Kael_Veyron_Corpo_BodyMesh; o esqueleto
metahuman_base_skel é compartilhado e NÃO recebe sockets). Roda no editor, PIE parado:
    python -I Tools/UnrealRemote/ez_remote.py Tools/SwordHolster/ue_sockets_corpo.py [medir]
Calcula pela pose de referência da PRÓPRIA malha (unreal.SkeletonModifier; o get_reference_pose do esqueleto tem as
proporções genéricas do MetaHuman, não as do Kael). Convenção da espada (exportar_espada.py): Grip = pivô, +X = lâmina,
±Z = gumes, ±Y = faces planas.
- Sword_Grip_R (hand_r): pegada de força. Centro = média das 4 articulações metacarpo-falange (index/middle/ring/pinky_01)
  deslocada para a palma (+Y local da mão) PALMA_CM e para o punho RECUO_CM. Cabo inclinado OBLIQUO_GRAUS (lado do mínimo
  mais perto do punho); lâmina sai pelo lado do polegar; gume (+Z) para os nós dos dedos; face plana alinhada com o antebraço.
- Sword_Back (spine_05): PROVISÓRIO até o coldre (que terá o socket Sword_Sheath). Espada vertical no meio das costas,
  centro do cabo em COSTAS_CM (espaço do componente: +Y frente, -Y costas, Z altura), topo inclinado INCLINA_GRAUS para trás
  acompanhando as costas; ponta para baixo. Medidas de costas/elmo: Tools/SwordHolster/medir_costas.py.
Backup do .uasset em Saved/SwordHolster/backup/ (uma vez). 'medir' só imprime, não grava. Imprime EZ_SOCKETS {json}.
"""
import json
import math
import os
import shutil
import sys

import unreal

CORPO = '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh'
PALMA_CM = 2.6        # raio do cabo (1,6) + tecido da palma na prega dos dedos (~1,0)
RECUO_CM = 0.8        # o cabo assenta na prega da palma, um pouco antes das articulações
OBLIQUO_GRAUS = 20.0  # pegada de força: cabo atravessa a palma na diagonal
COSTAS_CM = (0.0, -27.0, 163.0)
INCLINA_GRAUS = 6.0
SO_MEDIR = 'medir' in sys.argv[1:]
EAL = unreal.EditorAssetLibrary
ML = unreal.MathLibrary
r = {}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_SOCKETS ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit
corpo = EAL.load_asset(CORPO)
mod = unreal.SkeletonModifier()
mod.set_skeletal_mesh(corpo)


def G(osso):
    return mod.get_bone_transform(osso, True)      # pose de referência da malha, espaço do componente


def V(x, y, z):
    return unreal.Vector(x, y, z)


def lista(v):
    return [round(v.x, 2), round(v.y, 2), round(v.z, 2)]


# ---- Sword_Grip_R no espaço local de hand_r ----
mao = G('hand_r')
loc = {o: mao.inverse_transform_location(G(o + '_r').translation) for o in ('index_01', 'middle_01', 'ring_01', 'pinky_01')}
c = V(0, 0, 0)
for v in loc.values():
    c = c + v * 0.25
r['mcp_local'] = {k: lista(v) for k, v in loc.items()}
# eixos da mão (medidos): -X = dedos, +Y = palma, +Z = lado do polegar/indicador
a = math.radians(OBLIQUO_GRAUS)
eixo_lamina = V(-math.sin(a), 0.0, math.cos(a))           # do mínimo para o indicador, inclinado para os dedos
gume = V(-math.cos(a), 0.0, -math.sin(a))                 # para os nós dos dedos, perpendicular à lâmina
pos_mao = V(c.x + RECUO_CM, c.y + PALMA_CM, c.z)
rot_mao = ML.make_rot_from_xz(eixo_lamina, gume)
r['Sword_Grip_R'] = {'osso': 'hand_r', 'pos': lista(pos_mao), 'rot': [round(rot_mao.roll, 2), round(rot_mao.pitch, 2), round(rot_mao.yaw, 2)]}

# ---- Sword_Back no espaço local de spine_05 ----
b = math.radians(INCLINA_GRAUS)
dir_lamina = V(0.0, math.sin(b), -math.cos(b))           # para baixo, chegando perto das costas embaixo
gume_c = V(1.0, 0.0, 0.0)                                # gumes para os lados
t_comp = unreal.Transform(V(*COSTAS_CM), ML.make_rot_from_xz(dir_lamina, gume_c), V(1, 1, 1))
t_local = ML.make_relative_transform(t_comp, G('spine_05'))
rot_c = t_local.rotation.rotator()
r['Sword_Back'] = {'osso': 'spine_05', 'pos': lista(t_local.translation),
                   'rot': [round(rot_c.roll, 2), round(rot_c.pitch, 2), round(rot_c.yaw, 2)],
                   'comp_cm': list(COSTAS_CM), 'ponta_comp_cm': lista(V(*COSTAS_CM) + dir_lamina * 87.71)}

if not SO_MEDIR:
    arq = unreal.Paths.convert_relative_path_to_full(unreal.SystemLibrary.get_project_content_directory()) + \
        CORPO.replace('/Game/', '') + '.uasset'
    bak = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'SwordHolster/backup/'
    os.makedirs(bak, exist_ok=True)
    if not os.path.exists(bak + os.path.basename(arq)):
        shutil.copy2(arq, bak + os.path.basename(arq))
    r['backup'] = bak + os.path.basename(arq)
    for nome, d in (('Sword_Grip_R', r['Sword_Grip_R']), ('Sword_Back', r['Sword_Back'])):
        s = corpo.find_socket(nome)
        if not s:   # SocketName é só leitura no Python: cria, adiciona e renomeia (SkeletalMesh.rename_socket)
            s = unreal.SkeletalMeshSocket(corpo)
            corpo.add_socket(s, False)
            corpo.rename_socket(s.get_editor_property('socket_name'), nome)
            s = corpo.find_socket(nome)
        # BoneName e o transform também são só leitura como propriedade: usar as funções do socket
        s.set_socket_parent(corpo, d['osso'])
        s.set_socket_local_transform(unreal.Transform(V(*d['pos']), unreal.Rotator(roll=d['rot'][0], pitch=d['rot'][1],
                                                                                  yaw=d['rot'][2]), V(1, 1, 1)))
    EAL.save_loaded_asset(corpo, False)
    r['gravado'] = [n for n in ('Sword_Grip_R', 'Sword_Back') if corpo.find_socket(n)]
    r['sockets_no_esqueleto'] = False
print('EZ_SOCKETS ' + json.dumps(r, ensure_ascii=False))
