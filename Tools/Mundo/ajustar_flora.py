"""Ajustes finos da vegetação espalhada no mapa do jogo (L_Eclipse_Mundo): Velmora (25) e Carmesin (9 espalhadores).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/ajustar_flora.py [desfazer]
- Rochas grandes do Scene_QuarrySlate (Ledge_Rock_L_01 tem 5 m × 2,1 m e era usada até ×1,4 = 7 m; uma foto saiu de
  DENTRO de uma): escala 0,35–0,6 (1,7–3 m, o tamanho do "rochedo" que elas trocaram).
- Tocos e troncos caídos do kit simples (low-poly, destoavam): viram o arbusto Greasewood (Megaplant, esqueleto + vento,
  variantes C e D, 0,7–1,2 m) e pedrinhas do Quarry. Cogumelos ficam (pequenos).
- Caminhos (Data/Mundo/caminhos.json): pontos a cada 6 m entram em AvoidPoints de cada espalhador (nada de árvore no
  meio do caminho; a distância é a StructureClearance do espalhador).
Backup das camadas e dos AvoidPoints: Saved/auditoria_mundo/backup_flora_<data>.json. Imprime FLORA {json}."""
import datetime
import glob
import json
import math
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MAPA = '/Game/EclipseZero/Maps/L_Eclipse_Mundo'
PASTA = RAIZ + 'Saved/auditoria_mundo/'
desfazer = 'desfazer' in sys.argv[1:]
r = {'erros': []}
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0] != MAPA:
    unreal.EditorLoadingAndSavingUtils.load_map(MAPA)
descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
unreal.WorldPartitionBlueprintLibrary.load_actors([d.get_editor_property('guid') for d in descs])
esp = [a for a in ATORES.get_all_level_actors() if isinstance(a, unreal.EZVegetationScatter)]
Q = '/Game/Scene_QuarrySlate/Assets/MS/3D/'
GRANDES = ('Ledge_Rock_L_01', 'Ledge_Rock_M_03', 'Cluster_Rock_M_07', 'Ledge_Rock_M_01')
PEDRINHAS = [EAL.load_asset(Q + 'Qua_Sla_%s/SM_Qua_Sla_%s' % (n, n)) for n in ('Rock_S_01', 'Rock_S_02', 'Rock_S_03', 'Rock_S_05', 'Rock_S_08')]
GREASE = [EAL.load_asset('/Game/Megaplant_Library/Shrub_Greasewood/Shrub_Greasewood_01/Shrub_Greasewood_01_' + x) for x in 'CD']
TROCAR = ('SM_toco', 'SM_tronco_caido')


def layer_json(L):
    return {'meshes': [m.get_path_name() for m in L.get_editor_property('meshes') if m],
            'skinned': [m.get_path_name() for m in L.get_editor_property('skinned_meshes') if m],
            'weights': list(L.get_editor_property('weights')), 'count': L.get_editor_property('count'),
            'scale': [L.get_editor_property('scale_range').x, L.get_editor_property('scale_range').y],
            'border': L.get_editor_property('border_only'), 'collision': L.get_editor_property('collision')}


def layer_de_json(d):
    L = unreal.EZScatterLayer()
    L.set_editor_property('meshes', [EAL.load_asset(p) for p in d['meshes']])
    L.set_editor_property('skinned_meshes', [EAL.load_asset(p) for p in d['skinned']])
    L.set_editor_property('weights', d['weights'])
    L.set_editor_property('count', d['count'])
    L.set_editor_property('scale_range', unreal.Vector2D(*d['scale']))
    L.set_editor_property('border_only', d['border'])
    L.set_editor_property('collision', d['collision'])
    return L


if desfazer:
    arqs = sorted(glob.glob(PASTA + 'backup_flora_*.json'))
    b = json.load(open(arqs[-1], encoding='utf-8')) if arqs else {'itens': []}
    por = {a.get_path_name(): a for a in esp}
    for it in b['itens']:
        a = por.get(it['caminho'])
        if a:
            a.modify()
            a.set_editor_property('scatter_layers', [layer_de_json(d) for d in it['camadas']])
            a.set_editor_property('avoid_points', [unreal.Vector(*p) for p in it['evitar']])
            a.rebuild()
    r['restaurados'] = len(b['itens'])
else:
    cam = json.load(open(RAIZ + 'Data/Mundo/caminhos.json', encoding='utf-8')) if os.path.exists(RAIZ + 'Data/Mundo/caminhos.json') else {'caminhos': []}
    pts_cam = []
    for c in cam['caminhos']:
        p = c['pontos_m']
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 6.0))
            for k in range(n):
                t = k / n
                pts_cam.append((100 * (x0 + (x1 - x0) * t), 100 * (y0 + (y1 - y0) * t)))
    backup = {'itens': []}
    n_rochas, n_tocos, n_evitar = 0, 0, 0
    for a in esp:
        velhas = list(a.get_editor_property('scatter_layers'))
        backup['itens'].append({'ator': a.get_actor_label(), 'caminho': a.get_path_name(), 'camadas': [layer_json(L) for L in velhas],
                                'evitar': [[v.x, v.y, v.z] for v in a.get_editor_property('avoid_points')]})
        novas = []
        for L in velhas:
            d = layer_json(L)
            nomes = [p.split('.')[-1] for p in d['meshes']]
            if any(any(g in n for g in GRANDES) for n in nomes):
                d['scale'] = [0.35, 0.6]
                n_rochas += 1
            if any(n in TROCAR for n in nomes):
                ms, ws = [], []
                for p, n, wgt in zip(d['meshes'], nomes, d['weights'] + [1.0] * (len(d['meshes']) - len(d['weights']))):
                    if n in TROCAR:
                        continue
                    ms.append(p)
                    ws.append(wgt)
                peso_trocado = sum(wgt for n, wgt in zip(nomes, d['weights']) if n in TROCAR) or 1.0
                ms += [m.get_path_name() for m in PEDRINHAS if m]
                ws += [peso_trocado * 0.4 / len(PEDRINHAS)] * len([m for m in PEDRINHAS if m])
                sk_old = d['skinned']
                ws_sk = d['weights'][len(d['meshes']):]
                d['meshes'] = ms
                d['skinned'] = sk_old + [m.get_path_name() for m in GREASE if m]
                d['weights'] = ws + ws_sk + [peso_trocado * 0.6 / len(GREASE)] * len([m for m in GREASE if m])
                n_tocos += 1
            novas.append(layer_de_json(d))
        a.modify()
        a.set_editor_property('scatter_layers', novas)
        # caminhos: só os pontos dentro da área do espalhador (+ folga)
        o = a.get_actor_location()
        area = a.get_editor_property('area')
        folga = a.get_editor_property('structure_clearance') + 200.0
        meus = [unreal.Vector(x, y, 0) for x, y in pts_cam if abs(x - o.x) < area.x / 2 + folga and abs(y - o.y) < area.y / 2 + folga]
        antigos = [v for v in a.get_editor_property('avoid_points')]
        a.set_editor_property('avoid_points', antigos + meus)
        n_evitar += len(meus)
        a.rebuild()
    nome = PASTA + 'backup_flora_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    json.dump(backup, open(nome, 'w', encoding='utf-8'), ensure_ascii=False)
    r.update({'espalhadores': len(esp), 'camadas_rochas_grandes': n_rochas, 'camadas_tocos_trocados': n_tocos,
              'pontos_de_caminho_evitados': n_evitar, 'backup': nome,
              'instancias': sum(a.get_editor_property('placed_instances') for a in esp)})
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('FLORA ' + json.dumps(r, ensure_ascii=False))
