"""Veste uma armadura original (GLB do Meshy, já riggado por rig_heroi.py) no corpo de um MetaHuman (Blender sem janela).

Uso:
  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P Tools/Blender/vestir_metahuman.py -- \
      <corpo_metahuman.fbx> <armadura_rig.glb> <saida.fbx> [--foto <png>] [--cortar head]

Passos (o GLB original não é tocado; a saída é um FBX novo):
1. Importa o corpo do MetaHuman (FBX exportado da Unreal por Tools/MetaHuman/mh_exportar_corpo.py) e a armadura riggada.
2. Gira a armadura para a frente do MetaHuman (pés: foot -> ball) e escala pela altura.
3. Posa o esqueleto da armadura sobre as juntas do MetaHuman (cada osso aponta da junta à junta seguinte do MetaHuman,
   com o comprimento dela) e aplica: a armadura passa a ter as proporções e a pose A do corpo do MetaHuman.
4. Corta a cabeça da armadura (vértices com peso de 'head' >= 0,5): o rosto e o cabelo são os do MetaHuman.
5. Troca os pesos pelos do corpo do MetaHuman (Data Transfer, face mais próxima interpolada) e prende ao esqueleto dele.
6. Exporta FBX (esqueleto do MetaHuman + armadura, texturas embutidas) para importar com metahuman_base_skel.
Imprime VESTIR_RESULTADO {json}.
"""
import json
import math
import sys

import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--') + 1:]
CORPO_FBX, ARMADURA_GLB, SAIDA = args[0], args[1], args[2]
FOTO = args[args.index('--foto') + 1] if '--foto' in args else None
CORTAR = args[args.index('--cortar') + 1].split(',') if '--cortar' in args else ['head']
R = {'entrada': ARMADURA_GLB}

bpy.ops.wm.read_factory_settings(use_empty=True)

# ---- 1. Corpo do MetaHuman --------------------------------------------------------------------------
bpy.ops.import_scene.fbx(filepath=CORPO_FBX, automatic_bone_orientation=False, ignore_leaf_bones=False)
mh_arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
mh_corpo = next(o for o in bpy.context.scene.objects if o.type == 'MESH')
mh_arm.name, mh_corpo.name = 'MH_Esqueleto', 'MH_Corpo'
bpy.context.view_layer.update()


def junta_mh(nome):
    return mh_arm.matrix_world @ mh_arm.data.bones[nome].head_local


def ponta_mh(nome):
    return mh_arm.matrix_world @ mh_arm.data.bones[nome].tail_local


# o corpo do MetaHuman não tem a cabeça (ela é a malha do rosto): altura = junta da cabeça + ~18 cm até o topo do crânio
pe = min((mh_corpo.matrix_world @ v.co).z for v in mh_corpo.data.vertices)
altura_mh = junta_mh('head').z + 0.18 - pe
frente_mh = (junta_mh('ball_l') - junta_mh('foot_l'))
frente_mh.z = 0
frente_mh.normalize()
R['altura_mh_m'] = round(altura_mh, 3)

# ---- 2. Armadura riggada ----------------------------------------------------------------------------
antes = set(bpy.context.scene.objects)
bpy.ops.import_scene.gltf(filepath=ARMADURA_GLB)
novos = [o for o in bpy.context.scene.objects if o not in antes]
ar_arm = next(o for o in novos if o.type == 'ARMATURE')
ar_malha = next(o for o in novos if o.type == 'MESH')
ar_arm.name, ar_malha.name = 'Armadura_Esqueleto', 'Armadura'
bpy.context.view_layer.update()


def junta_ar(nome):
    return ar_arm.matrix_world @ ar_arm.data.bones[nome].head_local


frente_ar = junta_ar('ball_l') - junta_ar('foot_l')
frente_ar.z = 0
frente_ar.normalize()
giro = math.atan2(frente_mh.y, frente_mh.x) - math.atan2(frente_ar.y, frente_ar.x)
zs = [(ar_malha.matrix_world @ v.co).z for v in ar_malha.data.vertices]
altura_ar = max(zs) - min(zs)
escala = altura_mh / altura_ar
ar_arm.matrix_world = Matrix.Rotation(giro, 4, 'Z') @ Matrix.Scale(escala, 4) @ ar_arm.matrix_world
bpy.context.view_layer.update()
desloc = junta_mh('pelvis') - junta_ar('pelvis')
desloc.z = 0
ar_arm.matrix_world = Matrix.Translation(desloc) @ ar_arm.matrix_world
bpy.context.view_layer.update()
R['giro_graus'] = round(math.degrees(giro), 1)
R['escala'] = round(escala, 4)

