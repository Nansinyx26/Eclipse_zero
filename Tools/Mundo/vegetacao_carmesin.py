"""Vegetação INVADINDO as Ruínas de Carmesin (a "Cidade Abandonada", Docs/prompts/TERRENO_VEGETACAO_ESTRUTURAS.md item 5),
no mapa do jogo (L_Eclipse_Mundo):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/vegetacao_carmesin.py [desfazer]
Um AEZVegetationScatter por zona de Carmesin (portoes, mercado, praca, avenida, galerias, laboratorio, vigia, fendas,
coracao), na área das ruínas + 25 m: árvores que tomaram a cidade (carvalho, amieiro-negro, amieiros nus, Mobile Trees),
arbustos GV e plantas de ruína do OvergrownFactory, capim alto do OvergrownFactory e pedras como destroços. O espalhador
só pousa no TERRENO (o traço que bate numa ruína não planta): nada atravessa as construções, mas cresce colado nelas.
Continua uma cidade destruída (não vira cidade normal). Tag EZ_Carmesin_Mata. Imprime CARMESIN_MATA {json}."""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MAPA = '/Game/EclipseZero/Maps/L_Eclipse_Mundo'
TAG = 'EZ_Carmesin_Mata'
ZONAS = ('portoes', 'mercado', 'praca', 'avenida', 'galerias', 'laboratorio', 'vigia', 'fendas', 'coracao')
desfazer = 'desfazer' in sys.argv[1:]
r = {'erros': [], 'zonas': {}}
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0] != MAPA:
    unreal.EditorLoadingAndSavingUtils.load_map(MAPA)
descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
unreal.WorldPartitionBlueprintLibrary.load_actors([d.get_editor_property('guid') for d in descs])
todos = ATORES.get_all_level_actors()
n_rem = 0
for a in todos:
    if TAG in [str(t) for t in a.tags]:
        ATORES.destroy_actor(a)
        n_rem += 1
r['removidos'] = n_rem

MP = '/Game/Megaplant_Library/'
AMIEIRO_NEGRO = ['%sTree_Black_Alder/Tree_Black_Alder_01/Tree_Black_Alder_01_%s' % (MP, x) for x in 'ABCD']
AMIEIRO_NU = ['/Game/Prop/Kit_Tree_Alder/Mesh/Tree_Alder_A', '/Game/Prop/Kit_Tree_Alder/Mesh/Tree_Alder_B']
MOBILE = ['/Game/Mobile_Trees_44/Meshes/SM_Mobile44_%d' % i for i in range(1, 11)]
OF = '/Game/OvergrownFactoryENV/Meshes/Foliage/'
CARVALHO = [OF + 'SM_OakTrees_01']
PLANTAS = [OF + 'SM_Plant_A_01', OF + 'SM_Plant_A_02', OF + 'SM_Plant_A_03']
CAPIM = [OF + 'SM_B_Grass_01', OF + 'SM_B_Grass_02', OF + 'SM_B_Grass_Leaf_01']
GV = '/Game/GV_FreeShrubsPack/Meshes/Shrubs/Wind/'
ARBUSTOS = [GV + 'Shrub_%s/GV_Vol7_Shrub_%s_full_type1%s' % (x, x, suf) for x, suf in
            (('A', ''), ('B', ''), ('C', ''), ('D', ''), ('E', '_A'), ('F', '_B'), ('G', '_C'), ('H', '_D'))]
Q = '/Game/Scene_QuarrySlate/Assets/MS/3D/'
PEDRAS = [Q + 'Qua_Sla_%s/SM_Qua_Sla_%s' % (n, n) for n in ('Rock_S_01', 'Rock_S_02', 'Rock_S_03', 'Rock_S_05', 'Rock_S_08', 'Cluster_Rock_S_02')]
# (estáticas, com esqueleto, pesos por grupo, quantidade por 100 m × 100 m, escala, colisão)
CAMADAS = [
    ([(CARVALHO, 2.0), (AMIEIRO_NU, 1.5), (MOBILE, 1.0)], [(AMIEIRO_NEGRO, 1.0)], 22, (0.75, 1.15), True),
    ([(ARBUSTOS, 1.0), (PLANTAS, 1.2)], [], 140, (0.7, 1.4), False),
    ([(CAPIM, 1.0)], [], 220, (0.8, 1.5), False),
    ([(PEDRAS, 1.0)], [], 30, (0.5, 1.1), True),
]
cache = {}


def carregar(p):
    if p not in cache:
        cache[p] = EAL.load_asset(p)
        if not cache[p]:
            r['erros'].append('malha ausente: ' + p)
    return cache[p]


if not desfazer:
    for z in ZONAS:
        pts = []
        for a in todos:
            l = a.get_actor_label()
            if l.split('_')[0] == z and not isinstance(a, (unreal.Character, unreal.EZVegetationScatter)):
                o, e = a.get_actor_bounds(False)
                if e.x < 5000 and e.y < 5000:
                    pts.append((o.x, o.y))
        if len(pts) < 3:
            continue
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        lx, ly = max(xs) - min(xs) + 5000, max(ys) - min(ys) + 5000
        fator = lx * ly / 1.0e8
        camadas = []
        for est_g, sk_g, qtd, esc, col in CAMADAS:
            est, sk, pe, ps = [], [], [], []
            for lista, peso in est_g:
                for p in lista:
                    if carregar(p):
                        est.append(cache[p])
                        pe.append(peso)
            for lista, peso in sk_g:
                for p in lista:
                    if carregar(p):
                        sk.append(cache[p])
                        ps.append(peso)
            L = unreal.EZScatterLayer()
            L.set_editor_property('meshes', est)
            L.set_editor_property('skinned_meshes', sk)
            L.set_editor_property('weights', pe + ps)
            L.set_editor_property('count', max(1, int(round(qtd * fator))))
            L.set_editor_property('scale_range', unreal.Vector2D(*esc))
            L.set_editor_property('collision', col)
            camadas.append(L)
        v = ATORES.spawn_actor_from_class(unreal.EZVegetationScatter, unreal.Vector(cx, cy, 0), unreal.Rotator())
        v.set_actor_label('carmesin_%s_mata' % z)
        v.tags = [unreal.Name(TAG), unreal.Name(z)]
        v.set_editor_property('area', unreal.Vector2D(lx, ly))
        v.set_editor_property('seed', 17 + len(r['zonas']))
        v.set_editor_property('border_width', 0.0)
        v.set_editor_property('structure_clearance', 150.0)
        v.set_editor_property('max_slope_degrees', 35.0)
        v.set_editor_property('scatter_layers', camadas)
        v.rebuild()
        r['zonas'][z] = {'centro_m': [round(cx / 100), round(cy / 100)], 'lado_m': [round(lx / 100), round(ly / 100)],
                         'instancias': v.get_editor_property('placed_instances')}
    r['instancias'] = sum(d['instancias'] for d in r['zonas'].values())
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('CARMESIN_MATA ' + json.dumps(r, ensure_ascii=False))
