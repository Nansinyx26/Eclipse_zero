"""Povoa uma região já construída (roda no editor, depois de construir_regiao.py):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/povoar_regiao.py <regiao>

- Mata das zonas de floresta: kit de natureza do original (assets/models/natureza, tamanho real) com as proporções de
  js/mundo/natureza3d.js (ARVORES, BORDA, BAIXOS, ENFEITES). A quantidade por zona é da versão 3D (o original
  desenhava a mata como borda/sprites).
- Moradores (zone.npcs + persona): nome, papel, personalidade, saudações, temas, rumores, serviços e rota.
  Visual: GLB de NPC do Meshy (sem esqueleto ainda): mercador → comerciante, missões → guarda, ferreiro → ferreiro,
  bardo → Bardo, outros → camponesa/operário.
- Baús (zone.chests): células, XP e cura; modelo dos baús do original (Comum/Raro pelo valor).
- Material do terreno da floresta (material nativo; o original não tem textura de chão de floresta).
Idempotente: atores com a tag EZP_<regiao> são recriados.
"""
import json
import math
import sys
import zlib

import unreal

REGIAO = sys.argv[1] if len(sys.argv) > 1 else 'velmora'
RT = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/WebExport/runtime/'
ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/'
U = 100.0 / 34.0
TAG = 'EZP_' + REGIAO
EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rel = {'regiao': REGIAO, 'erros': []}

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

with open(RT + 'WORLD_ZONES.json', encoding='utf-8') as f:
    ZONAS = json.load(f)['valor']
with open(RT + 'ESTRUTURAS_ZONAS.json', encoding='utf-8') as f:
    LUGARES = json.load(f)['valor']
with open(RT + 'TILE.json', encoding='utf-8') as f:
    TILE = json.load(f)['valor']
with open(RT + 'WORLD_REGIONS.json', encoding='utf-8') as f:
    ORDEM = {r['id']: r.get('order', 0) for r in json.load(f)['valor']}

ARVORES = [('carvalho', 0.42), ('pinheiro', 0.33), ('betula', 0.25)]
BORDA = [('pinheiro', 0.42), ('carvalho', 0.3), ('betula', 0.18), ('rochedo', 0.1)]
BAIXOS = [('arvore_seca', 0.3), ('toco', 0.2), ('pedra_musgo', 0.3), ('rochedo', 0.2)]
ENFEITES = [('arbusto', 0.32), ('samambaia', 0.3), ('cogumelos', 0.1), ('pedra_musgo', 0.1), ('tronco_caido', 0.1), ('toco', 0.08)]


IGNORAR = []   # o traço até o chão só pode parar no terreno (não em prédio, árvore, lobo...)


def chao(mundo, x, y):
    """Altura do terreno em (x, y) (traço vertical ignorando tudo que não é Landscape); 0 se não achar."""
    try:
        hit = unreal.SystemLibrary.line_trace_single(mundo, unreal.Vector(x, y, 50000), unreal.Vector(x, y, -50000),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, IGNORAR,
                                                     unreal.DrawDebugTrace.NONE, True)
        if isinstance(hit, tuple):
            hit = hit[-1]
        return hit.to_tuple()[4].z if hit and hit.to_tuple()[0] else 0.0
    except Exception as e:
        rel.setdefault('avisos_chao', str(e)[:120])
        return 0.0


def importar(arquivo, pasta, nome):
    final = pasta + '/' + nome
    if not EAL.does_asset_exist(final):
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', arquivo)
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


def natureza(nome):
    return importar(ORIGEM + 'assets/models/natureza/%s.glb' % nome, '/Game/EclipseZero/Environments/Nature/' + nome, 'SM_' + nome)


def camada(lista, n, escala, borda=False, colisao=True):
    c = unreal.EZScatterLayer()
    c.set_editor_property('meshes', [natureza(m) for m, _ in lista])
    c.set_editor_property('weights', [w for _, w in lista])
    c.set_editor_property('count', n)
    c.set_editor_property('scale_range', unreal.Vector2D(escala[0], escala[1]))
    c.set_editor_property('border_only', borda)
    c.set_editor_property('collision', colisao)
    return c


