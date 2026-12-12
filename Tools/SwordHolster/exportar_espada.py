"""Exporta a espada pré-processada para a Unreal (Blender 5.2, headless). NÃO decima: 100 % dos triângulos e UVs.
    blender -b Data/SwordHolster/espada_limpo.blend -P Tools/SwordHolster/exportar_espada.py -- [comprimento_cm=100]
Convenção (documentada em Docs/sistemas/DOCUMENTACAO_RIG_ARMADURA_E_ESPADA_KAEL.md):
- pivô (0,0,0) = centro da pegada trançada (meio do trecho fino entre a guarda e o pomo, medido no perfil);
- +X = da pegada para a ponta (lâmina), ±Z = gumes (largura da lâmina/guarda), ±Y = faces planas (espessura);
- unidades: 1 m do Blender = 100 cm na Unreal (FBX com escala aplicada); Z-up. Blender +X/+Z = Unreal +X/+Z.
Saída: Data/SwordHolster/espada/SM_Kael_Sword.fbx e sockets.json (Grip, GuardCenter, BladeBase, BladeTip, Pommel em cm).
O .blend de entrada não é salvo (só lido). Imprime EXPORTAR_ESPADA {json}.
"""
import json
import math
import os
import sys

import bpy
import mathutils
import numpy as np

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
SAIDA = RAIZ + 'Data/SwordHolster/espada/'
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
COMP_CM = float(args[0]) if args else 100.0

ob = next(o for o in bpy.context.scene.objects if o.type == 'MESH')
me = ob.data
N = len(me.vertices)
co = np.empty(N * 3)
me.vertices.foreach_get('co', co)
co = co.reshape(N, 3)
mw = np.array(ob.matrix_world)
w = co @ mw[:3, :3].T + mw[:3, 3]
zmin, zmax = float(w[:, 2].min()), float(w[:, 2].max())
L = zmax - zmin

# perfil: largura (X) por fatia de Z; pomo em +Z, ponta em -Z
NF = 240
bordas = np.linspace(zmin, zmax, NF + 1)
idx = np.clip(np.digitize(w[:, 2], bordas) - 1, 0, NF - 1)
larg = np.array([np.ptp(w[idx == i, 0]) if (idx == i).any() else 0.0 for i in range(NF)])
zc = (bordas[:-1] + bordas[1:]) / 2
cima = zc > zmax - L / 3
i_guarda = int(np.argmax(np.where(cima, larg, -1)))
lim_guarda = 0.5 * larg[i_guarda]
# guarda: fatias contíguas em volta do máximo com largura > metade do máximo
g0 = i_guarda
while g0 > 0 and larg[g0 - 1] > lim_guarda:
    g0 -= 1
g1 = i_guarda
while g1 < NF - 1 and larg[g1 + 1] > lim_guarda:
    g1 += 1
# pegada: acima da guarda, fatias finas (< 1,6x a mais fina) até o pomo engrossar
acima = list(range(g1 + 1, NF))
fina = min(larg[i] for i in acima[:int(len(acima) * 0.8)])
p0 = g1 + 1
while p0 < NF and larg[p0] > 1.6 * fina:
    p0 += 1
p1 = p0
while p1 + 1 < NF and larg[p1 + 1] <= 1.6 * fina:
    p1 += 1
z_pega = (bordas[p0] + bordas[p1 + 1]) / 2
sel = (w[:, 2] >= bordas[p0]) & (w[:, 2] <= bordas[p1 + 1])
cx = float((w[sel, 0].max() + w[sel, 0].min()) / 2)
cy = float((w[sel, 1].max() + w[sel, 1].min()) / 2)
esc = COMP_CM / 100.0 / L          # m do Blender por unidade do .blend

# transforma: pegada na origem, -Z (ponta) -> +X, X (largura) -> +Z; escala para o comprimento pedido
T = mathutils.Matrix.Translation((-cx, -cy, -z_pega))
Rm = mathutils.Matrix.Rotation(math.radians(-90.0), 4, 'Y')
S = mathutils.Matrix.Scale(esc, 4)
ob.data.transform(S @ Rm @ T @ ob.matrix_world)
ob.matrix_world = mathutils.Matrix.Identity(4)
me.update()


def cm(z):   # altura do .blend (eixo Z antigo) -> X na Unreal (cm), relativo à pegada
    return round((z_pega - z) * esc * 100.0, 2)


sockets = {
    'Grip': [0.0, 0.0, 0.0],
    'GuardCenter': [cm((bordas[g0] + bordas[g1 + 1]) / 2), 0.0, 0.0],
    'BladeBase': [cm(bordas[g0]), 0.0, 0.0],
    'BladeTip': [cm(zmin), 0.0, 0.0],
    'Pommel': [cm(zmax), 0.0, 0.0],
}
co2 = np.empty(N * 3)
me.vertices.foreach_get('co', co2)
co2 = co2.reshape(N, 3) * 100.0
R = {'comprimento_cm': COMP_CM, 'tris': sum(len(p.vertices) - 2 for p in me.polygons), 'vertices': N,
     'pegada_cm': [cm(bordas[p1 + 1]), cm(bordas[p0])], 'pegada_diam_cm': round(fina * esc * 100, 2),
     'guarda_larg_cm': round(larg[i_guarda] * esc * 100, 2), 'sockets_cm': sockets,
     'caixa_cm': [co2.min(0).round(2).tolist(), co2.max(0).round(2).tolist()]}

os.makedirs(SAIDA, exist_ok=True)
ob.name = 'SM_Kael_Sword'
bpy.ops.object.select_all(action='DESELECT')
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
fbx = SAIDA + 'SM_Kael_Sword.fbx'
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={'MESH'}, apply_unit_scale=True,
                         apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z', bake_space_transform=True,
                         mesh_smooth_type='FACE', use_mesh_modifiers=False, path_mode='STRIP', embed_textures=False,
                         add_leaf_bones=False, bake_anim=False)
R['fbx'] = fbx
R['fbx_mb'] = round(os.path.getsize(fbx) / 1e6, 1)
json.dump(R, open(SAIDA + 'sockets.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('EXPORTAR_ESPADA ' + json.dumps(R, ensure_ascii=False))
