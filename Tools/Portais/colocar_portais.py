"""Monta e coloca os PORTAIS (AEZPortal) das cidades seguras (editor, PIE parado; abre o mapa se preciso):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Portais/colocar_portais.py demo     (2 portais na L_Demo_Pisos)
    python -I Tools/UnrealRemote/ez_remote.py Tools/Portais/colocar_portais.py mundo    (5 cidades no L_Eclipse_Mundo)
    python -I Tools/UnrealRemote/ez_remote.py Tools/Portais/colocar_portais.py mundo desfazer
Estrutura: arco do ORIGINAL (arco_braseiros nas cidades medievais, arco_neon na Metrópole), ampliado; superfície
dimensional no vão (M_EZ_PortalSuperficie), anel de runas no chão (M_EZ_PortalRunas), cristais (SM_PortalCristal,
Tools/Portais/gerar_cristal.py), partículas suspensas e luz. Aurora: maior, mais cristais e cristais dourados.
Lugar: perto do alvo de cada zona, onde traços de cima acham chão plano e livre para o arco e a chegada (busca em anéis).
Os portais ficam SEMPRE CARREGADOS no World Partition (a viagem precisa achar o destino). Tag EZ_Portais.
Zonas e nomes do original (Docs/sistemas/CIDADES_SEGURAS.md; decisão do usuário: Metrópole só na Praça Central).
Imprime PORTAIS {json}."""
import json
import math
import os
import random
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/'
EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SL = unreal.SystemLibrary
V = unreal.Vector
VFX = '/Game/EclipseZero/VFX/Portais/'
TAG = 'EZ_Portais'
args = sys.argv[1:]
modo = args[0] if args else 'demo'
desfazer = 'desfazer' in args
MAPA = '/Game/EclipseZero/Maps/L_Demo_Pisos' if modo == 'demo' else '/Game/EclipseZero/Maps/L_Eclipse_Mundo'
r = {'erros': [], 'modo': modo, 'portais': {}}

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0] != MAPA:
    unreal.EditorLoadingAndSavingUtils.load_map(MAPA)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if modo != 'demo':
    guids = [d.get_editor_property('guid') for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
             if str(d.get_editor_property('label')).startswith(('aurora', 'velmora_', 'Metropole_', 'metro_', 'Portal_', 'Piso_Aurora', 'Piso_Metro'))]
    unreal.WorldPartitionBlueprintLibrary.load_actors(guids)
n_rem = 0
for a in ATORES.get_all_level_actors():
    if TAG in [str(t) for t in a.tags]:
        ATORES.destroy_actor(a)
        n_rem += 1
r['removidos'] = n_rem


def importar(glb, pasta, final):
    if not EAL.does_asset_exist(final) and os.path.exists(glb):
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', glb)
        t.set_editor_property('destination_path', pasta)
        t.set_editor_property('automated', True)
        t.set_editor_property('replace_existing', True)
        t.set_editor_property('save', True)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        for p in EAL.list_assets(pasta, recursive=True):
            if isinstance(EAL.load_asset(p), unreal.StaticMesh):
                EAL.rename_asset(p, final)
                break
    return EAL.load_asset(final) if EAL.does_asset_exist(final) else None


ARCO_MED = importar(ORIGEM + 'assets/models/estruturas/arco_braseiros.glb', '/Game/EclipseZero/Buildings/Estruturas/arco_braseiros',
                    '/Game/EclipseZero/Buildings/Estruturas/arco_braseiros/SM_arco_braseiros')
ARCO_NEON = importar(ORIGEM + 'assets/models/estruturas/arco_neon.glb', '/Game/EclipseZero/Buildings/Estruturas/arco_neon',
                     '/Game/EclipseZero/Buildings/Estruturas/arco_neon/SM_arco_neon')