def material_floresta():
    caminho = '/Game/EclipseZero/Materials/M_Terreno_Floresta'
    if EAL.does_asset_exist(caminho):
        return EAL.load_asset(caminho)
    mel = unreal.MaterialEditingLibrary
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Terreno_Floresta', '/Game/EclipseZero/Materials',
                                                                unreal.Material, unreal.MaterialFactoryNew())
    ruido = mel.create_material_expression(m, unreal.MaterialExpressionNoise, -600, 0)
    ruido.set_editor_property('scale', 0.0025)
    ruido.set_editor_property('output_min', 0.0)   # o ruído vai de -1 a 1: sem isto a mistura extrapola (chão rosado)
    ruido.set_editor_property('output_max', 1.0)
    musgo = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, -200)
    musgo.set_editor_property('constant', unreal.LinearColor(0.055, 0.09, 0.03, 1))
    solo = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 200)
    solo.set_editor_property('constant', unreal.LinearColor(0.11, 0.08, 0.045, 1))
    mistura = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -300, 0)
    mel.connect_material_expressions(musgo, '', mistura, 'A')
    mel.connect_material_expressions(solo, '', mistura, 'B')
    mel.connect_material_expressions(ruido, '', mistura, 'Alpha')
    mel.connect_material_property(mistura, '', unreal.MaterialProperty.MP_BASE_COLOR)
    aspereza = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 200)
    aspereza.set_editor_property('r', 0.92)
    mel.connect_material_property(aspereza, '', unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    return m


def esqueleto(ator, modelo):
    """Morador riggado (Tools/Import/retarget_moradores.py): malha com esqueleto, locomoção e as poses do rigging."""
    base = '/Game/EclipseZero/NPCs/%s/Rig/%s_rig/SkeletalMeshes/%s_rig' % (modelo, modelo, modelo)
    sk = EAL.load_asset(base) if EAL.does_asset_exist(base) else None
    bs_caminho = '/Game/EclipseZero/Animations/Retarget/%s/BS_Idle_Walk_Run_%s' % (modelo, modelo)
    bs = EAL.load_asset(bs_caminho) if EAL.does_asset_exist(bs_caminho) else None
    if not sk or not bs:
        return False
    m = ator.get_editor_property('mesh')
    m.set_skeletal_mesh_asset(sk)
    m.set_editor_property('relative_location', unreal.Vector(0.0, 0.0, -92.0))   # pés na base da cápsula
    m.set_editor_property('relative_rotation', unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))   # GLB olha para +Y
    ator.set_editor_property('locomotion_blend_space', bs)
    for prop, pose in (('sit_anim', 'sentado'), ('lie_anim', 'deitado')):
        if EAL.does_asset_exist(base + pose):
            ator.set_editor_property(prop, EAL.load_asset(base + pose))
    ator.get_editor_property('unrigged_visual').set_static_mesh(None)
    return True


def nome_modelo_npc(npc):
    p = npc.get('persona') or {}
    servicos = p.get('servicos') or []
    if npc.get('merchant'):
        nome = 'npc_comerciante'
    elif npc.get('quest'):
        nome = 'npc_guarda'
    elif 'ferreiro' in servicos:
        nome = 'npc_ferreiro'
    elif 'bardo' in (p.get('id') or ''):
        nome = 'Bardo'
    else:
        nome = 'npc_camponesa' if (npc.get('variant') or 0) % 2 == 0 else 'npc_operario'
    return nome


def modelo_npc(npc):
    nome = nome_modelo_npc(npc)
    return importar(ORIGEM + 'assets/npcs/meshy/%s.glb' % nome, '/Game/EclipseZero/NPCs/' + nome, 'SM_' + nome)


