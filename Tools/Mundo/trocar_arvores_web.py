"""Troca as ÁRVORES da versão Web e o kit simples por vegetação REALISTA no mapa do jogo (L_Eclipse_Mundo)
(Docs/prompts/TERRENO_VEGETACAO_ESTRUTURAS.md, item 3; espécies e pacotes iguais aos do mapa de 8 km,
Tools/Mundo/povoar_flora8k.py):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/trocar_arvores_web.py simular|aplicar|desfazer
1) Espalhadores (AEZVegetationScatter, 25 blocos de Velmora): cada malha do kit /Game/EclipseZero/Environments/Nature
   vira as espécies realistas equivalentes (a quantidade e a colisão da camada ficam):
     pinheiro -> cipreste (Megaplant, esqueleto + Dynamic Wind) | carvalho -> carvalho OvergrownFactory + amieiro-negro
     bétula -> aveleira (Megaplant) + Mobile_Trees_44 | árvore seca -> amieiro nu (City Sample) + cipreste seco
     arbusto -> arbustos GV | samambaia -> plantas OvergrownFactory | rochedo / pedra com musgo -> rochas Quarry
     toco, tronco caído, cogumelos: ficam (não há equivalente realista nos pacotes).
2) Árvores avulsas (StaticMeshActor com /Buildings/Estruturas/arvore_N, 20): a malha vira uma árvore realista estática
   (carvalho OvergrownFactory ou Mobile_Trees_44) com a MESMA altura, no mesmo lugar (a base continua no chão).
Backup: Saved/auditoria_mundo/backup_arvores_<data>.json (camadas antigas dos espalhadores; malha e escala das avulsas).
Imprime ARVORES {json}."""
import datetime
import glob
import json
import os
import random
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acao = sys.argv[1] if len(sys.argv) > 1 else 'simular'
MAPA = '/Game/EclipseZero/Maps/L_Eclipse_Mundo'
PASTA = RAIZ + 'Saved/auditoria_mundo/'
r = {'acao': acao, 'erros': []}
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0] != MAPA:
    unreal.EditorLoadingAndSavingUtils.load_map(MAPA)
descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
unreal.WorldPartitionBlueprintLibrary.load_actors([d.get_editor_property('guid') for d in descs])
todos = ATORES.get_all_level_actors()

MP = '/Game/Megaplant_Library/'
SK = lambda esp, n, letras: ['SK:%s%s/%s_01/%s_01_%s' % (MP, esp, esp, esp, x) for x in letras]
CIPRESTE = SK('Tree_Japanese_Cypress', 0, 'ABCDE')
CIPRESTE_SECO = SK('Tree_Japanese_Cypress', 0, 'FG')
AMIEIRO_NEGRO = SK('Tree_Black_Alder', 0, 'ABCD')
AVELEIRA = SK('Tree_Common_Hazel', 0, 'ABCD')
AMIEIRO_NU = ['/Game/Prop/Kit_Tree_Alder/Mesh/Tree_Alder_A', '/Game/Prop/Kit_Tree_Alder/Mesh/Tree_Alder_B']
MOBILE = ['/Game/Mobile_Trees_44/Meshes/SM_Mobile44_%d' % i for i in range(1, 11)]
CARVALHO = ['/Game/OvergrownFactoryENV/Meshes/Foliage/SM_OakTrees_01']
OF = '/Game/OvergrownFactoryENV/Meshes/Foliage/'
PLANTAS = [OF + 'SM_Plant_A_01', OF + 'SM_Plant_A_02', OF + 'SM_Plant_A_03']
GV = '/Game/GV_FreeShrubsPack/Meshes/Shrubs/Wind/'
ARBUSTOS = [GV + 'Shrub_%s/GV_Vol7_Shrub_%s_full_type1%s' % (x, x, suf) for x, suf in
            (('A', ''), ('B', ''), ('C', ''), ('D', ''), ('E', '_A'), ('F', '_B'), ('G', '_C'), ('H', '_D'))]
Q = '/Game/Scene_QuarrySlate/Assets/MS/3D/'
ROCHAS = [Q + 'Qua_Sla_%s/SM_Qua_Sla_%s' % (n, n) for n in
          ('Rock_S_01', 'Rock_S_02', 'Rock_S_03', 'Rock_S_05', 'Rock_S_08', 'Rock_M_01', 'Rock_M_06', 'Cluster_Rock_S_02', 'Cluster_Rock_M_06')]