CRISTAL = importar(RAIZ + 'Data/Portais/SM_PortalCristal.glb', VFX + 'Cristal', VFX + 'Cristal/SM_PortalCristal')
PLANO = EAL.load_asset('/Engine/BasicShapes/Plane')
ESFERA = EAL.load_asset('/Engine/BasicShapes/Sphere')
M = {n: EAL.load_asset(VFX + n) for n in ('M_EZ_PortalSuperficie', 'M_EZ_PortalRunas', 'M_EZ_PortalCristal', 'M_EZ_PortalParticula',
                                          'MI_EZ_PortalCristal_Aurora', 'MI_EZ_PortalSuperficie_Neon')}
for k, v in {'arco_braseiros': ARCO_MED, 'arco_neon': ARCO_NEON, 'cristal': CRISTAL}.items():
    if not v:
        r['erros'].append('malha não importada: ' + k)
if CRISTAL:
    ns = CRISTAL.get_editor_property('nanite_settings')
    ns.set_editor_property('enabled', False)
    CRISTAL.set_editor_property('nanite_settings', ns)
    unreal.EditorStaticMeshLibrary.remove_collisions(CRISTAL)
    EAL.save_loaded_asset(CRISTAL, False)

# vão do arco (fração do vão total e da altura), medido nas fotos da demo
VAO = {'arco_braseiros': dict(larg=0.46, alt=0.74, centro=0.41), 'arco_neon': dict(larg=0.6, alt=0.64, centro=0.35)}