def main():
    mundo_atual = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not mundo_atual.get_path_name().startswith('/Game/EclipseZero/Maps/L_Eclipse_Mundo'):
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/EclipseZero/Maps/L_Eclipse_Mundo')
    carregar_tudo()
    for a in ATORES.get_all_level_actors():
        if TAG in [str(t) for t in a.tags]:
            ATORES.destroy_actor(a)
    zonas = {k: z for k, z in ZONAS.items() if z.get('region') == REGIAO and z.get('r', 0) < 100 and not z.get('instancia')}
    lado = max(z.get('tiles', 15) for z in zonas.values()) * TILE * U
    mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    IGNORAR[:] = [a for a in ATORES.get_all_level_actors() if not a.get_class().get_name().startswith('Landscape')]

    # Terreno
    for a in ATORES.get_all_level_actors():
        if a.get_class().get_name() == 'Landscape':
            a.set_editor_property('landscape_material', material_floresta())
            rel['terreno'] = 'M_Terreno_Floresta'

    bau_comum = importar(ORIGEM + 'assets/baús/Bau_Comun.glb', '/Game/EclipseZero/Environments/Props/Chests/Comum', 'SM_Bau_Comum')
    bau_raro = importar(ORIGEM + 'assets/baús/Bau_Raro.glb', '/Game/EclipseZero/Environments/Props/Chests/Raro', 'SM_Bau_Raro')
    n_npcs = n_baus = n_veg = 0
    for zid, z in zonas.items():
        tam = z.get('tiles', 15) * TILE * U
        x0 = OX + z['c'] * lado + (lado - tam) / 2
        y0 = OY + z['r'] * lado + (lado - tam) / 2

        def pos(at, dz=0.0, solo=False):
            x, y = x0 + at[0] * tam, y0 + at[1] * tam
            return unreal.Vector(x, y, dz + (chao(mundo, x, y) if solo else 0.0))

        if z.get('theme') == 'floresta':
            veg = ATORES.spawn_actor_from_class(unreal.EZVegetationScatter, unreal.Vector(x0, y0, 0))
            veg.set_actor_label('%s_mata' % zid)
            veg.set_editor_property('tags', [unreal.Name(TAG), unreal.Name(zid)])
            veg.set_editor_property('area', unreal.Vector2D(tam, tam))
            veg.set_editor_property('seed', zlib.crc32(zid.encode()) & 0x7fffffff)
            veg.set_editor_property('avoid_points', [pos(l[1:3]) for l in LUGARES.get(zid, [])]
                                    + [pos(n['at']) for n in z.get('npcs') or []] + [pos(c['at']) for c in z.get('chests') or []])
            veg.set_editor_property('scatter_layers', [
                camada(ARVORES, 34, (0.85, 1.25)), camada(BORDA, 70, (0.9, 1.35), borda=True),
                camada(BAIXOS, 18, (0.8, 1.2)), camada(ENFEITES, 140, (0.8, 1.3), colisao=False)])
            veg.rebuild()
            IGNORAR.append(veg)
            n_veg += veg.get_editor_property('placed_instances')

        for i, b in enumerate(z.get('chests') or []):
            bau = ATORES.spawn_actor_from_class(unreal.EZChest, pos(b['at'], 0, True))
            sm = bau_raro if b.get('cells', 0) >= 25 else bau_comum
            bau.get_editor_property('mesh').set_static_mesh(sm)
            _, ext = bau.get_actor_bounds(False)
            if ext.z > 0:
                f = 45.0 / ext.z   # baú com ~90 cm de altura (os GLB do Meshy vêm normalizados)
                bau.set_actor_scale3d(unreal.Vector(f, f, f))
            bau.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0), False)
            o, ext = bau.get_actor_bounds(False)
            loc = bau.get_actor_location()
            bau.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z - (o.z - ext.z)), False, False)
            bau.set_editor_property('chest_id', '%s_%d' % (zid, i))
            bau.set_editor_property('cells', int(b.get('cells', 10)))
            bau.set_editor_property('xp', int(b.get('xp', 20)))
            bau.set_editor_property('heal', bool(b.get('heal')))
            bau.set_actor_label('%s_bau_%d' % (zid, i))
            bau.set_editor_property('tags', [unreal.Name(TAG), unreal.Name(zid)])
            n_baus += 1

        for npc in z.get('npcs') or []:
            p = npc.get('persona') or {}
            ator = ATORES.spawn_actor_from_class(unreal.EZNpcCharacter, pos(npc['at'], 100, True),
                                                 unreal.Rotator(roll=0.0, pitch=0.0, yaw=math.degrees(npc.get('facing') or 0.0)))
            ator.set_editor_property('npc_id', p.get('chave') or '%s:%s' % (zid, npc.get('name')))
            ator.set_editor_property('npc_name', npc.get('name') or '')
            ator.set_editor_property('npc_role', p.get('papel') or ('Mercador' if npc.get('merchant') else ''))
            ator.set_editor_property('personality', p.get('personalidade') or '')
            ator.set_editor_property('greetings', p.get('ola') or npc.get('lines') or [])
            topicos = []
            for t in p.get('temas') or []:
                tp = unreal.EZDialogueTopic()
                tp.set_editor_property('question', t[0])
                tp.set_editor_property('answer', t[1])
                topicos.append(tp)
            if not topicos and npc.get('lines'):
                tp = unreal.EZDialogueTopic()
                tp.set_editor_property('question', 'O que você tem a dizer?')
                tp.set_editor_property('answer', ' '.join(npc['lines']))
                topicos.append(tp)
            ator.set_editor_property('topics', topicos)
            ator.set_editor_property('rumors', [r.get('txt', '') for r in p.get('rumores') or [] if isinstance(r, dict)])
            ator.set_editor_property('merchant', bool(npc.get('merchant')))
            ator.set_editor_property('region', REGIAO)
            ator.set_editor_property('zone_level', int(z.get('lv', 1)))
            ator.set_editor_property('region_order', int(ORDEM.get(REGIAO, 0)))
            ator.set_editor_property('quest_giver', bool(npc.get('quest')))
            ator.set_editor_property('services', p.get('servicos') or [])
            ator.set_editor_property('route', [pos(r, 100, True) for r in p.get('rota') or []])
            visual = ator.get_editor_property('unrigged_visual')
            sm = None if esqueleto(ator, nome_modelo_npc(npc)) else modelo_npc(npc)
            if sm:
                visual.set_static_mesh(sm)
                visual.set_editor_property('relative_rotation', unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
            ator.set_actor_label('%s_%s' % (zid, (npc.get('name') or 'npc').replace(' ', '_')))
            ator.set_editor_property('tags', [unreal.Name(TAG), unreal.Name(zid)])
            n_npcs += 1

    rel.update({'zonas': len(zonas), 'vegetacao_instancias': n_veg, 'baus': n_baus, 'npcs': n_npcs})
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print('RELATORIO_POVOAR ' + json.dumps(rel, ensure_ascii=False))


main()
