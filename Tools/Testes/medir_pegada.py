"""Mede a pegada da espada (editor, depois de 'foto_pose_editor.py pose <anim> <fração> mao'):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/medir_pegada.py
Eixo do cabo = maior dimensão da malha da espada, passando pelo centro da caixa, em mundo. Para cada dedo, distância
(cm) de cada articulação até o eixo e a posição ao longo dele. Pegada boa: falanges 02/03 a ~1,5–3 cm do eixo,
dedos lado a lado ao longo do cabo. Imprime PEGADA {json}."""
import json
import unreal

A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
p = next(a for a in A.get_all_level_actors() if a.get_actor_label() == 'EZ_Pose')
w = next(a for a in A.get_all_level_actors() if a.get_actor_label() == 'EZ_Pose_Arma')
c = p.skeletal_mesh_component
sm = w.static_mesh_component.static_mesh
bb = sm.get_bounding_box()
ext = [bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z]
k = ext.index(max(ext))
eixo_l = [unreal.Vector(1, 0, 0), unreal.Vector(0, 1, 0), unreal.Vector(0, 0, 1)][k]
tf = w.get_actor_transform()
eixo = tf.transform_direction(eixo_l).normal()
centro = tf.transform_location((bb.min + bb.max) * 0.5)
r = {'eixo_local': 'XYZ'[k], 'comprimento_cm': round(max(ext) * tf.scale3d.x, 1), 'dedos': {}}
mao = c.get_socket_location('hand_r')
r['mao_ao_eixo_cm'] = round(((mao - centro) - eixo * (mao - centro).dot(eixo)).length(), 1)
for d in ['thumb', 'index', 'middle', 'ring', 'pinky']:
    lin = []
    for j in (1, 2, 3):
        q = c.get_socket_location('%s_0%d_r' % (d, j))
        rel = q - centro
        lin.append([round((rel - eixo * rel.dot(eixo)).length(), 1), round(rel.dot(eixo), 1)])
    r['dedos'][d] = lin
print('PEGADA ' + json.dumps(r))