ROCHAS_GRANDES = [Q + 'Qua_Sla_%s/SM_Qua_Sla_%s' % (n, n) for n in ('Ledge_Rock_L_01', 'Ledge_Rock_M_03', 'Cluster_Rock_M_07', 'Ledge_Rock_M_01')]
# kit -> (lista de (malhas, peso)), escala nova
TROCA = {
    'SM_pinheiro': ([(CIPRESTE, 1.0)], (0.8, 1.2)),
    'SM_carvalho': ([(CARVALHO, 3.0), (AMIEIRO_NEGRO, 2.0)], (0.8, 1.2)),
    'SM_betula': ([(AVELEIRA, 2.0), (MOBILE, 1.0)], (0.8, 1.2)),
    'SM_arvore_seca': ([(AMIEIRO_NU, 1.0), (CIPRESTE_SECO, 0.6)], (0.75, 1.1)),
    'SM_arbusto': ([(ARBUSTOS, 1.0)], (0.7, 1.3)),
    'SM_samambaia': ([(PLANTAS, 1.0)], (0.8, 1.4)),
    'SM_rochedo': ([(ROCHAS_GRANDES, 1.0)], (0.7, 1.4)),
    'SM_pedra_musgo': ([(ROCHAS, 1.0)], (0.6, 1.3)),
}
cache = {}


def carregar(n):
    if n not in cache:
        cache[n] = EAL.load_asset(n[3:] if n.startswith('SK:') else n)
        if not cache[n]:
            r['erros'].append('malha ausente: ' + n)
    return cache[n]


def nome_curto(o):
    return o.get_path_name().split('.')[-1] if o else None


esp = [a for a in todos if isinstance(a, unreal.EZVegetationScatter)]
avulsas = []
for a in todos:
    if isinstance(a, unreal.StaticMeshActor):
        sm = a.static_mesh_component.get_editor_property('static_mesh')
        if sm and '/Buildings/Estruturas/arvore_' in sm.get_path_name():
            avulsas.append(a)
r['espalhadores'] = len(esp)
r['arvores_avulsas'] = len(avulsas)