def chao(x, y, z0, z1):
    hit = SL.line_trace_single(w, V(x, y, z0), V(x, y, z1), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                               unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return None
    t = hit.to_tuple()
    return t[4].z if t[0] else None


def achar_lugar(alvo, olhar, larg, prof, frente, z0, z1, busca=4000.0, passo=200.0, tol=30.0):
    """Ponto (x, y, z) e yaw: perto do alvo, chão plano e livre num retângulo larg × (prof + frente) virado para 'olhar'."""
    cands = [(0.0, 0.0)]
    rr = passo
    while rr <= busca:
        n = max(8, int(2 * math.pi * rr / passo))
        cands += [(math.cos(2 * math.pi * k / n) * rr, math.sin(2 * math.pi * k / n) * rr) for k in range(n)]
        rr += passo
    for dx, dy in cands:
        x, y = alvo[0] + dx, alvo[1] + dy
        ang = math.atan2(olhar[1] - y, olhar[0] - x)
        fx, fy = math.cos(ang), math.sin(ang)          # frente (para fora do arco, para onde o herói chega)
        lx, ly = -fy, fx
        pts = []
        for i in range(-2, 3):
            for j in range(-2, 5):
                d = (j / 2.0) * (prof / 2.0) if j <= 2 else prof / 2.0 + (j - 2) / 2.0 * frente
                pts.append((x + fx * d + lx * i / 2.0 * larg / 2.0, y + fy * d + ly * i / 2.0 * larg / 2.0))
        hs = [chao(px, py, z0, z1) for px, py in pts]
        if any(h is None for h in hs):
            continue
        hs.sort()
        med = hs[len(hs) // 2]
        if hs[-1] - hs[0] > tol:
            continue
        return (x, y, med), math.degrees(ang)
    return None, 0.0


def montar(zona, nome, regiao, nivel, local, yaw, estilo, principal=False):
    arco = ARCO_NEON if estilo == 'neon' else ARCO_MED
    eid = 'arco_neon' if estilo == 'neon' else 'arco_braseiros'
    a = ATORES.spawn_actor_from_class(unreal.EZPortal, V(*local), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label('Portal_' + zona)
    a.tags = [unreal.Name(TAG)]
    a.set_editor_property('zone_id', unreal.Name(zona))
    a.set_editor_property('display_name', nome)
    a.set_editor_property('region_name', regiao)
    a.set_editor_property('zone_level', nivel)
    a.set_editor_property('main_city', principal)
    try:
        a.set_editor_property('is_spatially_loaded', False)
    except Exception as e:
        r['erros'].append('is_spatially_loaded: %s' % e)
    # arco: o eixo mais curto (em planta) da malha é a normal do vão -> vira o X do ator
    b = arco.get_bounding_box()
    ex, ey = b.max.x - b.min.x, b.max.y - b.min.y
    giro = 0.0 if ex <= ey else 90.0
    vao_tot = max(ex, ey)
    alt = b.max.z - b.min.z
    alvo_alt = (950.0 if principal else 760.0) if estilo != 'neon' else 820.0
    s = alvo_alt / alt
    cx, cy = (b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2
    gr = math.radians(giro)
    ox = -(cx * math.cos(gr) - cy * math.sin(gr)) * s
    oy = -(cx * math.sin(gr) + cy * math.cos(gr)) * s
    arc = a.get_editor_property('arch')
    arc.set_editor_property('static_mesh', arco)
    arc.set_relative_location(V(ox, oy, -b.min.z * s), False, False)
    arc.set_relative_rotation(unreal.Rotator(roll=0, pitch=0, yaw=giro), False, False)
    arc.set_relative_scale3d(V(s, s, s))
    largura = vao_tot * s                       # vão total (em Y do ator)
    profund = min(ex, ey) * s
    v = VAO[eid]
    sup = a.get_editor_property('surface')
    sup.set_editor_property('static_mesh', PLANO)
    sup.set_editor_property('override_materials', [M['MI_EZ_PortalSuperficie_Neon' if estilo == 'neon' else 'M_EZ_PortalSuperficie']])
    sup.set_relative_location(V(0, 0, alvo_alt * v['centro']), False, False)
    sup.set_relative_rotation(unreal.Rotator(roll=0, pitch=90, yaw=0), False, False)
    sup.set_relative_scale3d(V(alvo_alt * v['alt'] / 100.0, largura * v['larg'] / 100.0, 1.0))
    run = a.get_editor_property('rune_ring')
    run.set_editor_property('static_mesh', PLANO)
    run.set_editor_property('override_materials', [M['M_EZ_PortalRunas']])
    diam = largura * (0.85 if estilo == 'neon' else (1.25 if principal else 1.1))
    run.set_relative_location(V(0, 0, 4), False, False)
    run.set_relative_scale3d(V(diam / 100.0, diam / 100.0, 1.0))
    rnd = random.Random(zona)
    cri = a.get_editor_property('crystals')
    cri.set_editor_property('static_mesh', CRISTAL)
    cri.set_editor_property('override_materials', [M['MI_EZ_PortalCristal_Aurora'] if principal else M['M_EZ_PortalCristal']])
    cri.clear_instances()
    # grupos de cristais só nas laterais (a frente e o fundo ficam livres para passar): 1 grande + 2 pequenos
    n_grupos = 6 if principal else 4
    for k in range(n_grupos):
        lado = 1.0 if k % 2 == 0 else -1.0
        ang = math.radians(lado * (55.0 + (k // 2) * (70.0 / max(1, n_grupos // 2 - 1)) if n_grupos > 2 else lado * 90.0))
        rad = diam / 2.0 * rnd.uniform(0.92, 1.02)
        gx, gy = math.cos(ang) * rad, math.sin(ang) * rad
        for m in range(3):
            h = (rnd.uniform(150, 210) if m == 0 else rnd.uniform(70, 120)) * (1.3 if principal else 1.0)
            off = (0.0, 0.0) if m == 0 else (rnd.uniform(-45, 45), rnd.uniform(-45, 45))
            rot = unreal.Rotator(roll=rnd.uniform(-18, 18), pitch=rnd.uniform(-18, 18), yaw=rnd.uniform(0, 360))
            cri.add_instance(unreal.Transform(location=V(gx + off[0], gy + off[1], -10), rotation=rot,
                                              scale=V(h / 100.0 * 0.95, h / 100.0 * 0.95, h / 100.0)))
    mot = a.get_editor_property('motes')
    mot.set_editor_property('static_mesh', ESFERA)
    mot.set_editor_property('override_materials', [M['M_EZ_PortalParticula']])
    mot.clear_instances()
    for k in range(60 if principal else 40):
        z = rnd.uniform(60, alvo_alt * 0.85)
        mot.add_instance(unreal.Transform(location=V(rnd.uniform(-profund * 0.8, profund * 0.8), rnd.uniform(-largura * 0.55, largura * 0.55), z),
                                          rotation=unreal.Rotator(), scale=V(*([rnd.uniform(0.035, 0.07)] * 3))))
    a.get_editor_property('light').set_relative_location(V(profund * 0.6, 0, alvo_alt * 0.4), False, False)
    a.set_editor_property('light_candelas', 90.0 if principal else 60.0)
    a.get_editor_property('arrival').set_relative_location(V(profund / 2.0 + 300.0, 0, 100), False, False)
    a.set_editor_property('activation_radius', 1100.0 if principal else 900.0)
    r['portais'][zona] = {'m': [round(local[0] / 100, 1), round(local[1] / 100, 1), round(local[2] / 100, 2)], 'yaw': round(yaw),
                          'arco': eid, 'altura_m': round(alvo_alt / 100, 1), 'vao_m': round(largura / 100, 1)}
    return a


if not desfazer and ARCO_MED and ARCO_NEON and CRISTAL:
    if modo == 'demo':
        # no Demo_Chao (z -6), longe das faixas e dos trechos de peças
        montar('demo_medieval', 'Portal de teste (medieval)', 'Demo', 1, (5600.0, 1100.0, -6.0), -90.0, 'medieval', principal=True)
        montar('demo_neon', 'Portal de teste (neon)', 'Demo', 1, (5600.0, -2300.0, -6.0), 90.0, 'neon')
    else:
        # (zona, nome, região, nível, alvo (cm), olhar para (cm), estilo, principal)
        SITIOS = [('aurora', 'Refúgio da Aurora', 'Nexus', 1, (15700.0, -24600.0), (14080.0, -23920.0), 'medieval', True)]
        cents = {}
        for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs():
            l = str(d.get_editor_property('label'))
            for z in ('velmora_clareira', 'velmora_pedramusgo', 'velmora_moinho'):
                if l.startswith(z + '_'):
                    bb = d.get_editor_property('bounds')
                    c = (bb.min + bb.max) * 0.5
                    cents.setdefault(z, []).append((c.x, c.y))
        nomes = {'velmora_clareira': ('Clareira dos Sinais', 8), 'velmora_pedramusgo': ('Vilarejo de Pedramusgo', 12),
                 'velmora_moinho': ('Vilarejo do Moinho', 11)}
        for z, pts in cents.items():
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            SITIOS.append((z, nomes[z][0], 'Floresta de Velmora', nomes[z][1], (cx, cy), (cx + 1.0, cy + 2000.0), 'medieval', False))
        praca = next((a for a in ATORES.get_all_level_actors() if a.get_actor_label() == 'Metropole_metro_centro'), None)
        if praca:
            o = praca.get_actor_location()
            tam = praca.get_editor_property('boxes')[0].get_editor_property('size').x
            SITIOS.append(('metro_centro', 'Praça Central da Metrópole', 'Metrópole Tecnológica', 28, (o.x, o.y - tam * 0.22), (o.x, o.y), 'neon', False))
        for zona, nome, regiao, nivel, alvo, olhar, estilo, principal in SITIOS:
            sub = zona.startswith('metro_')
            z0, z1 = (-25000.0 + 1500.0, -25000.0 - 100.0) if sub else (60000.0, -20000.0)
            prof = 900.0 if estilo == 'neon' else 650.0
            larg = (1200.0 if estilo == 'neon' else (1000.0 if principal else 800.0))
            local, yaw = achar_lugar(alvo, olhar, larg, prof, 450.0, z0, z1)
            if not local:
                r['erros'].append('sem lugar livre: ' + zona)
                continue
            montar(zona, nome, regiao, nivel, local, yaw, estilo, principal)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('PORTAIS ' + json.dumps(r, ensure_ascii=False))
