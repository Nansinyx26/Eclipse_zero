"""HERA nas paredes das ruínas (Cidade Abandonada = Ruínas de Carmesin, e as ruínas/forte de Velmora), no mapa do jogo
L_Eclipse_Mundo (Docs/prompts/TERRENO_VEGETACAO_ESTRUTURAS.md, item 5: vegetação invadindo, musgo, raízes):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/hera_ruinas.py [desfazer]
As heras do OvergrownFactory (SM_Ivy_01/02, SM_IvyDecal_01–04) PENDEM do pivô para baixo e são finas no X local. Para
cada ruína (altura ≥ 4 m): pontos ao longo dos 4 lados; um traço HORIZONTAL de fora para dentro, na altura do topo da
hera, acha a face da parede (só vale se bater na própria ruína); o pivô fica 3 cm à frente da face, com o X local na
normal da parede, e a hera desce até perto do chão (parece ter subido do chão). Sem colisão. Instâncias por
AEZPieceInstancer (uma malha por zona). Tag EZ_Hera. Imprime HERA {json}."""
import json
import math
import random
import sys

import unreal

EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V = unreal.Vector
MAPA = '/Game/EclipseZero/Maps/L_Eclipse_Mundo'
TAG = 'EZ_Hera'
OF = '/Game/OvergrownFactoryENV/Meshes/Foliage/'
# (malha, peso, altura própria em cm, escala)
HERAS = [(OF + 'SM_Ivy_01', 5.0, 152.0, (1.3, 2.4)), (OF + 'SM_Ivy_02', 2.5, 165.0, (1.2, 2.2)),
         (OF + 'SM_IvyDecal_01', 0.6, 56.0, (1.5, 2.5)), (OF + 'SM_IvyDecal_02', 0.6, 56.0, (1.5, 2.5)),
         (OF + 'SM_IvyDecal_03', 0.5, 56.0, (1.5, 2.5)), (OF + 'SM_IvyDecal_04', 0.5, 56.0, (1.5, 2.5))]
CARMESIN = ('mercado', 'portoes', 'coracao', 'praca', 'avenida', 'galerias', 'laboratorio', 'vigia', 'fendas')
VELMORA_RUINAS = ('velmora_ruinas', 'velmora_forte', 'velmora_torre_caida', 'velmora_aqueduto')
NAO = ('arvore', 'carro', 'moto', 'rochas', 'rocha', 'bau', 'poste', 'banca', 'placa', 'estandarte', 'item_ambiente', 'planta', 'fast_travel',
       'quadro', 'cogumelo', 'tronco', 'toco', 'Portal_')
desfazer = 'desfazer' in sys.argv[1:]
r = {'erros': []}
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0] != MAPA:
    unreal.EditorLoadingAndSavingUtils.load_map(MAPA)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
unreal.WorldPartitionBlueprintLibrary.load_actors([d.get_editor_property('guid') for d in descs])
todos = ATORES.get_all_level_actors()
n_rem = 0
for a in todos:
    if TAG in [str(t) for t in a.tags]:
        ATORES.destroy_actor(a)
        n_rem += 1
r['removidos'] = n_rem
HLODS = [a for a in todos if a.get_actor_label().startswith('HLOD') or 'HLOD' in type(a).__name__]


def zona(label):
    l = label.lower()
    if l.split('_')[0] in CARMESIN:
        return l.split('_')[0]
    for z in VELMORA_RUINAS:
        if l.startswith(z + '_'):
            return z
    return None


if not desfazer:
    malhas = {p: EAL.load_asset(p) for p, _, _, _ in HERAS}
    for p, m in malhas.items():
        if not m:
            r['erros'].append('malha ausente: ' + p)
    ruinas = []
    for a in todos:
        if not isinstance(a, unreal.StaticMeshActor):
            continue
        z = zona(a.get_actor_label())
        if not z or any(k in a.get_actor_label().lower() for k in NAO):
            continue
        o, e = a.get_actor_bounds(False)
        if 2 * e.z < 400.0 or max(e.x, e.y) < 150.0:
            continue
        ruinas.append((a, z, o, e))
    rnd = random.Random(31)
    por_zona = {}
    n_ok, n_falha = 0, 0
    pesos = [h[1] for h in HERAS]
    for a, z, o, e in ruinas:
        base = o.z - e.z
        altura = 2 * e.z
        for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            lado = 2 * (e.y if nx else e.x)
            n = max(1, int(lado / 230.0))
            for k in range(n):
                if rnd.random() < 0.28:
                    continue
                t = (k + rnd.uniform(0.2, 0.8)) / n - 0.5
                px = o.x + (0 if nx else t * 2 * e.x)
                py = o.y + (0 if ny else t * 2 * e.y)
                p, peso, h0, (s0, s1) = rnd.choices(HERAS, weights=pesos)[0]
                s = rnd.uniform(s0, s1)
                comp = h0 * s
                topo = base + min(altura * 0.92, comp + rnd.uniform(-30.0, 60.0))
                ini = V(px + nx * (e.x + 300.0), py + ny * (e.y + 300.0), topo)
                fim = V(px - nx * (e.x * 0.2), py - ny * (e.y * 0.2), topo)
                hit = unreal.SystemLibrary.line_trace_single(w, ini, fim, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, HLODS,
                                                             unreal.DrawDebugTrace.NONE, True)
                tt = hit.to_tuple() if hit is not None else None
                if not tt or not tt[0] or tt[9] != a:
                    n_falha += 1
                    continue
                hp, hn = tt[4], tt[7]
                nh = math.hypot(hn.x, hn.y)
                if nh < 0.5:                       # face quase horizontal (telhado, laje): não é parede
                    n_falha += 1
                    continue
                ux, uy = hn.x / nh, hn.y / nh
                yaw = math.degrees(math.atan2(uy, ux))
                loc = V(hp.x + ux * 3.0, hp.y + uy * 3.0, hp.z)
                tr = unreal.Transform(location=V(0, 0, 0), rotation=unreal.Rotator(roll=rnd.uniform(-4, 4), pitch=0.0, yaw=yaw),
                                      scale=V(s, s * rnd.uniform(0.85, 1.15), s))
                por_zona.setdefault((z, p), []).append((loc, tr))
                n_ok += 1
    n_inst = 0
    for (z, p), itens in por_zona.items():
        cx = sum(l.x for l, _ in itens) / len(itens)
        cy = sum(l.y for l, _ in itens) / len(itens)
        cz = min(l.z for l, _ in itens)
        trs = []
        for l, tr in itens:
            trs.append(unreal.Transform(location=V(l.x - cx, l.y - cy, l.z - cz), rotation=tr.rotation.rotator(), scale=tr.scale3d))
        ins = ATORES.spawn_actor_from_class(unreal.EZPieceInstancer, V(cx, cy, cz))
        ins.set_actor_label('Hera_%s_%s' % (z, p.split('/')[-1].replace('SM_', '')))
        ins.tags = [unreal.Name(TAG), unreal.Name(z)]
        ins.set_editor_property('mesh', malhas[p])
        ins.set_editor_property('collision', False)
        ins.set_editor_property('cull_distance', 12000.0)
        ins.set_editor_property('transforms', trs)
        ins.rebuild()
        n_inst += len(trs)
    r.update({'ruinas': len(ruinas), 'heras': n_ok, 'tracos_sem_parede': n_falha, 'instanciadores': len(por_zona), 'instancias': n_inst,
              'por_zona': {}})
    for (z, p), itens in por_zona.items():
        r['por_zona'][z] = r['por_zona'].get(z, 0) + len(itens)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('HERA ' + json.dumps(r, ensure_ascii=False))
