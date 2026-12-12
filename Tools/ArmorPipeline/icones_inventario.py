"""Ícones do inventário (Blender 5.2, sem interface), 2026-12-11 — pedido "inventário tem que ser inventário de um jogo de
RPG real":
    blender -b --factory-startup -P Tools/ArmorPipeline/icones_inventario.py -- [id ...]
Para cada peça: importa o FBX do pipeline (Data/ArmorPipeline/Kael/<slug>/SKM_Kael_<slug>.fbx, só leitura), apaga o
esqueleto (malha na pose de repouso), material com as texturas da própria peça (cor; metal = B e rugosidade = G do
metallic_roughness; brilho azul onde a cor é azul, como o mestre M_EZ_ArmaduraMeshy) e renderiza em 3/4 de frente,
fundo transparente, 512 px -> Data/UI/Icones/T_Icone_<id>.png. Luvas/manopla: só a mão direita (lado -X do Blender).
Nenhum arquivo de entrada é alterado. Imprime ICONES {json}.
"""
import json
import math
import os
import sys
import time

import bpy
from mathutils import Vector

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
SAI = RAIZ + 'Data/UI/Icones/'
os.makedirs(SAI, exist_ok=True)
K = RAIZ + 'Data/ArmorPipeline/Kael/'
# id -> (fbx, albedo, metallic_roughness, metade)
PECAS = {}
for slug in ('Subarmadura_Tecno', 'Fantasy_Armor', 'fantasy_pants', 'fantasy_pants_fix', 'Botas_Alta_Fenda', 'Luvas_MetaHuman',
             'Tassete_Asa_de_Corvo', 'Manto_do_Abismo_Rachado_fix', 'Elmo_Corvo_Rachado', 'Armored_Gauntlet_fix'):
    PECAS['SKM_Kael_' + slug] = (K + slug + '/SKM_Kael_' + slug + '.fbx', K + slug + '/T_Kael_' + slug + '_albedo.png',
                                 K + slug + '/T_Kael_' + slug + '_metallic_roughness.png', 'Luvas' in slug or 'Gauntlet' in slug)
E = RAIZ + 'Data/SwordHolster/espada/'
PECAS['Arma_sword'] = (E + 'SM_Kael_Sword.fbx', E + 'T_espada_cor.png', E + 'T_espada_orm.png', False)
pedidos = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
R = {'icones': {}, 'erros': {}}


def material(alb, mr):
    m = bpy.data.materials.new('icone')
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    ti = nt.nodes.new('ShaderNodeTexImage')
    ti.image = bpy.data.images.load(alb)
    nt.links.new(ti.outputs['Color'], bs.inputs['Base Color'])
    if os.path.exists(mr):
        tm = nt.nodes.new('ShaderNodeTexImage')
        tm.image = bpy.data.images.load(mr)
        tm.image.colorspace_settings.name = 'Non-Color'
        sp = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(tm.outputs['Color'], sp.inputs['Color'])
        nt.links.new(sp.outputs['Green'], bs.inputs['Roughness'])
        nt.links.new(sp.outputs['Blue'], bs.inputs['Metallic'])
    # brilho azul: (B - max(R, G)) * 6, limitado a 0..1, na cor da própria textura
    sc = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(ti.outputs['Color'], sc.inputs['Color'])
    mx = nt.nodes.new('ShaderNodeMath')
    mx.operation = 'MAXIMUM'
    nt.links.new(sc.outputs['Red'], mx.inputs[0])
    nt.links.new(sc.outputs['Green'], mx.inputs[1])
    sub = nt.nodes.new('ShaderNodeMath')
    sub.operation = 'SUBTRACT'
    nt.links.new(sc.outputs['Blue'], sub.inputs[0])
    nt.links.new(mx.outputs[0], sub.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.use_clamp = True
    mul.inputs[1].default_value = 6.0
    nt.links.new(sub.outputs[0], mul.inputs[0])
    nt.links.new(ti.outputs['Color'], bs.inputs['Emission Color'])
    em = nt.nodes.new('ShaderNodeMath')
    em.operation = 'MULTIPLY'
    em.inputs[1].default_value = 4.0
    nt.links.new(mul.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], bs.inputs['Emission Strength'])
    return m


def cena():
    sc = bpy.context.scene
    for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE', 'BLENDER_WORKBENCH'):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = 512
    sc.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.06, 0.09, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
    sc.world = w
    for nome, rot, en in (('chave', (math.radians(50), 0, math.radians(-35)), 3.5), ('recorte', (math.radians(110), 0, math.radians(150)), 5.0),
                          ('preenche', (math.radians(70), 0, math.radians(60)), 1.2)):
        l = bpy.data.objects.new(nome, bpy.data.lights.new(nome, 'SUN'))
        l.data.energy = en
        l.rotation_euler = rot
        sc.collection.objects.link(l)
    return sc


for ident, (fbx, alb, mr, metade) in PECAS.items():
    if pedidos and ident not in pedidos:
        continue
    t = time.time()
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = cena()
        bpy.ops.import_scene.fbx(filepath=fbx)
        for o in [o for o in sc.objects if o.type == 'ARMATURE']:
            for c in o.children:
                mw = c.matrix_world.copy()
                c.parent = None
                c.matrix_world = mw
                for md in [md for md in c.modifiers if md.type == 'ARMATURE']:
                    c.modifiers.remove(md)
            bpy.data.objects.remove(o, do_unlink=True)
        malhas = [o for o in sc.objects if o.type == 'MESH']
        mat = material(alb, mr)
        pts = []
        for o in malhas:
            o.data.materials.clear()
            o.data.materials.append(mat)
            if metade:   # só a mão direita (-X)
                import bmesh
                bm = bmesh.new()
                bm.from_mesh(o.data)
                mw = o.matrix_world
                fora = [v for v in bm.verts if (mw @ v.co).x > 0]
                bmesh.ops.delete(bm, geom=fora, context='VERTS')
                bm.to_mesh(o.data)
                bm.free()
            passo = max(1, len(o.data.vertices) // 20000)
            vs = o.data.vertices
            pts += [o.matrix_world @ vs[i].co for i in range(0, len(vs), passo)]
        mn = Vector([min(p[i] for p in pts) for i in range(3)])
        mx = Vector([max(p[i] for p in pts) for i in range(3)])
        c = (mn + mx) / 2
        tam = max(mx - mn)
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
        sc.collection.objects.link(cam)
        cam.data.lens = 85
        d = Vector((0.55, -1.0, 0.25)).normalized()   # 3/4 de frente (frente = -Y), um pouco de cima
        cam.location = c + d * tam * 3.1
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.camera = cam
        sc.render.filepath = SAI + 'T_Icone_%s.png' % ident
        bpy.ops.render.render(write_still=True)
        R['icones'][ident] = {'arquivo': sc.render.filepath, 'motor': sc.render.engine, 's': round(time.time() - t, 1)}
    except Exception as e:   # noqa: BLE001
        R['erros'][ident] = str(e)[:300]
    print('ICONE ' + ident, flush=True)
print('ICONES ' + json.dumps(R, ensure_ascii=False))