# ---- 3. Pose da armadura sobre as juntas do MetaHuman -----------------------------------------------
# osso da armadura -> (junta do MetaHuman onde começa, junta onde termina)
MAPA = {
    'pelvis': ('pelvis', 'spine_01'), 'spine_01': ('spine_01', 'spine_03'), 'spine_02': ('spine_03', 'spine_04'),
    'spine_03': ('spine_04', 'neck_01'), 'neck_01': ('neck_01', 'head'), 'head': ('head', None),
}
for s in ('l', 'r'):
    MAPA.update({
        'clavicle_' + s: ('clavicle_' + s, 'upperarm_' + s), 'upperarm_' + s: ('upperarm_' + s, 'lowerarm_' + s),
        'lowerarm_' + s: ('lowerarm_' + s, 'hand_' + s), 'hand_' + s: ('hand_' + s, 'middle_01_' + s),
        'thigh_' + s: ('thigh_' + s, 'calf_' + s), 'calf_' + s: ('calf_' + s, 'foot_' + s),
        'foot_' + s: ('foot_' + s, 'ball_' + s), 'ball_' + s: ('ball_' + s, None),
    })
inv = ar_arm.matrix_world.inverted()

# Pernas: no rig automático o osso não fica no centro da geometria da perna (o casaco engana as medidas).
# Mede o centro dos vértices de cada osso da perna e compensa o desvio lateral (xy) no alvo, para a perna da
# armadura cair em volta da perna do MetaHuman.
PERNA = [p + s for s in ('_l', '_r') for p in ('thigh', 'calf', 'foot')]
nomes_g = {g.index: g.name for g in ar_malha.vertex_groups}
somas = {n: [Vector((0, 0, 0)), 0] for n in PERNA}
mwm = ar_malha.matrix_world
for v in ar_malha.data.vertices:
    if not v.groups:
        continue
    g = max(v.groups, key=lambda x: x.weight)
    n = nomes_g.get(g.group)
    if n in somas and g.weight > 0.6:
        somas[n][0] += mwm @ v.co
        somas[n][1] += 1
desvio = {}
for n, (soma, cont) in somas.items():
    if cont < 50:
        continue
    c = soma / cont
    h0, t0 = ar_arm.matrix_world @ ar_arm.data.bones[n].head_local, ar_arm.matrix_world @ ar_arm.data.bones[n].tail_local
    eixo = (t0 - h0).normalized()
    perto = h0 + eixo * (c - h0).dot(eixo)
    d = c - perto
    d.z = 0
    desvio[n] = d
for s in ('_l', '_r'):                          # bola do pé acompanha o pé
    if 'foot' + s in desvio:
        desvio['ball' + s] = desvio['foot' + s]
R['desvio_pernas_cm'] = {n: round(d.length * 100, 1) for n, d in desvio.items()}

for b in ar_arm.data.bones:
    b.inherit_scale = 'NONE'
bpy.context.view_layer.objects.active = ar_arm
bpy.ops.object.mode_set(mode='POSE')
ordem = []


def visitar(b):
    ordem.append(b.name)
    for c in b.children:
        visitar(c)


for b in ar_arm.data.bones:
    if b.parent is None:
        visitar(b)
posados = 0
for nome in ordem:
    if nome not in MAPA:
        continue
    j0, j1 = MAPA[nome]
    off = desvio.get(nome, Vector((0, 0, 0)))
    h = inv @ (junta_mh(j0) - off)
    t = inv @ ((junta_mh(j1) if j1 else ponta_mh(j0)) - off)
    osso = ar_arm.data.bones[nome]
    rest = osso.matrix_local
    d = t - h
    eixo_y = (rest.to_3x3() @ Vector((0, 1, 0))).normalized()
    q = eixo_y.rotation_difference(d.normalized())
    rot = q.to_matrix() @ rest.to_3x3().normalized()
    s = d.length / osso.length if osso.length > 1e-6 else 1.0
    pb = ar_arm.pose.bones[nome]
    pb.matrix = Matrix.Translation(h) @ rot.to_4x4() @ Matrix.Diagonal((1.0, s, 1.0, 1.0))
    bpy.context.view_layer.update()
    posados += 1
