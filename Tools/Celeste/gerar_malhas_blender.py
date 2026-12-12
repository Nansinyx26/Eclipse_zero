"""Eclipse Zero · Malhas do sistema orbital (Blender em linha de comando).

  "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P Tools/Celeste/gerar_malhas_blender.py
(a pasta "Blender 4.5" desta máquina não tem executável)

Gera em SourceArt/Celeste/:
  SM_EZ_Celeste_Esfera.fbx       esfera UV 128 x 64, raio 1 m (= 100 cm na Unreal), polos no Z
  SM_EZ_Celeste_EsferaAlta.fbx   esfera UV 256 x 128 (corpos grandes na tela)
  SM_EZ_Celeste_Anel.fbx         anel plano no XY, raio 0,3–1 m, U = raio (0,3..1), V = ângulo
UV equirretangular: U = longitude / 360 a partir do +X (anti-horário visto de cima), V da Blender = 0 no polo sul.
A Unreal inverte o V na importação: o topo da imagem fica no polo norte, como as texturas de gerar_texturas.py.
Cada polo é um leque de triângulos com um vértice por fatia (UV no meio da fatia), sem costura torta.
"""
import math
import os

import bpy

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAIDA = os.path.join(RAIZ, 'SourceArt', 'Celeste')


def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def esfera(nome, seg, aneis, raio=1.0):
    verts, faces, uvs = [], [], []

    def v(lat, lon):
        verts.append((raio * math.cos(lat) * math.cos(lon), raio * math.cos(lat) * math.sin(lon), raio * math.sin(lat)))
        return len(verts) - 1

    # grade (seg + 1 colunas: a última repete a primeira, com U = 1, para a costura do UV)
    grade = []
    for j in range(1, aneis):
        lat = math.pi / 2 - j * math.pi / aneis
        grade.append([v(lat, i * 2 * math.pi / seg) for i in range(seg + 1)])
    uvg = {}
    for jj, linha in enumerate(grade):
        j = jj + 1
        for i, idx in enumerate(linha):
            uvg[idx] = (i / seg, 1 - j / aneis)
    # polos: um vértice por fatia
    norte = [v(math.pi / 2, (i + 0.5) * 2 * math.pi / seg) for i in range(seg)]
    sul = [v(-math.pi / 2, (i + 0.5) * 2 * math.pi / seg) for i in range(seg)]
    for i in range(seg):
        uvg[norte[i]] = ((i + 0.5) / seg, 1.0)
        uvg[sul[i]] = ((i + 0.5) / seg, 0.0)
    # faces com normal para fora (anti-horário visto de fora)
    for i in range(seg):
        faces.append((norte[i], grade[0][i], grade[0][i + 1]))
    for jj in range(len(grade) - 1):
        a, b = grade[jj], grade[jj + 1]
        for i in range(seg):
            faces.append((a[i], b[i], b[i + 1], a[i + 1]))
    for i in range(seg):
        faces.append((sul[i], grade[-1][i + 1], grade[-1][i]))
    return criar(nome, verts, faces, uvg)


def anel(nome, seg=256, radiais=6, interno=0.3, externo=1.0):
    verts, faces, uvg = [], [], {}
    for k in range(radiais + 1):
        r = interno + (externo - interno) * k / radiais
        for i in range(seg + 1):
            a = i * 2 * math.pi / seg
            verts.append((r * math.cos(a), r * math.sin(a), 0.0))
            uvg[len(verts) - 1] = (r, i / seg)
    for k in range(radiais):
        for i in range(seg):
            a = k * (seg + 1) + i
            b = (k + 1) * (seg + 1) + i
            faces.append((a, a + 1, b + 1, b))      # normal +Z
    return criar(nome, verts, faces, uvg)


def criar(nome, verts, faces, uvg):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            uv.data[li].uv = uvg[me.loops[li].vertex_index]
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def exportar(ob, arquivo):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    caminho = os.path.join(SAIDA, arquivo)
    bpy.ops.export_scene.fbx(filepath=caminho, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
                             object_types={'MESH'}, mesh_smooth_type='FACE', use_mesh_modifiers=False, add_leaf_bones=False,
                             bake_anim=False, axis_forward='-Z', axis_up='Y')
    me = ob.data
    print('EXPORTADO %s: %d vértices, %d triângulos' % (arquivo, len(me.vertices), sum(len(p.vertices) - 2 for p in me.polygons)))


os.makedirs(SAIDA, exist_ok=True)
for fn, args, arq in ((esfera, ('SM_EZ_Celeste_Esfera', 128, 64), 'SM_EZ_Celeste_Esfera.fbx'),
                      (esfera, ('SM_EZ_Celeste_EsferaAlta', 256, 128), 'SM_EZ_Celeste_EsferaAlta.fbx'),
                      (anel, ('SM_EZ_Celeste_Anel',), 'SM_EZ_Celeste_Anel.fbx')):
    limpar()
    exportar(fn(*args), arq)