if acao == 'desfazer':
    arqs = sorted(glob.glob(PASTA + 'backup_arvores_*.json'))
    b = json.load(open(arqs[-1], encoding='utf-8')) if arqs else None
    por = {a.get_path_name(): a for a in todos}
    n = 0
    for it in (b or {}).get('espalhadores', []):
        a = por.get(it['caminho'])
        if not a:
            continue
        camadas = []
        for L0 in it['camadas']:
            L = unreal.EZScatterLayer()
            L.set_editor_property('meshes', [EAL.load_asset(p) for p in L0['meshes']])
            L.set_editor_property('skinned_meshes', [EAL.load_asset(p) for p in L0['skinned']])
            L.set_editor_property('weights', L0['weights'])
            L.set_editor_property('count', L0['count'])
            L.set_editor_property('scale_range', unreal.Vector2D(*L0['scale']))
            L.set_editor_property('border_only', L0['border'])
            L.set_editor_property('collision', L0['collision'])
            camadas.append(L)
        a.modify()
        a.set_editor_property('scatter_layers', camadas)
        a.rebuild()
        n += 1
    for it in (b or {}).get('avulsas', []):
        a = por.get(it['caminho'])
        if a:
            a.modify()
            a.static_mesh_component.set_editor_property('static_mesh', EAL.load_asset(it['malha']))
            a.set_actor_scale3d(unreal.Vector(*it['escala']))
            n += 1
    r['restaurados'] = n
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print('ARVORES ' + json.dumps(r, ensure_ascii=False))
else:
    backup = {'mapa': MAPA, 'espalhadores': [], 'avulsas': []}
    trocadas = {}
    novos = {}
    for a in esp:
        camadas_velhas = list(a.get_editor_property('scatter_layers'))
        bk = []
        novas = []
        for L0 in camadas_velhas:
            ms = [m for m in L0.get_editor_property('meshes')]
            sk = [m for m in L0.get_editor_property('skinned_meshes')]
            ws = list(L0.get_editor_property('weights'))
            bk.append({'meshes': [m.get_path_name() for m in ms if m], 'skinned': [m.get_path_name() for m in sk if m], 'weights': ws,
                       'count': L0.get_editor_property('count'), 'scale': [L0.get_editor_property('scale_range').x, L0.get_editor_property('scale_range').y],
                       'border': L0.get_editor_property('border_only'), 'collision': L0.get_editor_property('collision')})
            est, esq, pes_e, pes_s, esc = [], [], [], [], None
            mudou = False
            for i, m in enumerate(ms):
                peso = ws[i] if i < len(ws) else 1.0
                curto = nome_curto(m)
                if curto in TROCA:
                    grupos, escala = TROCA[curto]
                    esc = esc or escala
                    tot = sum(g[1] * len(g[0]) for g in grupos)
                    for lista, pg in grupos:
                        for n in lista:
                            o = carregar(n)
                            if not o:
                                continue
                            p = peso * pg / tot * len(lista) / len(lista)
                            (esq if n.startswith('SK:') else est).append(o)
                            (pes_s if n.startswith('SK:') else pes_e).append(p)
                    trocadas[curto] = trocadas.get(curto, 0) + 1
                    mudou = True
                else:
                    est.append(m)
                    pes_e.append(peso)
            if not mudou:
                novas.append(L0)
                continue
            L = unreal.EZScatterLayer()
            L.set_editor_property('meshes', est)
            L.set_editor_property('skinned_meshes', esq)
            L.set_editor_property('weights', pes_e + pes_s)
            L.set_editor_property('count', L0.get_editor_property('count'))
            L.set_editor_property('scale_range', unreal.Vector2D(*(esc or (0.85, 1.2))))
            L.set_editor_property('border_only', L0.get_editor_property('border_only'))
            L.set_editor_property('collision', L0.get_editor_property('collision'))
            novas.append(L)
            for o in est + esq:
                novos[nome_curto(o)] = novos.get(nome_curto(o), 0) + 1
        backup['espalhadores'].append({'ator': a.get_actor_label(), 'caminho': a.get_path_name(), 'camadas': bk})
        if acao == 'aplicar':
            a.modify()
            a.set_editor_property('scatter_layers', novas)
            a.rebuild()
    # avulsas: mesma altura, mesmo lugar
    rnd = random.Random(29)
    alvo_malhas = [carregar(CARVALHO[0])] + [carregar(n) for n in MOBILE[:6]]
    alvo_malhas = [m for m in alvo_malhas if m]
    det = []
    for a in avulsas:
        sm = a.static_mesh_component.get_editor_property('static_mesh')
        esc = a.get_actor_scale3d()
        b0 = sm.get_bounding_box()
        altura = (b0.max.z - b0.min.z) * esc.z
        novo = alvo_malhas[0] if rnd.random() < 0.6 else rnd.choice(alvo_malhas[1:] or alvo_malhas)
        b1 = novo.get_bounding_box()
        h1 = max(1.0, b1.max.z - b1.min.z)
        s = altura / h1
        backup['avulsas'].append({'ator': a.get_actor_label(), 'caminho': a.get_path_name(), 'malha': sm.get_path_name(), 'escala': [esc.x, esc.y, esc.z]})
        det.append({'ator': a.get_actor_label(), 'de': nome_curto(sm), 'para': nome_curto(novo), 'altura_m': round(altura / 100, 1)})
        if acao == 'aplicar':
            loc = a.get_actor_location()
            a.modify()
            a.static_mesh_component.set_editor_property('static_mesh', novo)
            a.set_actor_scale3d(unreal.Vector(s, s, s))
            # base no mesmo chão, por conta (sem ler caixa de limite logo depois de trocar a malha: foi esse erro que
            # deixou o mundo flutuando)
            base_antes = loc.z + b0.min.z * esc.z
            a.set_actor_location(unreal.Vector(loc.x, loc.y, base_antes - b1.min.z * s), False, False)
    r['camadas_trocadas_por_malha_do_kit'] = trocadas
    r['usos_das_malhas_novas'] = dict(sorted(novos.items(), key=lambda kv: -kv[1])[:25])
    r['avulsas'] = det
    if acao == 'aplicar':
        nome = PASTA + 'backup_arvores_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        json.dump(backup, open(nome, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        r['backup'] = nome
        r['instancias'] = sum(a.get_editor_property('placed_instances') for a in esp)
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print('ARVORES ' + json.dumps(r, ensure_ascii=False))
