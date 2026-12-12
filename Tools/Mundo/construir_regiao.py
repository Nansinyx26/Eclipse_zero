"""Constrói uma região do Eclipse Zero no mundo aberto (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/construir_regiao.py <regiao>

Fonte: Data/WebExport/runtime (WORLD_ZONES, ESTRUTURAS_ZONAS, ESTRUTURAS_INDICE, TILE), lidos do jogo original.
- Mundo único /Game/EclipseZero/Maps/L_Eclipse_Mundo (World Partition, criado do template Open World da engine).
- Zonas lado a lado na grade (r, c) do original, sem salas nem portais; tamanho da zona = tiles × TILE.
- Estruturas: GLB reduzido do original (assets/models/estruturas/<id>.glb), escala real pelo índice × escala da zona,
  posição (x, y) na zona, giro do original. Apoiadas no chão por traço vertical.
- Acampamentos (camps): inimigos que já têm Blueprint (lobo_raiz); os outros ficam no relatório.
- Início do jogador no hub da região. Idempotente: atores marcados com a tag EZ_<regiao> são recriados.
"""
import json
import math
import sys

import unreal

REGIAO = sys.argv[1] if len(sys.argv) > 1 else 'velmora'
RT = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/WebExport/runtime/'
ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/'
MUNDO = '/Game/EclipseZero/Maps/L_Eclipse_Mundo'
U = 100.0 / 34.0
TAG = 'EZ_' + REGIAO
INIMIGOS_BP = {'lobo_raiz': '/Game/EclipseZero/Characters/Enemies/LoboRaiz/BP_Enemy_LoboRaiz'}
# Variante regional do tipo-base (js/mundo/variantes.js: "lobos de raiz contam como rastejadores";
# js/mundo/aventuras.js: velmora → lobo_raiz, esporo)
VARIANTE_REGIONAL = {'velmora': {'rastejador': 'lobo_raiz'}}

EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
NIVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
rel = {'regiao': REGIAO, 'erros': [], 'sem_bp': {}}

# Posição da região no mundo (Tools/Mundo/gerar_relevo.py → Data/Mundo/layout.json): canto da grade de zonas, em cm
with open('C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Mundo/layout.json', encoding='utf-8') as _f:
    _REG = json.load(_f)['regioes'].get(REGIAO, {})
OX, OY = (_REG.get('origem_cm') or [0, 0])


def carregar_tudo():
    """World Partition: só atores carregados aparecem; carrega todos antes de apagar/recriar os desta região."""
    WPL = unreal.WorldPartitionBlueprintLibrary
    guids = [d.guid for d in WPL.get_actor_descs()]
    if guids:
        WPL.load_actors(guids)
COLOCADOS = []   # o traço até o chão ignora o que já foi colocado (senão uma árvore pousa em cima de um prédio)


def ler(nome):
    with open(RT + nome + '.json', encoding='utf-8') as f:
        return json.load(f)['valor']


ZONAS, LUGARES, INDICE, TILE = ler('WORLD_ZONES'), ler('ESTRUTURAS_ZONAS'), ler('ESTRUTURAS_INDICE'), ler('TILE')


def abrir_mundo():
    if EAL.does_asset_exist(MUNDO):
        NIVEL.load_level(MUNDO)
    else:
        NIVEL.new_level_from_template(MUNDO, '/Engine/Maps/Templates/OpenWorld')
        rel['mundo_criado'] = True
    mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    modo = EAL.load_blueprint_class('/Game/EclipseZero/Blueprints/Core/BP_EZGameMode')
    if modo:
        mundo.get_world_settings().set_editor_property('default_game_mode', modo)
    return mundo


def chao(mundo, x, y):
    """Altura do terreno em (x, y) por traço vertical; 0 se não achar."""
    try:
        hit = unreal.SystemLibrary.line_trace_single(mundo, unreal.Vector(x, y, 50000), unreal.Vector(x, y, -50000),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, COLOCADOS,
                                                     unreal.DrawDebugTrace.NONE, True)
        if isinstance(hit, tuple):
            hit = hit[-1]
        return hit.to_tuple()[4].z if hit and hit.to_tuple()[0] else 0.0
    except Exception as e:
        rel.setdefault('avisos_chao', str(e)[:120])
        return 0.0


malhas = {}


def malha(eid):
    """Importa uma vez o GLB reduzido da estrutura e devolve (StaticMesh, altura real em cm)."""
    if eid in malhas:
        return malhas[eid]
    pasta = '/Game/EclipseZero/Buildings/Estruturas/' + eid
    final = pasta + '/SM_' + eid
    if not EAL.does_asset_exist(final):
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', ORIGEM + 'assets/models/estruturas/' + eid + '.glb')
        t.set_editor_property('destination_path', pasta)
        t.set_editor_property('automated', True)
        t.set_editor_property('replace_existing', True)
        t.set_editor_property('save', True)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        for p in EAL.list_assets(pasta, recursive=True):
            if isinstance(EAL.load_asset(p), unreal.StaticMesh):
                EAL.rename_asset(p, final)
                break
    sm = EAL.load_asset(final) if EAL.does_asset_exist(final) else None
    medida = INDICE.get(eid, {})
    malhas[eid] = (sm, float(medida.get('h', 0)) * U)
    return malhas[eid]


