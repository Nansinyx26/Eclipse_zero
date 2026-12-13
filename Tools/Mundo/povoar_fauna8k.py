"""Fauna do mundo expandido (roda no editor, mapa L_Eclipse_Mundo_8k):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/povoar_fauna8k.py [limpar]
Animais do original (/Game/EclipseZero/Characters/Fauna, Tools/Mundo/importar_fauna.py) como AEZFaunaCharacter
('Fauna8k_<n>'), em grupos por bioma pelos blocos de Data/Mundo8k/flora_celulas.json:
campos -> rebanhos de ovelhas/cabras e cavalos; floresta -> raposas e matilhas de lobo-cinzento; neve -> cães-da-neve;
arredores das cidades -> galinhas, cães e gatos. Presas fogem do jogador.
Escala por espécie: os GLB do Meshy vêm todos com ~1,9 m de comprimento; ESCALA dá o tamanho real aproximado.
Determinístico (semente fixa). 'limpar' só apaga. Imprime FAUNA8K {json}.
"""
import json
import math
import random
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
F = '/Game/EclipseZero/Characters/Fauna/'
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
C = json.load(open(_DADOS + 'flora_celulas.json', encoding='utf-8'))
L = json.load(open(_DADOS + 'layout.json', encoding='utf-8'))
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
# espécie: (escala, velocidade andando, correndo, raio de fuga, variações de parado)
ESPECIE = {
    'ovelha': (0.55, 90, 520, 900, ['comer', 'sentar']), 'cabra': (0.47, 100, 560, 900, ['comer', 'sentar']),
    'galinha': (0.22, 60, 320, 500, ['comer', 'sentar']), 'galinha_preta': (0.22, 60, 320, 500, ['comer', 'sentar']),
    'galinha_ruiva': (0.22, 60, 320, 500, ['comer', 'sentar']), 'cavalo': (1.25, 140, 900, 1100, ['comer']),
    'cavalo_negro': (1.25, 140, 900, 1100, ['comer']), 'cavalo_tordilho': (1.25, 140, 900, 1100, ['comer']),
    'raposa': (0.6, 110, 700, 1200, ['sentar', 'dormir']), 'lobo_cinzento': (0.85, 130, 750, 0, ['sentar', 'uivar']),
    'beagle': (0.5, 110, 600, 0, ['sentar', 'brincar']), 'cao_pequeno': (0.4, 100, 550, 0, ['sentar', 'brincar']),
    'gato_malhado': (0.45, 80, 600, 700, ['sentar', 'dormir']), 'cao_neve': (0.65, 120, 700, 0, ['sentar', 'uivar']),
}
r = {'animais': 0, 'grupos': {}, 'erros': []}
WPL = unreal.WorldPartitionBlueprintLibrary
g = [d.guid for d in WPL.get_actor_descs()]
if g:
    WPL.load_actors(g)
for a in EAS.get_all_level_actors():
    if a.get_actor_label().startswith('Fauna8k_'):
        EAS.destroy_actor(a)

CACHE = {}


def especie(n):
    if n in CACHE:
        return CACHE[n]
    sk = EAL.load_asset('%s%s/%s/SkeletalMeshes/corpo' % (F, n, n))
    anims = {}
    for c in EAL.list_assets(F + n, recursive=True):
        a = EAL.load_asset(c)
        if isinstance(a, unreal.AnimSequence):
            nome = a.get_name()
            chave = nome[len(n):] if nome.startswith(n) else nome
            anims[chave] = a
    CACHE[n] = (sk, anims)
    return CACHE[n]


def chao(x, y):
    hit = unreal.SystemLibrary.line_trace_single(mundo, unreal.Vector(x, y, 100000), unreal.Vector(x, y, -10000),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    if not t or not t[0]:
        return None
    ator = t[9] if len(t) > 9 else None
    if ator and 'Landscape' not in ator.get_class().get_name():
        return None                                    # água, árvore etc.
    return t[4].z


def criar(n, x, y, raio_casa):
    sk, anims = especie(n)
    esc, andar, correr, fuga, variacoes = ESPECIE[n]
    z = chao(x, y)
    if sk is None or z is None or z < 150:
        return False
    b = sk.get_bounds()
    meia = max(b.box_extent.z * esc, 12.0)
    raio = max(b.box_extent.x * esc * 1.1, 10.0)
    a = EAS.spawn_actor_from_class(unreal.EZFaunaCharacter, unreal.Vector(x, y, z + meia + 5), unreal.Rotator(0, 0, random.uniform(0, 360)))
    if not a:
        return False
    r['animais'] += 1
    a.set_actor_label('Fauna8k_%d' % r['animais'])
    a.capsule_component.set_capsule_size(raio, meia)
    m = a.mesh
    m.set_skeletal_mesh_asset(sk)
    m.set_relative_scale3d(unreal.Vector(esc, esc, esc))
    a.set_editor_property('animations', anims)
    a.set_editor_property('idle_variants', [v for v in variacoes if v in anims])
    a.set_editor_property('home_radius', raio_casa)
    a.set_editor_property('walk_speed', float(andar))
    a.set_editor_property('run_speed', float(correr))
    a.set_editor_property('flee_radius', float(fuga))
    a.set_editor_property('mesh_yaw_offset', -90.0)
    return True


def grupo(nomes, qtd, cx, cy, espalho, raio_casa):
    feitos = 0
    for _ in range(qtd):
        n = random.choice(nomes)
        if criar(n, cx + random.uniform(-espalho, espalho), cy + random.uniform(-espalho, espalho), raio_casa):
            feitos += 1
    chave = nomes[0]
    r['grupos'][chave] = r['grupos'].get(chave, 0) + feitos


if 'limpar' not in sys.argv[1:]:
    random.seed(20261122)
    cidades = [A for A in L['regioes'].values() if A.get('chao') == 'plano']
    for cel in C['celulas']:
        w = cel['pesos']
        x0, y0 = cel['origem_cm']
        cx, cy = x0 + cel['lado_cm'] / 2, y0 + cel['lado_cm'] / 2
        perto = min(math.dist((cx / 100, cy / 100), A['centro']) - max(A['tam']) / 2 for A in cidades)
        if perto < 350 and random.random() < 0.45:
            grupo(['galinha', 'galinha_preta', 'galinha_ruiva'], random.randint(3, 6), cx, cy, 1200, 1500)
            if random.random() < 0.6:
                grupo(['beagle', 'cao_pequeno', 'gato_malhado'], random.randint(1, 2), cx, cy, 1500, 2500)
        if w.get('Grama', 0) > 0.4:
            s = random.random()
            if s < 0.12:
                grupo(['ovelha'], random.randint(4, 7), cx, cy, 1500, 3500)
            elif s < 0.20:
                grupo(['cabra'], random.randint(3, 5), cx, cy, 1500, 3500)
            elif s < 0.26:
                grupo(['cavalo', 'cavalo_negro', 'cavalo_tordilho'], random.randint(2, 4), cx, cy, 2000, 5000)
        if w.get('Floresta', 0) > 0.35:
            s = random.random()
            if s < 0.10:
                grupo(['raposa'], random.randint(1, 2), cx, cy, 1500, 4000)
            elif s < 0.16:
                grupo(['lobo_cinzento'], random.randint(2, 4), cx, cy, 1200, 6000)
        if w.get('Neve', 0) > 0.3 and random.random() < 0.12:
            grupo(['cao_neve'], random.randint(1, 3), cx, cy, 1200, 5000)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    r['salvo'] = salvar_mapa()
print('FAUNA8K ' + json.dumps(r, ensure_ascii=False))
