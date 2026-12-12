"""Constrói o Refúgio da Aurora (cidade principal) no mundo aberto (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/construir_cidade.py

Fonte (lida do jogo original rodando, Data/WebExport/runtime): CIDADE, BAIRRO, ROTINA, CONVERSAS, RESMUNGOS,
WORLD_ZONES (aurora, aurora_bairro, aurora_<interior>), ESTRUTURAS_INDICE, TILE.
- PRAÇA (zona 'aurora', js/mundo/cidade.js): os 8 distritos nas fachadas norte e oeste, montados por caixas como o
  original faz em 3D (Cidade.modelo3D: parede, telhado, porta, luz da porta, janelas acesas, letreiro), a torre da
  Aurora, os anéis da praça, a Chama, as ruas, os postes, as estações e bancas com os GLB do original, as muralhas.
- BAIRRO DA MURALHA ('aurora_bairro', js/mundo/bairro.js): os 7 prédios do kit de arquitetura do original
  (assets/models/arquitetura, feitos no Blender em metros), lampiões nos vãos e os objetos da rua (BAIRRO_RUA).
- INTERIORES (BAIRRO_INTERIORES): taverna, hospedaria, conselho, quartel e viveiro, com a mobília do kit, luzes e
  as portas (Entrar/Sair). Ficam 60 m abaixo do bairro (como as salas próprias do original).
- MORADORES: praça, bairro e interiores, com persona, falas, serviços e a AGENDA por hora (ROTINA + CONVERSAS).
- Início do jogo na praça (o Mercado Afundado de Carmesin, início do original, ainda não existe).
Idempotente: atores com a tag EZC_aurora são recriados.
"""
import colorsys
import json
import math

import unreal

RT = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/WebExport/runtime/'
ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/'
U = 100.0 / 34.0          # 34 unidades do original = 1 m
TAG = 'EZC_aurora'
EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rel = {'erros': [], 'blocos': 0, 'modelos': 0, 'portas': 0, 'moradores': 0, 'luzes': 0}


def ler(nome):
    with open(RT + nome + '.json', encoding='utf-8') as f:
        return json.load(f)['valor']


ZONAS, CID, BAI = ler('WORLD_ZONES'), ler('CIDADE'), ler('BAIRRO')
ROTINA, CONVERSAS, RESMUNGOS = ler('ROTINA'), ler('CONVERSAS'), ler('RESMUNGOS')
INDICE, TILE = ler('ESTRUTURAS_INDICE'), ler('TILE')
MARCAS = {}
for _id in ('taverna', 'quartel', 'conselho', 'hospedaria', 'casa_a', 'casa_b', 'casa_c'):
    with open(ORIGEM + 'assets/models/arquitetura/%s.json' % _id, encoding='utf-8') as f:
        MARCAS[_id] = json.load(f)

# ------------------------------------------------------------------ layout (cm)
# Lugar provisório no vale plano do terreno atual, ao norte de Velmora (o mapa-múndi do original põe a Aurora a
# leste de Velmora, entre Carmesin e Nexus: a posição final vem com o terreno do mundo inteiro).
LADO_P = ZONAS['aurora']['tiles'] * TILE * U            # praça: 30 tiles = 49,4 m
LADO_B = ZONAS['aurora_bairro']['tiles'] * TILE * U     # bairro: 28 tiles = 46,1 m
PRACA = (12000.0, -26000.0)
BAIRRO = (PRACA[0] + LADO_P + 1000.0, PRACA[1] + 400.0 - LADO_B)   # a leste, do outro lado da rua da passagem
Z_INT = -6000.0                                                    # piso dos interiores
INTERIOR_IDS = [B['interior'] for B in BAI['predios'] if B.get('interior')]   # (o pub de Metrópole também está na lista do original)
ORIGENS = {'aurora': (PRACA[0], PRACA[1]), 'aurora_bairro': (BAIRRO[0], BAIRRO[1])}
for _k, _zid in enumerate(INTERIOR_IDS):
    ORIGENS[_zid] = (BAIRRO[0] + _k * 4000.0 - 4000.0, BAIRRO[1] + 1000.0)   # 40 m entre as salas: uma não aparece na vista da outra


def lado(zid):
    return ZONAS[zid]['tiles'] * TILE * U


def base_z(zid):
    return Z_INT if zid in INTERIOR_IDS else CHAO


def pt(zid, fx, fy, dz=0.0):
    """Fração (fx, fy) da zona → ponto do mundo; z = piso da zona + dz."""
    o, s = ORIGENS[zid], lado(zid)
    return unreal.Vector(o[0] + fx * s, o[1] + fy * s, base_z(zid) + dz)


def un(zid, x, y, dz=0.0):
    """Coordenadas do original em unidades da zona → mundo."""
    return pt(zid, x / (ZONAS[zid]['tiles'] * TILE), y / (ZONAS[zid]['tiles'] * TILE), dz)


# ------------------------------------------------------------------ cores
def cor_hex(h, k=1.0):
    h = h.lstrip('#')
    rgb = [int(h[i:i + 2], 16) / 255.0 * k for i in (0, 2, 4)]
    return lin(rgb)