def main():
    mundo = abrir_mundo()
    carregar_tudo()
    for a in ATORES.get_all_level_actors():
        tags = [str(t) for t in a.tags]
        # recria os atores desta região; tira o PlayerStart que vem do template Open World
        if TAG in tags or (isinstance(a, unreal.PlayerStart) and not any(t.startswith(('EZ_', 'EZC_')) for t in tags)):
            ATORES.destroy_actor(a)

    zonas = {k: z for k, z in ZONAS.items() if z.get('region') == REGIAO and z.get('r', 0) < 100 and not z.get('instancia')}
    lado = max(z.get('tiles', 15) for z in zonas.values()) * TILE * U   # célula da grade (cm)
    rel['zonas'] = len(zonas)
    rel['celula_m'] = round(lado / 100)
    colocadas = 0
    for zid, z in zonas.items():
        tam = z.get('tiles', 15) * TILE * U
        x0 = OX + z['c'] * lado + (lado - tam) / 2   # canto da zona (cm); x do original → X, y → Y
        y0 = OY + z['r'] * lado + (lado - tam) / 2
        for lugar in LUGARES.get(zid, []):
            eid, fx, fy, giro, escala = lugar[0], lugar[1], lugar[2], lugar[3], lugar[4]
            sm, altura_real = malha(eid)
            if not sm:
                rel['erros'].append('sem malha: ' + eid)
                continue
            x, y = x0 + fx * tam, y0 + fy * tam
            ator = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, 0))
            ator.static_mesh_component.set_static_mesh(sm)
            _, ext = ator.get_actor_bounds(False)
            fator = (altura_real / (ext.z * 2) if ext.z > 0 and altura_real > 0 else 1.0) * (escala or 1.0)
            ator.set_actor_scale3d(unreal.Vector(fator, fator, fator))
            # GLB olha para +Y; o giro do original é em radianos a partir da frente
            ator.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0 + math.degrees(giro or 0.0)), False)
            orig, ext = ator.get_actor_bounds(False)
            base = orig.z - ext.z
            ator.set_actor_location(unreal.Vector(x, y, chao(mundo, x, y) + (ator.get_actor_location().z - base)), False, False)
            ator.set_actor_label('%s_%s' % (zid, eid))
            COLOCADOS.append(ator)
            ator.set_editor_property('tags', [unreal.Name(TAG), unreal.Name(zid)])
            colocadas += 1

        for camp in z.get('camps') or []:
            for tipo, n in (camp.get('mobs') or {}).items():
                tipo = VARIANTE_REGIONAL.get(REGIAO, {}).get(tipo, tipo)
                bp = INIMIGOS_BP.get(tipo)
                if not bp:
                    rel['sem_bp'][tipo] = rel['sem_bp'].get(tipo, 0) + n
                    continue
                cls = EAL.load_blueprint_class(bp)
                for i in range(n):
                    x = x0 + camp['at'][0] * tam + (i - n / 2) * 150
                    y = y0 + camp['at'][1] * tam
                    inimigo = ATORES.spawn_actor_from_class(cls, unreal.Vector(x, y, chao(mundo, x, y) + 120))
                    inimigo.set_actor_label('%s_%s_%d' % (zid, tipo, i))
                    inimigo.set_editor_property('tags', [unreal.Name(TAG), unreal.Name(zid)])
                    inimigo.set_editor_property('enemy_level', int(max(0, z.get('lv', 1) - 1)))
                    rel['inimigos'] = rel.get('inimigos', 0) + 1

        # o início do jogo fica na cidade (construir_cidade.py) quando ela existe
        tem_cidade = any(isinstance(a, unreal.PlayerStart) and 'EZC_aurora' in [str(t) for t in a.tags] for a in ATORES.get_all_level_actors())
        if z.get('hub') and not tem_cidade:
            x, y = x0 + 0.5 * tam, y0 + 0.5 * tam
            inicio = ATORES.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, chao(mundo, x, y) + 120))
            inicio.set_actor_label('Inicio_' + zid)
            inicio.set_editor_property('tags', [unreal.Name(TAG)])
            rel['inicio'] = zid

    rel['estruturas'] = colocadas
    rel['modelos'] = len(malhas)
    # World Partition: cada ator é um pacote próprio; save_all_dirty_levels não salva todos
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print('RELATORIO_REGIAO ' + json.dumps(rel, ensure_ascii=False))


main()
