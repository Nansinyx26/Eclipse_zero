"""Cristal facetado dos portais (bipirâmide hexagonal alongada, facetas irregulares, sem textura: o brilho vem do
material M_EZ_PortalCristal). Origem na base; eixo Z; 1 m de altura.
    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P Tools/Portais/gerar_cristal.py -- <saida.glb>"""
import math
import random
import sys

import bmesh
import bpy

saida = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Portais/SM_PortalCristal.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(7)
bm = bmesh.new()
n = 6
r = 0.16
base = bm.verts.new((0, 0, 0))
top = bm.verts.new((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), 1.0))
anel1, anel2 = [], []
for i in range(n):
    a = 2 * math.pi * i / n + rng.uniform(-0.08, 0.08)
    rr = r * rng.uniform(0.85, 1.1)
    anel1.append(bm.verts.new((math.cos(a) * rr * 0.8, math.sin(a) * rr * 0.8, 0.12 + rng.uniform(-0.02, 0.02))))
    anel2.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, 0.72 + rng.uniform(-0.04, 0.04))))
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((base, anel1[j], anel1[i]))
    bm.faces.new((anel1[i], anel1[j], anel2[j], anel2[i]))
    bm.faces.new((anel2[i], anel2[j], top))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('SM_PortalCristal')
bm.to_mesh(me)
for p in me.polygons:
    p.use_smooth = False
ob = bpy.data.objects.new('SM_PortalCristal', me)
bpy.context.scene.collection.objects.link(ob)
ob.data.uv_layers.new(name='UV')
mat = bpy.data.materials.new('cristal')
ob.data.materials.append(mat)
bpy.ops.export_scene.gltf(filepath=saida, export_format='GLB', use_selection=False)
print('CRISTAL', saida, len(me.vertices), len(me.polygons))