bpy.ops.object.mode_set(mode='OBJECT')
R['ossos_posados'] = posados

# aplica a pose na malha e solta do esqueleto da armadura
bpy.ops.object.select_all(action='DESELECT')
ar_malha.select_set(True)
bpy.context.view_layer.objects.active = ar_malha
mod = next(m for m in ar_malha.modifiers if m.type == 'ARMATURE')
bpy.ops.object.modifier_apply(modifier=mod.name)
mw = ar_malha.matrix_world.copy()
ar_malha.parent = None
ar_malha.matrix_world = mw
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.data.objects.remove(ar_arm, do_unlink=True)

# ---- 4. Corta a cabeça da armadura ------------------------------------------------------------------
cortados = 0
grupos = {g.name: g.index for g in ar_malha.vertex_groups}
alvo = [grupos[c] for c in CORTAR if c in grupos]
if alvo:
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    for v in ar_malha.data.vertices:
        if sum(g.weight for g in v.groups if g.group in alvo) >= 0.5:
            v.select = True
            cortados += 1
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.delete(type='VERT')
    bpy.ops.object.mode_set(mode='OBJECT')
R['vertices_cortados'] = cortados

# ---- 5. Pesos do MetaHuman --------------------------------------------------------------------------
ar_malha.vertex_groups.clear()
dt = ar_malha.modifiers.new('Pesos_MetaHuman', 'DATA_TRANSFER')
dt.object = mh_corpo
dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}
dt.vert_mapping = 'POLYINTERP_NEAREST'
dt.layers_vgroup_select_src = 'ALL'
dt.layers_vgroup_select_dst = 'NAME'
bpy.context.view_layer.objects.active = ar_malha
bpy.ops.object.datalayout_transfer(modifier=dt.name)
bpy.ops.object.modifier_apply(modifier=dt.name)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=8)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
sem_peso = sum(1 for v in ar_malha.data.vertices if not v.groups)
R['grupos'] = len(ar_malha.vertex_groups)
R['vertices'] = len(ar_malha.data.vertices)
R['vertices_sem_peso'] = sem_peso

mw = ar_malha.matrix_world.copy()
ar_malha.parent = mh_arm
ar_malha.matrix_world = mw
arm_mod = ar_malha.modifiers.new('Armature', 'ARMATURE')
arm_mod.object = mh_arm

# ---- foto de conferência (frente) -------------------------------------------------------------------
if FOTO:
    cena = bpy.context.scene
    cena.render.engine = 'BLENDER_WORKBENCH'
    cena.render.resolution_x, cena.render.resolution_y = 900, 1300
    cena.display.shading.light = 'STUDIO'
    cena.display.shading.color_type = 'TEXTURE'
    cam_d = bpy.data.cameras.new('cam')
    cam_d.type = 'ORTHO'
    cam_d.ortho_scale = altura_mh * 1.15
    cam = bpy.data.objects.new('cam', cam_d)
    cena.collection.objects.link(cam)
    centro = Vector((junta_mh('pelvis').x, junta_mh('pelvis').y, altura_mh / 2))
    cam.location = centro + frente_mh * 4.0
    cam.rotation_euler = (-frente_mh).to_track_quat('-Z', 'Y').to_euler()
    cena.camera = cam
    cena.render.filepath = FOTO
    bpy.ops.render.render(write_still=True)
    R['foto'] = FOTO

# ---- 6. Exporta -------------------------------------------------------------------------------------
bpy.ops.object.select_all(action='DESELECT')
mh_arm.select_set(True)
ar_malha.select_set(True)
bpy.data.objects.remove(mh_corpo, do_unlink=True)
# A Unreal descarta o nó-raiz do esqueleto só quando ele se chama "Armature"; com outro nome ele vira um osso extra
# acima de "root" e a malha não se prende aos ossos do metahuman_base_skel (BUGS_E_SOLUCOES).
mh_arm.name = 'Armature'
mh_arm.data.name = 'Armature'
bpy.ops.export_scene.fbx(filepath=SAIDA, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                         bake_anim=False, path_mode='COPY', embed_textures=True, mesh_smooth_type='FACE',
                         use_armature_deform_only=False)
R['saida'] = SAIDA
print('VESTIR_RESULTADO ' + json.dumps(R, ensure_ascii=False))