def cor_rgb(texto, k=1.0):
    return lin([min(1.0, int(v) / 255.0 * k) for v in texto.split(',')])


def cor_hsl(h, s, l):
    return lin(colorsys.hls_to_rgb(h / 360.0, l / 100.0, s / 100.0))


def lin(rgb):
    return unreal.LinearColor(*[pow(max(0.0, min(1.0, c)), 2.2) for c in rgb], 1.0)


# ------------------------------------------------------------------ ativos
def importar(arquivo, pasta, nome, complexa=False):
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
    sm = EAL.load_asset(final) if EAL.does_asset_exist(final) else None
    if sm and complexa:
        bs = sm.get_editor_property('body_setup')
        if bs and bs.get_editor_property('collision_trace_flag') != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
            bs.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            EAL.save_loaded_asset(sm, False)
    if not sm:
        rel['erros'].append('sem malha: ' + arquivo)
    return sm


def kit(eid):
    """Kit de arquitetura do original (Blender, metros: tamanho real)."""
    return importar(ORIGEM + 'assets/models/arquitetura/%s.glb' % eid, '/Game/EclipseZero/Buildings/Arquitetura/' + eid, 'SM_' + eid, True)


def natureza(eid):
    return importar(ORIGEM + 'assets/models/natureza/%s.glb' % eid, '/Game/EclipseZero/Environments/Nature/' + eid, 'SM_' + eid, True)


def estrutura(eid):
    """Estrutura do Meshy (normalizada): a altura real vem do ESTRUTURAS_INDICE."""
    sm = importar(ORIGEM + 'assets/models/estruturas/%s.glb' % eid, '/Game/EclipseZero/Buildings/Estruturas/' + eid, 'SM_' + eid, True)
    return sm, float(INDICE.get(eid, {}).get('h', 0)) * U


def malha_obj(eid):
    import os
    if os.path.exists(ORIGEM + 'assets/models/arquitetura/%s.glb' % eid):
        return kit(eid), 0.0
    if os.path.exists(ORIGEM + 'assets/models/natureza/%s.glb' % eid):
        return natureza(eid), 0.0
    return estrutura(eid)


def material_cor():
    caminho = '/Game/EclipseZero/Materials/M_EZCor'
    if EAL.does_asset_exist(caminho):
        return EAL.load_asset(caminho)
    mel = unreal.MaterialEditingLibrary
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_EZCor', '/Game/EclipseZero/Materials', unreal.Material, unreal.MaterialFactoryNew())
    cor = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 0)
    cor.set_editor_property('parameter_name', 'Cor')
    cor.set_editor_property('use_custom_primitive_data', True)
    cor.set_editor_property('primitive_data_index', 0)
    brilho = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 250)
    brilho.set_editor_property('parameter_name', 'Brilho')
    brilho.set_editor_property('use_custom_primitive_data', True)
    brilho.set_editor_property('primitive_data_index', 4)
    escala = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 400)
    escala.set_editor_property('r', 12.0)   # brilho 1 = luz de porta/janela acesa
    mult = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
    mel.connect_material_expressions(cor, '', mult, 'A')
    mel.connect_material_expressions(brilho, '', mult, 'B')
    mult2 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -100, 250)
    mel.connect_material_expressions(mult, '', mult2, 'A')
    mel.connect_material_expressions(escala, '', mult2, 'B')
    mel.connect_material_property(cor, '', unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(mult2, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    asp = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, 450)
    asp.set_editor_property('r', 0.85)
    mel.connect_material_property(asp, '', unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    return m


# ------------------------------------------------------------------ atores
def marcar(a, rotulo, zid):
    a.set_actor_label(rotulo)
    a.set_editor_property('tags', [unreal.Name(TAG), unreal.Name(zid)])


def caixa(cx, cy, cz, sx, sy, sz, cor, brilho=0.0, yaw=0.0, colisao=True, cilindro=False, teto=False, tecido=False):
    b = unreal.EZCityBox()
    b.set_editor_property('center', unreal.Vector(cx, cy, cz))
    b.set_editor_property('size', unreal.Vector(sx, sy, sz))
    b.set_editor_property('yaw', yaw)
    b.set_editor_property('color', cor)
    b.set_editor_property('glow', brilho)
    b.set_editor_property('collision', colisao)
    b.set_editor_property('cylinder', cilindro)
    b.set_editor_property('ceiling', teto)
    b.set_editor_property('cloth', tecido)     # bandeira: tremula com o vento (ClothMaterial do bloco)
    return b


def luz(x, y, z, cor, cd=30.0, raio=900.0, sombra=False):
    l = unreal.EZCityLight()
    l.set_editor_property('location', unreal.Vector(x, y, z))
    l.set_editor_property('color', cor)
    l.set_editor_property('intensity', cd)
    l.set_editor_property('radius', raio)
    l.set_editor_property('shadows', sombra)
    rel['luzes'] += 1
    return l


def letreiro(texto, x, y, z, yaw, tam=40.0, cor=None):
    s = unreal.EZCitySign()
    s.set_editor_property('text', texto)
    s.set_editor_property('location', unreal.Vector(x, y, z))
    s.set_editor_property('yaw', yaw)
    s.set_editor_property('size', tam)
    s.set_editor_property('color', cor or unreal.LinearColor(1.0, 0.85, 0.55, 1.0))
    return s


def bloco(rotulo, zid, origem, caixas, luzes=(), letreiros=()):
    a = ATORES.spawn_actor_from_class(unreal.EZCityBlock, origem)
    a.set_editor_property('base_material', MAT)
    if unreal.EditorAssetLibrary.does_asset_exist('/Game/EclipseZero/Clima/MI_EZCor_Tecido'):   # Tools/Clima/clima_bandeiras.py
        a.set_editor_property('cloth_material', unreal.EditorAssetLibrary.load_asset('/Game/EclipseZero/Clima/MI_EZCor_Tecido'))
    a.set_editor_property('boxes', list(caixas))
    a.set_editor_property('lights', list(luzes))
    a.set_editor_property('signs', list(letreiros))
    a.rebuild()
    marcar(a, rotulo, zid)
    rel['blocos'] += 1
    return a


def objeto(eid, zid, local, giro, escala=1.0, rotulo=None):
    """GLB do original no chão: frente do GLB em +Y (Interchange) → yaw = giro − 90°."""
    sm, altura = malha_obj(eid)
    if not sm:
        return None
    a = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, local)
    a.static_mesh_component.set_static_mesh(sm)
    f = escala
    if altura > 0:
        b = sm.get_bounding_box()
        f = altura / max(1.0, b.max.z - b.min.z) * escala
    a.set_actor_scale3d(unreal.Vector(f, f, f))
    a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=math.degrees(giro or 0.0) - 90.0), False)
    o, e = a.get_actor_bounds(False)
    a.set_actor_location(unreal.Vector(local.x, local.y, local.z + (a.get_actor_location().z - (o.z - e.z))), False, False)
    marcar(a, rotulo or '%s_%s' % (zid, eid), zid)
    rel['modelos'] += 1
    return a


