"""Flora do mundo expandido (roda no editor, mapa L_Eclipse_Mundo_8k):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/povoar_flora8k.py [limpar]
Um AEZVegetationScatter ('Flora8k_<n>', instâncias em lote HISM, Nanite) por bloco de Data/Mundo8k/flora_celulas.json,
com receitas por bioma com vegetação REALISTA dos pacotes do Fab (2026-11-27): Megaplants (amieiro-negro, aveleira,
cipreste; com esqueleto e Dynamic Wind), Mobile_Trees_44, carvalho do OvergrownFactory, arbustos GV, rochas do
Scene_QuarrySlate e amieiros nus do City Sample. O kit low-poly do jogo web (/Game/EclipseZero/Environments/Nature)
continua no projeto, mas não é mais usado no mundo de 8 km. Só pousa no terreno firme: acima de 1,5 m, inclinação
até 32°, fora da água (o traço pára na superfície). 'limpar' só apaga os blocos. Imprime FLORA8K {json}.
"""
import json
import sys

import unreal
import sys as _sys_salvar
_sys_salvar.path.insert(0, 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Tools/Mundo')
from perfil_mundo import salvar_mapa  # noqa: E402  (salva só o mapa do perfil, nunca Save All)
import sys as _sys_perfil
_sys_perfil.path.insert(0, 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Tools/Mundo')
from perfil_mundo import perfil as _perfil  # noqa: E402
_DADOS = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/' + _perfil()['dados'] + '/'   # 'mundo=20k' (perfil_mundo.py)

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
NAT = '/Game/EclipseZero/Environments/Nature/'
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
C = json.load(open(_DADOS + 'flora_celulas.json', encoding='utf-8'))


def m(nome):
    if nome.startswith('SK:'):                    # malha com esqueleto (Megaplants)
        return EAL.load_asset(nome[3:])
    if nome.startswith('/Game/'):                 # malha fora do kit de natureza (ex.: amieiros do City Sample)
        return EAL.load_asset(nome)
    return EAL.load_asset('%s%s/SM_%s' % (NAT, nome, nome))


AMIEIRO = ['/Game/Prop/Kit_Tree_Alder/Mesh/Tree_Alder_A', '/Game/Prop/Kit_Tree_Alder/Mesh/Tree_Alder_B']   # City Sample (Fab), nus
# Árvores realistas (pedido "trocar as árvores de polígono", 2026-11-23/27). "SK:" = malha com esqueleto (Megaplants,
# Procedural Vegetation Editor da 5.8, vento pelo Dynamic Wind), instanciada por UInstancedSkinnedMeshComponent.
MP = '/Game/Megaplant_Library/'
AMIEIRO_NEGRO = ['SK:%sTree_Black_Alder/Tree_Black_Alder_01/Tree_Black_Alder_01_%s' % (MP, x) for x in 'ABCD']
AVELEIRA = ['SK:%sTree_Common_Hazel/Tree_Common_Hazel_01/Tree_Common_Hazel_01_%s' % (MP, x) for x in 'ABCD']
CIPRESTE = ['SK:%sTree_Japanese_Cypress/Tree_Japanese_Cypress_01/Tree_Japanese_Cypress_01_%s' % (MP, x) for x in 'ABCDE']
# F e G vêm do pacote SEM folhagem (ciprestes secos): só de vez em quando
CIPRESTE_SECO = ['SK:%sTree_Japanese_Cypress/Tree_Japanese_Cypress_01/Tree_Japanese_Cypress_01_%s' % (MP, x) for x in 'FG']
MOBILE = ['/Game/Mobile_Trees_44/Meshes/SM_Mobile44_%d' % i for i in range(1, 11)]
CARVALHO = ['/Game/OvergrownFactoryENV/Meshes/Foliage/SM_OakTrees_01']
GV = '/Game/GV_FreeShrubsPack/Meshes/Shrubs/Wind/'
ARBUSTOS = [GV + 'Shrub_%s/GV_Vol7_Shrub_%s_full_type1%s' % (x, x, suf) for x, suf in
            (('A', ''), ('B', ''), ('C', ''), ('D', ''), ('E', '_A'), ('F', '_B'), ('G', '_C'), ('H', '_D'))]
Q = '/Game/Scene_QuarrySlate/Assets/MS/3D/'
ROCHAS = [Q + 'Qua_Sla_%s/SM_Qua_Sla_%s' % (n, n) for n in
          ('Rock_S_01', 'Rock_S_02', 'Rock_S_03', 'Rock_S_05', 'Rock_S_08', 'Rock_M_01', 'Rock_M_06',
           'Cluster_Rock_S_02', 'Cluster_Rock_M_06', 'Ledge_Rock_M_01')]
ROCHAS_GRANDES = [Q + 'Qua_Sla_%s/SM_Qua_Sla_%s' % (n, n) for n in ('Ledge_Rock_L_01', 'Ledge_Rock_M_03', 'Cluster_Rock_M_07')]


# (malhas, pesos, quantidade por bloco de 256 m com o bioma a 100 %, escala, colisão)
def mistura(*grupos):
    nomes, pesos = [], []
    for lista, peso in grupos:
        nomes += lista
        pesos += [peso] * len(lista)
    return nomes, pesos


RECEITAS = {
    'Floresta': [mistura((AMIEIRO_NEGRO, 3), (AVELEIRA, 2), (MOBILE, 1.2), (CARVALHO, 3), (CIPRESTE[:3], 1)) + (200, (0.8, 1.2), True),
                 mistura((ARBUSTOS, 1)) + (300, (0.7, 1.3), False),
                 mistura((ROCHAS, 1)) + (40, (0.6, 1.4), True)],
    'Grama': [mistura((MOBILE, 1), (CARVALHO, 2), (AMIEIRO_NEGRO, 1)) + (14, (0.85, 1.2), True),
              mistura((ARBUSTOS[:4], 1)) + (70, (0.7, 1.2), False),
              mistura((ROCHAS, 1)) + (12, (0.6, 1.3), True)],
    'Neve': [mistura((CIPRESTE, 1), (CIPRESTE_SECO, 0.2)) + (140, (0.8, 1.25), True),
             mistura((AMIEIRO, 1)) + (20, (0.7, 1.0), True),
             mistura((ROCHAS + ROCHAS_GRANDES, 1)) + (18, (0.7, 1.5), True)],
    'Sombrio': [mistura((AMIEIRO, 1)) + (45, (0.7, 1.15), True),
                mistura((ROCHAS + ROCHAS_GRANDES, 1)) + (40, (0.7, 1.6), True)],
    'Areia': [mistura((ROCHAS + ROCHAS_GRANDES, 1)) + (14, (0.7, 1.8), True)],
    'Rocha': [mistura((ROCHAS + ROCHAS_GRANDES, 1)) + (30, (0.7, 1.8), True)],
}
r = {'blocos': 0, 'instancias': 0, 'erros': []}
WPL = unreal.WorldPartitionBlueprintLibrary
g = [d.guid for d in WPL.get_actor_descs()]
if g:
    WPL.load_actors(g)
for a in EAS.get_all_level_actors():
    if a.get_actor_label().startswith('Flora8k_'):
        EAS.destroy_actor(a)
if 'limpar' not in sys.argv[1:]:
    malhas = {}
    for bioma, camadas in RECEITAS.items():
        for nomes, _, _, _, _ in camadas:
            for n in nomes:
                if n not in malhas:
                    malhas[n] = m(n)
                    if not malhas[n]:
                        r['erros'].append('malha ausente: ' + n)
    for i, cel in enumerate(C['celulas']):
        camadas = []
        for bioma, receitas in RECEITAS.items():
            w = cel['pesos'].get(bioma, 0.0)
            if w < 0.04:
                continue
            for nomes, pesos, qtd, esc, colisao in receitas:
                n = int(round(qtd * w * cel['terra']))
                if n < 1:
                    continue
                L = unreal.EZScatterLayer()
                est = [x for x in nomes if not x.startswith('SK:')]
                esq = [x for x in nomes if x.startswith('SK:')]
                L.set_editor_property('meshes', [malhas[x] for x in est])
                L.set_editor_property('skinned_meshes', [malhas[x] for x in esq])
                # pesos na ordem do espalhador: estáticas e depois as com esqueleto
                L.set_editor_property('weights', [float(pesos[nomes.index(x)]) for x in est + esq])
                L.set_editor_property('count', n)
                L.set_editor_property('scale_range', unreal.Vector2D(*esc))
                L.set_editor_property('collision', colisao)
                camadas.append(L)
        if not camadas:
            continue
        x0, y0 = cel['origem_cm']
        v = EAS.spawn_actor_from_class(unreal.EZVegetationScatter, unreal.Vector(x0, y0, 0), unreal.Rotator())
        v.set_actor_label('Flora8k_%d' % i)
        v.set_editor_property('area', unreal.Vector2D(cel['lado_cm'], cel['lado_cm']))
        v.set_editor_property('seed', cel['semente'])
        v.set_editor_property('border_width', 0.0)
        v.set_editor_property('min_height', 150.0)
        v.set_editor_property('max_slope_degrees', 32.0)
        v.set_editor_property('scatter_layers', camadas)
        v.set_editor_property('avoid_points', [unreal.Vector(px, py, 0) for px, py in cel.get('evitar_cm', [])])
        v.set_editor_property('structure_clearance', 900.0)     # meia largura do caminho + copa
        v.rebuild()
        r['blocos'] += 1
        r['instancias'] += v.get_editor_property('placed_instances')
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    r['salvo'] = salvar_mapa()
print('FLORA8K ' + json.dumps(r, ensure_ascii=False))