def porta(rotulo, zid, local, nome, verbo, destino, yaw_destino, destino_id='', fechada=''):
    d = ATORES.spawn_actor_from_class(unreal.EZDoor, local)
    d.set_editor_property('label', nome)
    d.set_editor_property('verb', verbo)
    d.set_editor_property('destination', destino)
    d.set_editor_property('destination_yaw', yaw_destino)
    d.set_editor_property('destination_id', destino_id)
    d.set_editor_property('locked_line', fechada)
    marcar(d, rotulo, zid)
    rel['portas'] += 1
    return d


# ------------------------------------------------------------------ chão
IGNORAR = []


def chao_em(x, y):
    mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    hit = unreal.SystemLibrary.line_trace_single(mundo, unreal.Vector(x, y, 50000), unreal.Vector(x, y, -50000),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, IGNORAR,
                                                 unreal.DrawDebugTrace.NONE, True)
    if isinstance(hit, tuple):
        hit = hit[-1]
    t = hit.to_tuple()
    return t[4].z if t[0] else 0.0


# ------------------------------------------------------------------ praça
def construir_praca():
    W = LADO_P
    RX = CID['recuo'] * U
    ox, oy = PRACA
    z0 = CHAO
    tema_piso = cor_hsl(218, 12, 19)
    pedra = cor_hsl(220, 14, 24)
    cx, cy = 0.42 * W, 0.42 * W
    caixas = [caixa(W / 2, W / 2, -5, W + 200, W + 200, 10, tema_piso)]
    # anéis de pedra em volta da Chama
    for k in range(5, 0, -1):
        r = (46 + k * 34) * U
        caixas.append(caixa(cx, cy, 0.5 + (6 - k) * 0.6, 2 * r, 2 * r, 1 + (6 - k) * 1.2, cor_hex('#3a3646' if k % 2 else '#2a2836'), cilindro=True, colisao=False))
    # ruas até as saídas (faixas claras do original)
    for x1, y1 in ((0.5 * W, W), (W, 0.55 * W), (0.6 * W, RX), (RX, 0.55 * W)):
        dx, dy = x1 - cx, y1 - cy
        L = math.hypot(dx, dy)
        caixas.append(caixa((cx + x1) / 2, (cy + y1) / 2, 1.5, L, 240, 3, cor_hex('#4a4656'), yaw=math.degrees(math.atan2(dy, dx)), colisao=False))
    # muralhas: norte, oeste e leste (com a passagem para o bairro a 0,17 e a saída para as regiões a 0,55);
    # o sul fica aberto (a rua que desce até Carmesin)
    H, E = 650, 120
    caixas.append(caixa(W / 2, -E / 2, H / 2, W + 2 * E, E, H, pedra))
    caixas.append(caixa(-E / 2, W / 2, H / 2, E, W, H, pedra))
    vaos = sorted([(0.17 * W - 300, 0.17 * W + 300), (0.55 * W - 400, 0.55 * W + 400)])
    y = 0.0
    for a, b in vaos + [(W, W)]:
        if a > y:
            caixas.append(caixa(W + E / 2, (y + a) / 2, H / 2, E, a - y, H, pedra))
        y = b
    luzes, letreiros = [], []
    # torre da Aurora (canto) com a luz no alto
    caixas.append(caixa(RX / 2, RX / 2, 300 * U / 2, RX, RX, 300 * U, cor_hex('#2c2a3a')))
    caixas.append(caixa(RX / 2, RX / 2, 303 * U, RX + 8 * U, RX + 8 * U, 6 * U, cor_hex('#15141e')))
    for k in range(6):
        caixas.append(caixa(RX + 2, RX * 0.5, (41 + k * 42) * U, 4, RX * 0.6, 22 * U, cor_hex('#14121e')))
    caixas.append(caixa(RX / 2, RX / 2, 318 * U, 18 * U, 18 * U, 18 * U, cor_hex('#ffd08a'), 1.5, colisao=False))
    luzes.append(luz(RX / 2, RX / 2, 318 * U, cor_hex('#ffd08a'), 120, 2500))
    bloco('aurora_praca', 'aurora', unreal.Vector(ox, oy, z0), caixas, luzes)

    # distritos (fachadas)
    for B in CID['predios']:
        if B['lado'] == 'N':
            x0, x1, y0, y1 = max(RX, B['a'] * W), B['b'] * W, 0.0, RX
        else:
            x0, x1, y0, y1 = 0.0, RX, max(RX, B['a'] * W), B['b'] * W
        Hh = B['h'] * U
        oeste = B['lado'] == 'W'
        L = (y1 - y0) if oeste else (x1 - x0)
        cxb, cyb = (x0 + x1) / 2, (y0 + y1) / 2
        luzc = B['luz']
        cs = [caixa(cxb, cyb, Hh / 2, x1 - x0, y1 - y0, Hh, cor_hex(B['parede'])),
              caixa(cxb, cyb, Hh + 3 * U, x1 - x0 + 8 * U, y1 - y0 + 8 * U, 6 * U, cor_hex(B['telhado']))]
        fx, fy = (x1 + 1, cyb) if oeste else (cxb, y1 + 1)
        cs.append(caixa(fx, fy, 32 * U, 2 if oeste else 64 * U, 64 * U if oeste else 2, 64 * U, cor_hex('#0e0a08')))
        cs.append(caixa(fx + (2 if oeste else 0), fy + (0 if oeste else 2), 28 * U, 1 if oeste else 52 * U, 52 * U if oeste else 1, 52 * U, cor_rgb(luzc, 0.35), 1.0, colisao=False))
        for r in range(int((B['h'] - 90) // 38)):
            for u in (0.18, 0.32, 0.68, 0.82):
                px, py = (x1 + 1.5, y0 + L * u) if oeste else (x0 + L * u, y1 + 1.5)
                cs.append(caixa(px, py, (103 + r * 38) * U, 1 if oeste else 14 * U, 14 * U if oeste else 1, 20 * U, cor_rgb(luzc, 0.7), 0.9, colisao=False))
        cs.append(caixa(fx + (3 if oeste else 0), fy + (0 if oeste else 3), 100 * U, 1 if oeste else 120 * U, 120 * U if oeste else 1, 16 * U, cor_rgb(luzc), 1.0, colisao=False))
        if B.get('chamine'):
            cs.append(caixa(x0 + (x1 - x0) * 0.25, cyb, Hh + 60 * U / 2, 22 * U, 22 * U, 60 * U, cor_hex('#2a1f1a')))
        if B.get('antena'):
            cs.append(caixa(cxb, cyb, Hh + 90 * U / 2, 4 * U, 4 * U, 90 * U, cor_hex('#9ab0c8'), cilindro=True))
            cs.append(caixa(cxb, cyb, Hh + 92 * U, 6 * U, 6 * U, 6 * U, cor_rgb(luzc), 1.5, colisao=False))
        if B.get('bandeiras'):
            for u in (0.2, 0.8):
                bx, by = (x1 + 6 * U, y0 + L * u) if oeste else (x0 + L * u, y1 + 6 * U)
                cs.append(caixa(bx, by, Hh - 40 * U, 2 * U if oeste else 30 * U, 30 * U if oeste else 2 * U, 60 * U, cor_hex('#7a2a2a'), colisao=False, tecido=True))
        if B.get('listras'):
            cs.append(caixa(fx + (2 if oeste else 0), fy + (0 if oeste else 2), 8 * U, 1 if oeste else L * 0.9, L * 0.9 if oeste else 1, 6 * U, cor_hex('#d8b030'), 0.3, colisao=False))
        yaw_txt = 0.0 if oeste else 90.0   # o texto olha para a rua (+X no oeste, +Y no norte)
        sx, sy = (fx + 6, fy) if oeste else (fx, fy + 6)
        letr = [letreiro(B['nome'], sx, sy, 100 * U, yaw_txt, 34)]
        lz = [luz(fx + (60 if oeste else 0), fy + (0 if oeste else 60), 50 * U, cor_rgb(luzc), 40, 1100)]
        bloco('aurora_distrito_' + B['id'], 'aurora', unreal.Vector(ox, oy, z0), cs, lz, letr)
        # a estação do distrito (GLB do original), ao lado da porta
        est = CID['glb'].get(B['est'])
        if est and est in INDICE:
            r = INDICE[est]['r']
            dx, dy = (0, 1) if oeste else (1, 0)
            gx, gy = (fx / U + dx * (r + 58) + (46 if oeste else 0)) * U, (fy / U + dy * (r + 58) + (0 if oeste else 46)) * U
            objeto(est, 'aurora', unreal.Vector(ox + gx, oy + gy, z0), 0.0 if oeste else math.pi / 2, rotulo='aurora_estacao_' + B['est'])

    # a Chama da Aurora (monumento): pedestal e chama acesa
    bloco('aurora_chama', 'aurora', unreal.Vector(ox + cx, oy + cy, z0), [
        caixa(0, 0, 40 * U / 2, 70 * U, 70 * U, 40 * U, cor_hex('#3a3646'), cilindro=True),
        caixa(0, 0, 40 * U + 30 * U, 18 * U, 18 * U, 60 * U, cor_hex('#ffb060'), 2.0, cilindro=True, colisao=False)],
        [luz(0, 0, 90 * U, cor_hex('#ffb060'), 160, 2600, True)])
    # bancas do mercado (GLB do original atrás do ponto da banca)
    for k, b in enumerate(CID['bancas']):
        eid = CID['glb']['banca'][k % len(CID['glb']['banca'])]
        r = INDICE.get(eid, {}).get('r', 60)
        objeto(eid, 'aurora', pt('aurora', b['at'][0], b['at'][1] - (r + 58) / (ZONAS['aurora']['tiles'] * TILE)), math.pi / 2, rotulo='aurora_banca_%d' % k)
    # postes de rua: 8 em volta da praça e 4 nas ruas (o lampião do kit no lugar do poste desenhado)
    postes = [(cx / U + math.cos(k / 8 * 2 * math.pi + 0.39) * 262, cy / U + math.sin(k / 8 * 2 * math.pi + 0.39) * 262) for k in range(8)]
    postes += [(W / U * fx_, W / U * fy_) for fx_, fy_ in ((0.47, 0.86), (0.86, 0.52), (0.56, 0.3), (0.28, 0.55))]
    for i, (x, y) in enumerate(postes):
        lamp(un('aurora', x, y), 'aurora', 'aurora_poste_%d' % i)


def lamp(local, zid, rotulo):
    a = objeto('lampiao_rua', zid, local, 0.0, rotulo=rotulo)
    if a:
        o, e = a.get_actor_bounds(False)
        bloco(rotulo + '_luz', zid, unreal.Vector(local.x, local.y, o.z + e.z - 40), [], [luz(0, 0, 0, cor_hex('#ffe2b0'), 25, 1200)])


# ------------------------------------------------------------------ bairro
def medidas(B):
    return BAI['medidas'][B['id']]   # [fundo, largura] em unidades


def ao_longo():
    out, vaos = {}, {'N': [], 'W': []}
    R = ZONAS['aurora_bairro']['tiles'] * TILE
    for ld in ('N', 'W'):
        Bs = [B for B in BAI['predios'] if B['lado'] == ld]
        a, b = BAI['recuo'] + 12, R - 12
        soma = sum(medidas(B)[1] for B in Bs)
        vao = max(0, (b - a - soma) / (len(Bs) + 1))
        x = a + vao
        for i, B in enumerate(Bs):
            Lg = medidas(B)[1]
            out[B['id']] = x + Lg / 2
            x += Lg + vao
            if i < len(Bs) - 1:
                vaos[ld].append(x - vao / 2)
    return out, vaos


def lugar(B, centros):
    fundo = medidas(B)[0]
    c, o = centros[B['id']], BAI['recuo'] - fundo / 2
    return (c, o, math.pi / 2) if B['lado'] == 'N' else (o, c, 0.0)


def ponto_modelo(local, yaw, p):
    """Marca do modelo (metros do Blender: x, y, z) → mundo (Interchange: X = x, Y = −y)."""
    lx, ly = p[0] * 100.0, -p[1] * 100.0
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return unreal.Vector(local.x + lx * c - ly * s, local.y + lx * s + ly * c, local.z + p[2] * 100.0)


def construir_bairro():
    R = ZONAS['aurora_bairro']['tiles'] * TILE
    RB = BAI['recuo']
    ox, oy = BAIRRO
    z0 = CHAO
    W = LADO_B
    pedra = cor_hsl(30, 10, 26)
    H, E = 650, 120
    cs = [caixa(W / 2, W / 2, -5, W + 200, W + 200, 10, cor_hsl(32, 9, 20)),
          caixa(W / 2, -E / 2, H / 2, W + 2 * E, E, H, pedra),
          caixa(-E / 2, W / 2, H / 2, E, W, H, pedra),
          caixa(W + E / 2, W / 2, H / 2, E, W, H, pedra)]
    # rua de ligação com a praça (sai da passagem leste da praça e entra pelo sul do bairro)
    py = PRACA[1] + 0.17 * LADO_P - oy
    cs.append(caixa((PRACA[0] + LADO_P - ox) / 2 + 0.3 * W / 2, py, -4, (0.3 * W - (PRACA[0] + LADO_P - ox)) + 400, 700, 10, cor_hsl(32, 9, 18)))
    cs.append(caixa(0.3 * W, (W + py) / 2, -4, 700, abs(py - W) + 400, 10, cor_hsl(32, 9, 18)))
    bloco('aurora_bairro_base', 'aurora_bairro', unreal.Vector(ox, oy, z0), cs)
    centros, vaos = ao_longo()
    for B in BAI['predios']:
        x, y, giro = lugar(B, centros)
        local = un('aurora_bairro', x, y)
        objeto(B['id'], 'aurora_bairro', local, giro, rotulo='aurora_bairro_' + B['id'])
        yaw = math.degrees(giro) - 90.0
        m = MARCAS.get(B['id'], {}).get('portas') or [{'p': [0, -2.3, 0]}]
        dp = ponto_modelo(local, yaw, m[0]['p'])
        # ponto da rua diante da porta (como Bairro.porta do original)
        rua = unreal.Vector(dp.x, oy + (RB + 26) * U, z0) if B['lado'] == 'N' else unreal.Vector(ox + (RB + 26) * U, dp.y, z0)
        if B.get('interior'):
            zi = B['interior']
            dest = pt(zi, 0.5, 1.0 - 140.0 / (ZONAS[zi]['tiles'] * TILE), 100)
            porta('aurora_porta_' + B['id'], 'aurora_bairro', rua, B['nome'], 'Entrar', dest, -90.0, zi)
            volta = unreal.Vector(rua.x, rua.y + 120, z0 + 100) if B['lado'] == 'N' else unreal.Vector(rua.x + 120, rua.y, z0 + 100)
            porta('aurora_saida_' + zi, zi, pt(zi, 0.5, 1.0 - 60.0 / (ZONAS[zi]['tiles'] * TILE), 0), 'BAIRRO DA MURALHA', 'Sair',
                  volta, 90.0 if B['lado'] == 'N' else 0.0, 'aurora_bairro')
        elif B.get('casa'):
            porta('aurora_porta_' + B['id'], 'aurora_bairro', rua, B['nome'], 'Bater', rua, 0.0, '', B['casa'])
        # luz quente saindo da porta
        bloco('aurora_luzporta_' + B['id'], 'aurora_bairro', unreal.Vector(dp.x, dp.y, z0), [],
              [luz(0, 0, 260, cor_rgb(B.get('luz') or '255,190,120'), 30, 900)])
    # lampiões nos vãos (na calçada) e os objetos da rua
    d = RB + 44
    for k, x in enumerate(vaos['N']):
        lamp(un('aurora_bairro', x, d), 'aurora_bairro', 'aurora_bairro_lampiao_n%d' % k)
    for k, y in enumerate(vaos['W']):
        lamp(un('aurora_bairro', d, y), 'aurora_bairro', 'aurora_bairro_lampiao_w%d' % k)
    for k, (eid, fx, fy, giro, esc) in enumerate(BAI['rua']):
        if eid == 'lampiao_rua':
            lamp(pt('aurora_bairro', fx, fy), 'aurora_bairro', 'aurora_bairro_lampiao_r%d' % k)
        else:
            objeto(eid, 'aurora_bairro', pt('aurora_bairro', fx, fy), giro, esc, rotulo='aurora_bairro_%s_%d' % (eid, k))


# ------------------------------------------------------------------ interiores
TEMAS = {'interior': ((26, 34, 15), (24, 16, 20), '255,170,90'), 'interior_pedra': ((32, 8, 17), (30, 8, 22), '255,190,120')}


def construir_interiores():
    # o escuro em volta das salas (as salas ficam abaixo do terreno; sem isto a câmera de cima vê o céu)
    xs = [ORIGENS[z][0] for z in INTERIOR_IDS]
    x0, x1 = min(xs) - 6000, max(xs) + lado(INTERIOR_IDS[-1]) + 6000
    y0 = ORIGENS[INTERIOR_IDS[0]][1]
    bloco('interiores_fundo', 'aurora_bairro', unreal.Vector((x0 + x1) / 2, y0 + 1000, Z_INT - 60), [
        caixa(0, 0, 0, x1 - x0, 16000, 20, cor_hex('#050406'), colisao=False)])
    # abrigo do clima (Tools/Clima/abrigo_interiores.py): sem chuva/raio e materiais secos dentro das salas
    amb = ATORES.spawn_actor_from_class(unreal.EZAmbientZone, unreal.Vector((x0 + x1) / 2, y0 + 1000, Z_INT + 400))
    amb.get_editor_property('zone').set_box_extent(unreal.Vector((x1 - x0) / 2, 8000, 1500), True)
    amb.set_editor_property('disable_height_fog', False)
    marcar(amb, 'aurora_interiores_abrigo', 'aurora_bairro')
    for zid in INTERIOR_IDS:
        I = BAI['interiores'][zid]
        S = lado(zid)
        o = ORIGENS[zid]
        piso, parede, lampada = TEMAS.get(I.get('theme'), TEMAS['interior'])
        H, E = 480, 40
        cs = [caixa(S / 2, S / 2, -10, S + 2 * E, S + 2 * E, 20, cor_hsl(*piso)),
              caixa(S / 2, -E / 2, H / 2, S + 2 * E, E, H, cor_hsl(*parede)),
              caixa(S / 2, S + E / 2, H / 2, S + 2 * E, E, H, cor_hsl(*parede)),
              caixa(-E / 2, S / 2, H / 2, E, S, H, cor_hsl(*parede)),
              caixa(S + E / 2, S / 2, H / 2, E, S, H, cor_hsl(*parede)),
              caixa(S / 2, S / 2, H, S + 2 * E, S + 2 * E, 1, cor_hsl(*parede), teto=True),
              # a porta de saída (moldura escura com luz) na parede da frente
              caixa(S / 2, S - 2, 125, 160, 4, 250, cor_hex('#120c08'), colisao=False),
              caixa(S / 2, S - 4, 120, 130, 2, 220, cor_rgb(lampada, 0.4), 0.6, colisao=False)]
        lz = [luz(S * fx, S * fy, H - 80, cor_rgb(lampada), 22, 1300, True) for fx, fy in ((0.3, 0.3), (0.7, 0.3), (0.3, 0.7), (0.7, 0.7))]
        letr = [letreiro(I['name'].upper(), S / 2, S - 30, 300, -90.0, 30)]
        for eid, fx, fy, giro, esc in I['moveis']:
            if eid == 'lareira':
                lz.append(luz(S * fx, S * fy + 60, 70, cor_hex('#ff8a3a'), 45, 900, True))
        bloco('interior_' + zid, zid, unreal.Vector(o[0], o[1], Z_INT), cs, lz, letr)
        for k, (eid, fx, fy, giro, esc) in enumerate(I['moveis']):
            objeto(eid, zid, pt(zid, fx, fy), giro, esc, rotulo='%s_%s_%d' % (zid, eid, k))


# ------------------------------------------------------------------ moradores
def modelo_npc(npc):
    p = npc.get('persona') or {}
    serv = p.get('servicos') or []
    nome = p.get('meshy')
    if nome and not __import__('os').path.exists(ORIGEM + 'assets/npcs/meshy/%s.glb' % nome):
        nome = None
    if not nome:
        if npc.get('merchant') or 'loja' in serv:
            nome = 'npc_comerciante'
        elif 'ferreiro' in serv or 'forja' in serv or 'armeiro' in serv:
            nome = 'npc_ferreiro'
        elif 'Guarda' in (p.get('papel') or '') or 'quartel' in (p.get('zona') or ''):
            nome = 'npc_guarda'
        elif 'Bardo' in (p.get('papel') or '') or 'Bardo' in (p.get('retrato') or ''):
            nome = 'Bardo'
        elif 'laboratorio' in serv or 'pesquisa' in serv:
            nome = 'npc_hacker'
        else:
            nome = 'npc_camponesa' if (npc.get('variant') or 0) % 2 == 0 else 'npc_operario'
    return nome


def visual_npc(npc):
    nome = modelo_npc(npc)
    return importar(ORIGEM + 'assets/npcs/meshy/%s.glb' % nome, '/Game/EclipseZero/NPCs/' + nome, 'SM_' + nome)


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


def porta_rua(predio_id):
    """Ponto da rua diante da porta de um prédio do bairro e a direção ao longo da fachada."""
    centros, _ = ao_longo()
    B = next(b for b in BAI['predios'] if b['id'] == predio_id)
    x, y, giro = lugar(B, centros)
    local = un('aurora_bairro', x, y)
    m = MARCAS.get(B['id'], {}).get('portas') or [{'p': [0, -2.3, 0]}]
    dp = ponto_modelo(local, math.degrees(giro) - 90.0, m[0]['p'])
    rua = (dp.x, BAIRRO[1] + (BAI['recuo'] + 40) * U) if B['lado'] == 'N' else (BAIRRO[0] + (BAI['recuo'] + 40) * U, dp.y)
    return rua, ((1.0, 0.0) if B['lado'] == 'N' else (0.0, 1.0))


def agenda(nid):
    passos = []
    for ini, fim, c in ROTINA.get(nid, []):
        s = unreal.EZRoutineStep()
        s.set_editor_property('start_hour', float(ini))
        s.set_editor_property('end_hour', float(fim))
        zona = c.get('zona')
        if not zona:
            s.set_editor_property('away', True)
            s.set_editor_property('activity', 'casa' if c.get('casa') else 'fora')
            s.set_editor_property('place', c.get('casa') or 'fora')
            passos.append(s)
            continue
        s.set_editor_property('activity', c.get('tipo') or 'trabalho')
        s.set_editor_property('place', zona)
        yaw = math.degrees(c.get('giro') or 0.0)
        if c.get('rota'):
            rota = [pt(zona, p[0], p[1], 100) for p in c['rota']]
            s.set_editor_property('route', rota)
            local = rota[0]
        elif c.get('porta'):
            (rx, ry), (dx, dy) = porta_rua(c['porta'])
            ld = c.get('lado') or 1
            local = unreal.Vector(rx + dx * ld * 45 * U, ry + dy * ld * 45 * U, CHAO + 100)
            yaw = math.degrees(math.atan2(-dy * ld, -dx * ld))   # um de frente para o outro
        else:
            at = c.get('at') or [0.5, 0.5]
            local = pt(zona, at[0], at[1], 100)
        s.set_editor_property('location', local)
        s.set_editor_property('yaw', yaw)
        if c.get('fala'):
            s.set_editor_property('conversation', c['fala'])
        passos.append(s)
    return passos


def falas(nid):
    out = []
    for cid, linhas in CONVERSAS.items():
        for i, (quem, txt) in enumerate(linhas):
            if quem == nid:
                l = unreal.EZConversationLine()
                l.set_editor_property('conversation', cid)
                l.set_editor_property('index', i)
                l.set_editor_property('count', len(linhas))
                l.set_editor_property('text', txt)
                out.append(l)
    return out


def construir_moradores():
    zonas = ['aurora', 'aurora_bairro'] + INTERIOR_IDS
    for zid in zonas:
        z = ZONAS[zid]
        for npc in z.get('npcs') or []:
            p = npc.get('persona') or {}
            nid = p.get('id') or '%s:%s' % (zid, npc.get('name'))
            local = pt(zid, npc['at'][0], npc['at'][1], 100)
            a = ATORES.spawn_actor_from_class(unreal.EZNpcCharacter, local, unreal.Rotator(roll=0.0, pitch=0.0, yaw=math.degrees(npc.get('facing') or 0.0)))
            a.set_editor_property('npc_id', nid)
            a.set_editor_property('npc_name', npc.get('name') or '')
            a.set_editor_property('npc_role', p.get('papel') or ('Mercador' if npc.get('merchant') else ''))
            a.set_editor_property('personality', p.get('personalidade') or '')
            a.set_editor_property('greetings', p.get('ola') or npc.get('lines') or [])
            topicos = []
            for t in p.get('temas') or []:
                tp = unreal.EZDialogueTopic()
                tp.set_editor_property('question', t[0])
                tp.set_editor_property('answer', t[1])
                topicos.append(tp)
            a.set_editor_property('topics', topicos)
            a.set_editor_property('rumors', [r.get('txt', '') for r in p.get('rumores') or [] if isinstance(r, dict)])
            a.set_editor_property('merchant', bool(npc.get('merchant')) or 'loja' in (p.get('servicos') or []))
            a.set_editor_property('region', 'carmesin')
            a.set_editor_property('zone_level', int(z.get('lv', 1)))
            a.set_editor_property('region_order', 0)
            a.set_editor_property('services', p.get('servicos') or [])
            if nid in ROTINA:
                a.set_editor_property('schedule', agenda(nid))
                a.set_editor_property('conversation_lines', falas(nid))
                a.set_editor_property('sleep_mumbles', RESMUNGOS)
            elif p.get('rota'):
                a.set_editor_property('route', [pt(zid, r[0], r[1], 100) for r in p['rota']])
            if esqueleto(a, modelo_npc(npc)):
                rel['com_esqueleto'] = rel.get('com_esqueleto', 0) + 1
            else:
                sm = visual_npc(npc)   # sem rig ainda: a estátua (malha original sem esqueleto)
                if sm:
                    v = a.get_editor_property('unrigged_visual')
                    v.set_static_mesh(sm)
                    v.set_editor_property('relative_rotation', unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
            marcar(a, '%s_%s' % (zid, (npc.get('name') or 'npc').replace(' ', '_')), zid)
            rel['moradores'] += 1


# ------------------------------------------------------------------ principal
def main():
    global MAT, CHAO
    mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not mundo.get_path_name().startswith('/Game/EclipseZero/Maps/L_Eclipse_Mundo'):
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/EclipseZero/Maps/L_Eclipse_Mundo')
    for a in ATORES.get_all_level_actors():
        tags = [str(t) for t in a.tags]
        if TAG in tags:
            ATORES.destroy_actor(a)
    IGNORAR[:] = [a for a in ATORES.get_all_level_actors() if not a.get_class().get_name().startswith('Landscape')]
    # o piso da cidade fica na altura mais alta do terreno sob ela (o vale é plano)
    amostras = [chao_em(PRACA[0] + fx * (BAIRRO[0] + LADO_B - PRACA[0]), BAIRRO[1] + fy * (PRACA[1] + LADO_P - BAIRRO[1]))
                for fx in (0, 0.25, 0.5, 0.75, 1) for fy in (0, 0.25, 0.5, 0.75, 1)]
    CHAO = max(amostras) + 5.0
    rel['chao_cm'] = [round(min(amostras)), round(max(amostras))]
    MAT = material_cor()
    construir_praca()
    construir_bairro()
    construir_interiores()
    construir_moradores()
    # início do jogo na praça (os outros PlayerStart saem)
    for a in ATORES.get_all_level_actors():
        if isinstance(a, unreal.PlayerStart):
            ATORES.destroy_actor(a)
    ini = ATORES.spawn_actor_from_class(unreal.PlayerStart, pt('aurora', 0.42, 0.62, 120), unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
    marcar(ini, 'Inicio_aurora_praca', 'aurora')
    rel['origens'] = {k: [round(v[0]), round(v[1])] for k, v in ORIGENS.items()}
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print('RELATORIO_CIDADE ' + json.dumps(rel, ensure_ascii=False))


MAT = None
CHAO = 0.0
main()
