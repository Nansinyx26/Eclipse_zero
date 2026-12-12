"""Constrói a METRÓPOLE TECNOLÓGICA SUBTERRÂNEA (T-055) no mundo aberto (roda no editor, mapa do mundo aberto):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/construir_metropole.py [mundo=20k] [limpar]

Fonte (jogo original): Data/WebExport/runtime (WORLD_ZONES, ESTRUTURAS_ZONAS, ESTRUTURAS_INDICE, TILE) e
docs/ESTRUTURAS_E_MUNDO.md §4 "Megacidades subterrâneas": a cidade fica sob o teto de uma caverna, a luz não segue o
sol (escuro ao meio-dia e à meia-noite), não chove, a neblina é o vapor dos dutos e o teto tem luzes neon.
- 9 zonas da região 'metropole' na grade (r, c) do original (Porto Aéreo, Torres de Vidro, Trilhos Suspensos, Mercado
  Neon, Praça Central, Distrito Industrial, Subníveis, Arcologia Verde, Núcleo Ômega), tamanho = tiles × TILE × ×4
  (a mesma ampliação do mundo de 8 km): ~474 m de lado, centrada sob a região Metrópole do layout do perfil.
- Caverna: piso a PROF (−250 m, abaixo de todo o relevo), teto a 36 m, paredes; faixas e luzes neon no teto; vapor
  (Local Fog Volume) por zona; letreiro com o nome de cada zona. Estruturas: os GLB do original (ESTRUTURAS_ZONAS),
  em escala real, no chão da caverna.
- Entrada: porta na superfície (centro da região Metrópole) → Praça Central; saída na Praça → superfície.
v2 (2026-11-27, "Ajustar Metrópole"): luz em candelas de verdade (teto 3.000 cd, postes 400 cd a 8 m; antes 60 cd a
33 m = chão preto), piso de asfalto molhado mais claro, volume de pós-processo na caverna (exposição e bloom do neon),
prédios do original ampliados ×1,5 e um "horizonte" de torres do original (18–33 m) nas bordas de cada zona, com
faixas verticais de neon e ruas abertas no meio de cada lado.
Idempotente: atores com a tag EZC_metropole são recriados. 'limpar' só apaga. Imprime METROPOLE {json}.
Moradores (hacker, operário, comerciante) e o Cofre Ômega ficam para a etapa seguinte (ver Docs/Tarefas).
"""
import json
import math
import os
import random
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
sys.path.insert(0, RAIZ + 'Tools/Mundo')
from perfil_mundo import perfil  # noqa: E402

P = perfil()
RT = RAIZ + 'Data/WebExport/runtime/'
ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/'
U = 100.0 / 34.0          # 34 unidades do original = 1 m
AMPLIA = 4.0              # zonas ×4 nos lados, como no mundo de 8 km (a cidade não cresce com o mapa)
PROF = -25000.0           # piso da caverna (cm)
ALTURA = 3600.0           # teto (cm acima do piso)
TAG = 'EZC_metropole'
EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rel = {'perfil': P['nome'], 'erros': [], 'estruturas': 0, 'blocos': 0, 'luzes': 0, 'neblinas': 0, 'portas': 0}

CORES_TEMA = {   # tom do piso por tema da zona (asfalto escuro com leve cor)
    'metropole': (0.11, 0.12, 0.14), 'tower': (0.10, 0.11, 0.15), 'refuge': (0.14, 0.10, 0.14),
    'tunnel': (0.12, 0.11, 0.10), 'lab': (0.09, 0.14, 0.11)}
# torres do original para o horizonte das zonas (malhas cyberpunk importadas de assets/models/estruturas)
TORRES = ['edificio_cyberpunk', 'estrutura_cbp_7', 'estrutura_cbp_6', 'apartamento_urbano', 'hotel_neon',
          'estrutura_cbp_1', 'estrutura_cbp_3', 'sobrado_pos_punk']
AMPLIA_PREDIO = 1.5      # prédios (≥ 5 m) do original ficam pequenos numa caverna de 36 m
LUZ_TETO_CD, LUZ_POSTE_CD = 3000.0, 400.0
NEON = [(0.0, 0.85, 1.0), (1.0, 0.15, 0.75), (0.55, 0.2, 1.0), (0.1, 1.0, 0.6)]


def ler(nome):
    d = json.load(open(RT + nome + '.json', encoding='utf-8'))
    return d['valor'] if isinstance(d, dict) and 'valor' in d else d


ZONAS, LUGARES, INDICE, TILE = ler('WORLD_ZONES'), ler('ESTRUTURAS_ZONAS'), ler('ESTRUTURAS_INDICE'), ler('TILE')
LAYOUT = json.load(open(RAIZ + P['dados'] + '/layout.json', encoding='utf-8'))
MAT = EAL.load_asset('/Game/EclipseZero/Materials/M_EZCor')
malhas = {}


def cor(rgb, k=1.0):
    return unreal.LinearColor(rgb[0] * k, rgb[1] * k, rgb[2] * k, 1.0)


def malha(eid):
    """GLB reduzido do original (assets/models/estruturas/<id>.glb), importado uma vez; (malha, altura real cm)."""
    if eid in malhas:
        return malhas[eid]
    pasta = '/Game/EclipseZero/Buildings/Estruturas/' + eid
    final = pasta + '/SM_' + eid
    if not EAL.does_asset_exist(final) and os.path.exists(ORIGEM + 'assets/models/estruturas/' + eid + '.glb'):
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
    malhas[eid] = (sm, float(INDICE.get(eid, {}).get('h', 0)) * U)
    return malhas[eid]


def marcar(a, rotulo, zid):
    a.set_actor_label(rotulo)
    a.set_editor_property('tags', [unreal.Name(TAG), unreal.Name(zid)])


def caixa(cx, cy, cz, sx, sy, sz, c, brilho=0.0, colisao=True, cilindro=False, teto=False):
    b = unreal.EZCityBox()
    b.set_editor_property('center', unreal.Vector(cx, cy, cz))
    b.set_editor_property('size', unreal.Vector(sx, sy, sz))
    b.set_editor_property('color', c)
    b.set_editor_property('glow', brilho)
    b.set_editor_property('collision', colisao)
    b.set_editor_property('cylinder', cilindro)
    b.set_editor_property('ceiling', teto)
    return b


def luz(x, y, z, c, cd=LUZ_TETO_CD, raio=6000.0):
    l = unreal.EZCityLight()
    l.set_editor_property('location', unreal.Vector(x, y, z))
    l.set_editor_property('color', c)
    l.set_editor_property('intensity', cd)
    l.set_editor_property('radius', raio)
    l.set_editor_property('shadows', False)
    rel['luzes'] += 1
    return l


def letreiro(texto, x, y, z, yaw, tam=160.0, c=None):
    s = unreal.EZCitySign()
    s.set_editor_property('text', texto)
    s.set_editor_property('location', unreal.Vector(x, y, z))
    s.set_editor_property('yaw', yaw)
    s.set_editor_property('size', tam)
    s.set_editor_property('color', c or unreal.LinearColor(0.2, 0.95, 1.0, 1.0))
    return s


def bloco(rotulo, zid, origem, caixas, luzes=(), letreiros=()):
    a = ATORES.spawn_actor_from_class(unreal.EZCityBlock, origem)
    a.set_editor_property('base_material', MAT)
    a.set_editor_property('boxes', list(caixas))
    a.set_editor_property('lights', list(luzes))
    a.set_editor_property('signs', list(letreiros))
    a.rebuild()
    marcar(a, rotulo, zid)
    rel['blocos'] += 1
    return a


def porta(rotulo, zid, local, nome, verbo, destino, yaw_destino, destino_id=''):
    d = ATORES.spawn_actor_from_class(unreal.EZDoor, local)
    d.set_editor_property('label', nome)
    d.set_editor_property('verb', verbo)
    d.set_editor_property('destination', destino)
    d.set_editor_property('destination_yaw', yaw_destino)
    d.set_editor_property('destination_id', destino_id)
    marcar(d, rotulo, zid)
    rel['portas'] += 1
    return d


# ------------------------------------------------------------------ v4: moradores, bar Pulso Neon, Cofre Ômega
BAIRRO = ler('BAIRRO')
NPC_BASE = '/Game/EclipseZero/NPCs/%s/Rig/%s_rig/SkeletalMeshes/%s_rig'
INIMIGOS_BP = {'lobo_raiz': '/Game/EclipseZero/Characters/Enemies/LoboRaiz/BP_Enemy_LoboRaiz',
               'lobo_neon': '/Game/EclipseZero/Characters/Enemies/LoboNeon/BP_Enemy_LoboNeon'}   # Tools/Import/importar_lobo_neon.py
Z_PUB = PROF - 1500.0          # bar: 15 m abaixo do piso da caverna (dentro da zona de ambiente)
Z_COFRE = [PROF - 3500.0, PROF - 5500.0, PROF - 7500.0]


def modelo_npc(npc):
    """Mesma regra do construir_cidade.py (persona.meshy ou papel/serviços; senão camponesa/operário pela variante)."""
    p = npc.get('persona') or {}
    serv = p.get('servicos') or []
    nome = p.get('meshy')
    if nome and EAL.does_asset_exist(NPC_BASE % (nome, nome, nome)):
        return nome
    papel = (p.get('papel') or '').lower()
    if npc.get('merchant') or 'loja' in serv or 'comerciante' in papel or 'mercador' in (npc.get('name') or '').lower():
        return 'npc_comerciante'
    if 'ferreir' in papel:
        return 'npc_ferreiro'
    if 'hacker' in papel:
        return 'npc_hacker'
    if 'operári' in papel or 'operari' in papel:
        return 'npc_operario'
    return 'npc_camponesa' if (npc.get('variant') or 0) % 2 == 0 else 'npc_operario'


def morador(npc, local, zid, regiao='metropole', nivel=1):
    p = npc.get('persona') or {}
    a = ATORES.spawn_actor_from_class(unreal.EZNpcCharacter, local, unreal.Rotator(roll=0.0, pitch=0.0, yaw=math.degrees(npc.get('facing') or 0.0)))
    a.set_editor_property('npc_id', p.get('id') or '%s:%s' % (zid, npc.get('name')))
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
    a.set_editor_property('region', regiao)
    a.set_editor_property('zone_level', int(nivel))
    a.set_editor_property('services', p.get('servicos') or [])
    modelo = modelo_npc(npc)
    sk = EAL.load_asset(NPC_BASE % (modelo, modelo, modelo)) if EAL.does_asset_exist(NPC_BASE % (modelo, modelo, modelo)) else None
    bs = '/Game/EclipseZero/Animations/Retarget/%s/BS_Idle_Walk_Run_%s' % (modelo, modelo)
    if sk and EAL.does_asset_exist(bs):
        m = a.get_editor_property('mesh')
        m.set_skeletal_mesh_asset(sk)
        m.set_editor_property('relative_location', unreal.Vector(0.0, 0.0, -92.0))
        m.set_editor_property('relative_rotation', unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
        a.set_editor_property('locomotion_blend_space', EAL.load_asset(bs))
        a.get_editor_property('unrigged_visual').set_static_mesh(None)
    else:
        rel['erros'].append('morador sem rig: %s (%s)' % (npc.get('name'), modelo))
    marcar(a, '%s_npc_%s' % (zid, (npc.get('name') or 'morador').replace(' ', '_')), zid)
    rel['moradores'] = rel.get('moradores', 0) + 1
    return a


def movel(eid, local, giro, escala, rotulo, zid):
    caminho = '/Game/EclipseZero/Buildings/Arquitetura/%s/SM_%s' % (eid, eid)
    sm = EAL.load_asset(caminho) if EAL.does_asset_exist(caminho) else malha(eid)[0]
    if not sm:
        rel['erros'].append('sem móvel: ' + eid)
        return None
    a = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, local)
    a.static_mesh_component.set_static_mesh(sm)
    a.set_actor_scale3d(unreal.Vector(escala, escala, escala))
    a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=math.degrees(giro or 0.0) - 90.0), False)
    o, e = a.get_actor_bounds(False)
    a.set_actor_location(unreal.Vector(local.x, local.y, local.z + (a.get_actor_location().z - (o.z - e.z))), False, False)
    marcar(a, rotulo, zid)
    return a


def sala(rotulo, zid, origem, S, piso, parede, neon, nome, luzes_cd=900.0):
    """Sala fechada S×S (cm) com piso, paredes, teto, faixas de neon e letreiro; origem = canto (0,0) no piso."""
    H, E = 520, 40
    cs = [caixa(S / 2, S / 2, -10, S + 2 * E, S + 2 * E, 20, cor(piso)),
          caixa(S / 2, -E / 2, H / 2, S + 2 * E, E, H, cor(parede)), caixa(S / 2, S + E / 2, H / 2, S + 2 * E, E, H, cor(parede)),
          caixa(-E / 2, S / 2, H / 2, E, S, H, cor(parede)), caixa(S + E / 2, S / 2, H / 2, E, S, H, cor(parede)),
          caixa(S / 2, S / 2, H, S + 2 * E, S + 2 * E, 2, cor(parede), teto=True)]
    for k in range(4):             # faixas de neon no alto das paredes
        cs.append(caixa(S / 2, 6 if k == 0 else S - 6, H - 40, S * 0.9, 6, 12, cor(neon), brilho=3.0, colisao=False) if k < 2 else
                  caixa(6 if k == 2 else S - 6, S / 2, H - 40, 6, S * 0.9, 12, cor(neon), brilho=3.0, colisao=False))
    lz = [luz(S * fx, S * fy, H - 90, cor((0.7 + neon[0] * 0.3, 0.7 + neon[1] * 0.3, 0.75 + neon[2] * 0.25)), luzes_cd, S * 0.7)
          for fx, fy in ((0.3, 0.3), (0.7, 0.3), (0.3, 0.7), (0.7, 0.7))]
    letr = [letreiro(nome.upper(), S / 2, S - 30, 330, -90.0, 40.0, cor(neon))]
    bloco(rotulo, zid, origem, cs, lz, letr)


def extras(zonas, ox, oy, lado, amb):
    # a zona de ambiente desce até o último andar do cofre (sem neblina do mundo aberto, sem chuva)
    o, e = amb.get_actor_bounds(False)
    baixo = Z_COFRE[-1] - 1000
    amb.set_actor_location(unreal.Vector(o.x, o.y, (o.z + e.z + baixo) / 2), False, False)
    amb.get_editor_property('zone').set_box_extent(unreal.Vector(e.x, e.y, (o.z + e.z - baixo) / 2), True)

    def geo(zid):
        z = zonas[zid]
        tam = z.get('tiles', 15) * TILE * U * AMPLIA
        return ox + z['c'] * lado + (lado - tam) / 2, oy + z['r'] * lado + (lado - tam) / 2, tam

    # moradores das zonas da cidade (Praça Central e Mercado Neon; as outras não têm no original)
    for zid in ('metro_centro', 'metro_mercado'):
        x0, y0, tam = geo(zid)
        for npc in ZONAS[zid].get('npcs') or []:
            morador(npc, unreal.Vector(x0 + npc['at'][0] * tam, y0 + npc['at'][1] * tam, PROF + 110), zid,
                    nivel=ZONAS[zid].get('lv', 1))

    # ---- bar Pulso Neon (interior do original: BAIRRO.interiores.metro_pub), porta no Mercado Neon
    I = BAIRRO['interiores']['metro_pub']
    S = I['tiles'] * TILE * U
    mx0, my0, mtam = geo('metro_mercado')
    po = unreal.Vector(mx0 + mtam / 2 - S / 2, my0 + mtam / 2 - S / 2, Z_PUB)
    sala('Metropole_PulsoNeon', 'metro_pub', po, S, (0.05, 0.03, 0.07), (0.08, 0.05, 0.11), NEON[1], I['name'], 700.0)
    for k, (eid, fx, fy, giro, esc) in enumerate(I['moveis']):
        movel(eid, unreal.Vector(po.x + fx * S, po.y + fy * S, Z_PUB), giro, esc, 'metro_pub_%s_%d' % (eid, k), 'metro_pub')
        rel['moveis_pub'] = rel.get('moveis_pub', 0) + 1
    for npc in ZONAS['metro_pub'].get('npcs') or []:
        morador(npc, unreal.Vector(po.x + npc['at'][0] * S, po.y + npc['at'][1] * S, Z_PUB + 110), 'metro_pub')
    # porta: na frente do bar neon do mercado (estrutura do original) → dentro, perto da saída
    bar = next((a for a in ATORES.get_all_level_actors() if a.get_actor_label() == 'metro_mercado_neon_cyberpunk_bar'), None)
    pb = bar.get_actor_location() if bar else unreal.Vector(mx0 + mtam / 2, my0 + mtam / 2, PROF)
    ch = I['saida']['chegada']
    porta('Metropole_PulsoNeon_Entrada', 'metro_mercado', unreal.Vector(pb.x, pb.y - 700, PROF + 10), 'PULSO NEON', 'Entrar',
          unreal.Vector(po.x + S / 2, po.y + S - 250, Z_PUB + 120), -90.0, 'metro_pub')
    porta('Metropole_PulsoNeon_Saida', 'metro_pub', unreal.Vector(po.x + S / 2, po.y + S - 60, Z_PUB + 10), 'MERCADO NEON', 'Sair',
          unreal.Vector(mx0 + ch[0] * mtam, my0 + ch[1] * mtam, PROF + 120), 90.0, 'metro_mercado')
    rel['pulso_neon_m'] = round(S / 100, 1)

    # ---- Cofre Ômega: 3 andares do original (instância cofre_omega), entrada no Núcleo Ômega
    nx0, ny0, ntam = geo('metro_nucleo')
    andares = [ZONAS['cofre_omega_%d' % i] for i in range(3)]
    origens = []
    for i, z in enumerate(andares):
        Sa = z['tiles'] * TILE * U * 2.0           # salas de combate ×2 (o original é uma arena de tela)
        oa = unreal.Vector(nx0 + ntam / 2 - Sa / 2, ny0 + ntam / 2 - Sa / 2, Z_COFRE[i])
        origens.append((oa, Sa))
        sala('Metropole_Cofre_%d' % i, z['id'], oa, Sa, (0.03, 0.035, 0.05), (0.05, 0.06, 0.08),
             NEON[0] if i < 2 else (1.0, 0.1, 0.2), z['name'], 1200.0)
        for c, camp in enumerate(z.get('camps') or []):
            for tipo, n in (camp.get('mobs') or {}).items():
                bp = INIMIGOS_BP.get(tipo)
                if not bp:
                    rel.setdefault('cofre_sem_modelo', {})[tipo] = rel.setdefault('cofre_sem_modelo', {}).get(tipo, 0) + n
                    continue
                cls = EAL.load_blueprint_class(bp)
                for k in range(n):
                    x = oa.x + camp['at'][0] * Sa + (k - n / 2) * 150
                    y = oa.y + camp['at'][1] * Sa
                    ini = ATORES.spawn_actor_from_class(cls, unreal.Vector(x, y, Z_COFRE[i] + 120))
                    ini.set_editor_property('enemy_level', int(max(0, z.get('lv', 1) - 1)))
                    marcar(ini, '%s_%s_%d_%d' % (z['id'], tipo, c, k), z['id'])
    # portas: Núcleo → andar 0 → 1 → 2 → Núcleo
    nc = unreal.Vector(nx0 + ntam / 2, ny0 + ntam / 2, PROF)
    porta('Metropole_Cofre_Entrada', 'metro_nucleo', unreal.Vector(nc.x, nc.y, PROF + 10), 'COFRE ÔMEGA', 'Descer',
          unreal.Vector(origens[0][0].x + origens[0][1] / 2, origens[0][0].y + 300, Z_COFRE[0] + 120), 90.0, 'cofre_omega_0')
    bloco('Metropole_Cofre_Marco', 'metro_nucleo', nc, [
        caixa(0, -300, 350, 90, 90, 700, cor((0.03, 0.03, 0.04))), caixa(0, 300, 350, 90, 90, 700, cor((0.03, 0.03, 0.04))),
        caixa(0, 0, 730, 90, 700, 90, cor((1.0, 0.1, 0.2)), brilho=3.0)],
        [luz(0, 0, 500, cor((1.0, 0.15, 0.25)), 800.0, 1800.0)], [letreiro('COFRE ÔMEGA', 70, 0, 860, 0.0, 70.0, cor((1.0, 0.2, 0.3)))])
    for i in range(3):
        oa, Sa = origens[i]
        if i < 2:
            ob, Sb = origens[i + 1]
            porta('Metropole_Cofre_%d_Descer' % i, andares[i]['id'], unreal.Vector(oa.x + Sa / 2, oa.y + Sa - 80, Z_COFRE[i] + 10),
                  andares[i + 1]['name'].upper(), 'Descer', unreal.Vector(ob.x + Sb / 2, ob.y + 300, Z_COFRE[i + 1] + 120), 90.0,
                  andares[i + 1]['id'])
        porta('Metropole_Cofre_%d_Sair' % i, andares[i]['id'], unreal.Vector(oa.x + 150, oa.y + 150, Z_COFRE[i] + 10),
              'NÚCLEO ÔMEGA', 'Sair', unreal.Vector(nc.x + 500, nc.y, PROF + 120), 0.0, 'metro_nucleo')
    rel['cofre_andares_m'] = [round(s / 100, 1) for _, s in origens]


def chao_superficie(x, y):
    mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    hit = unreal.SystemLibrary.line_trace_single(mundo, unreal.Vector(x, y, 200000), unreal.Vector(x, y, PROF + ALTURA + 500),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
                                                 unreal.DrawDebugTrace.NONE, True)
    if hit is None:   # 5.8 devolve None sem acerto (ex.: paisagem ainda carregando logo depois de parar o PIE)
        alt = LAYOUT['regioes']['metropole'].get('altura_m', 0.0) * 100.0
        rel['erros'].append('chão da superfície não achado no traço; usando altura do layout (%.0f cm)' % alt)
        return alt
    hit = hit.to_tuple()
    return hit[4].z if hit[0] else 0.0


def main():
    g = [d.guid for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()]
    if g:
        unreal.WorldPartitionBlueprintLibrary.load_actors(g)
    for a in ATORES.get_all_level_actors():
        if TAG in [str(t) for t in a.tags]:
            ATORES.destroy_actor(a)
    if 'limpar' in sys.argv[1:]:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        print('METROPOLE ' + json.dumps({'limpo': True}))
        return

    zonas = {k: z for k, z in ZONAS.items() if z.get('region') == 'metropole' and z.get('r', 0) >= 0 and not z.get('instancia')}
    lado = max(z.get('tiles', 15) for z in zonas.values()) * TILE * U * AMPLIA      # célula da grade (cm)
    nr = max(z['r'] for z in zonas.values()) + 1
    nc = max(z['c'] for z in zonas.values()) + 1
    cx, cy = [v * 100.0 for v in LAYOUT['regioes']['metropole']['centro']]
    ox, oy = cx - nc * lado / 2, cy - nr * lado / 2                               # canto da grade
    W, H = nc * lado, nr * lado
    rel['zonas'] = len(zonas)
    rel['lado_m'] = [round(W / 100), round(H / 100)]
    rel['centro_m'] = [round(cx / 100), round(cy / 100), PROF / 100]
    base = unreal.Vector(cx, cy, PROF)

    # ---- caverna: piso, teto e paredes (escuros), colunas de rocha
    esc = (0.035, 0.036, 0.04)
    rua = (0.07, 0.075, 0.085)
    marg = 2000.0
    casca = [caixa(0, 0, -100, W + 2 * marg, H + 2 * marg, 200, cor(rua)),
             caixa(0, 0, ALTURA + 150, W + 2 * marg, H + 2 * marg, 300, cor(esc), teto=True)]
    for sx, sy, px, py in ((W + 2 * marg, 400, 0, H / 2 + marg), (W + 2 * marg, 400, 0, -H / 2 - marg),
                           (400, H + 2 * marg, W / 2 + marg, 0), (400, H + 2 * marg, -W / 2 - marg, 0)):
        casca.append(caixa(px, py, ALTURA / 2, sx, sy, ALTURA + 400, cor(esc)))
    # postes nas ruas entre as zonas (grade de ~60 m, a 8 m do chão), luz fria
    postes = []
    n = max(2, int(W / 6000))
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -W / 2 + i * W / n, -H / 2 + j * H / n
            postes.append(luz(x, y, 800, cor((0.75, 0.85, 1.0)), LUZ_POSTE_CD, 3500.0))
            casca.append(caixa(x, y, 400, 30, 30, 800, cor(esc), cilindro=True))
            casca.append(caixa(x, y, 805, 140, 140, 12, cor((0.75, 0.85, 1.0)), brilho=4.0, colisao=False))
    bloco('Metropole_Caverna', 'metropole', base, casca, postes)
    # pós-processo só dentro da caverna: exposição fixa para a cidade escura não "acender" nem apagar, bloom no neon
    pp = ATORES.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(cx, cy, PROF + ALTURA / 2))
    pp.set_actor_scale3d(unreal.Vector((W + 2 * marg) / 200, (H + 2 * marg) / 200, (ALTURA + 800) / 200))
    pp.set_editor_property('unbound', False)
    pp.set_editor_property('priority', 5.0)
    ps = pp.get_editor_property('settings')
    for k, v in (('auto_exposure_min_brightness', 0.6), ('auto_exposure_max_brightness', 2.5), ('auto_exposure_bias', 0.6),
                 ('bloom_intensity', 1.4)):
        ps.set_editor_property('override_' + k, True)
        ps.set_editor_property(k, v)
    pp.set_editor_property('settings', ps)
    marcar(pp, 'Metropole_PosProcesso', 'metropole')
    # ambiente fechado: dentro da caverna a neblina de altura do mundo aberto (densa abaixo do mar) desliga
    amb = ATORES.spawn_actor_from_class(unreal.EZAmbientZone, unreal.Vector(cx, cy, PROF + ALTURA / 2))
    amb.get_editor_property('zone').set_box_extent(unreal.Vector(W / 2 + marg, H / 2 + marg, ALTURA / 2 + 800), True)
    amb.set_editor_property('place_name', 'Metrópole Tecnológica')
    marcar(amb, 'Metropole_Ambiente', 'metropole')

    # ---- zonas
    for zid, z in zonas.items():
        tam = z.get('tiles', 15) * TILE * U * AMPLIA
        x0 = ox + z['c'] * lado + (lado - tam) / 2
        y0 = oy + z['r'] * lado + (lado - tam) / 2
        zc = unreal.Vector(x0 + tam / 2, y0 + tam / 2, PROF)
        tom = CORES_TEMA.get(z.get('theme'), CORES_TEMA['metropole'])
        neon = NEON[(z['r'] * 3 + z['c']) % len(NEON)]
        caixas = [caixa(0, 0, 4, tam, tam, 8, cor(tom))]                         # calçada da zona
        # faixas de neon no teto (4 por zona) e no contorno da calçada
        for i in range(4):
            off = (i - 1.5) * tam / 4
            caixas.append(caixa(off, 0, ALTURA - 40, 60, tam * 0.85, 30, cor(neon), brilho=2.5, colisao=False))
        for sx, sy, px, py in ((tam, 25, 0, tam / 2), (tam, 25, 0, -tam / 2), (25, tam, tam / 2, 0), (25, tam, -tam / 2, 0)):
            caixas.append(caixa(px, py, 12, sx, sy, 6, cor(neon), brilho=1.5, colisao=False))
        # colunas de rocha que seguram o teto (pilares do original quando há; senão 4 nos cantos)
        pil = z.get('pillars') if isinstance(z.get('pillars'), list) else []
        pts = [(p[0], p[1]) for p in pil if isinstance(p, (list, tuple)) and len(p) >= 2 and all(isinstance(v, (int, float)) for v in p[:2])]
        pts = [((fx - 0.5) * tam, (fy - 0.5) * tam) for fx, fy in pts if 0 <= fx <= 1 and 0 <= fy <= 1][:6] or \
              [(-tam * 0.45, -tam * 0.45), (tam * 0.45, -tam * 0.45), (-tam * 0.45, tam * 0.45), (tam * 0.45, tam * 0.45)]
        for px, py in pts:
            caixas.append(caixa(px, py, ALTURA / 2, 500, 500, ALTURA, cor(esc), cilindro=True))
        luzes = [luz(px * tam / 4, py * tam / 4, ALTURA - 250, cor(NEON[k % len(NEON)]))
                 for k, (px, py) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)))]
        # postes dentro da zona (grade de ~35 m, fora da faixa das torres), luz branca levemente colorida pelo neon
        nl = max(2, round((tam - 3600) / 3500))
        for i in range(nl):
            for j in range(nl):
                lx = -(tam - 3600) / 2 + (i + 0.5) * (tam - 3600) / nl
                ly = -(tam - 3600) / 2 + (j + 0.5) * (tam - 3600) / nl
                luzes.append(luz(lx, ly, 750, cor((0.8 + neon[0] * 0.2, 0.85 + neon[1] * 0.15, 0.9 + neon[2] * 0.1)), 500.0, 3200.0))
                caixas.append(caixa(lx, ly, 375, 25, 25, 750, cor((0.03, 0.03, 0.035)), cilindro=True))
                caixas.append(caixa(lx, ly, 755, 120, 120, 12, cor(neon), brilho=3.0, colisao=False))
        # horizonte: torres do original nas bordas (ruas abertas no meio de cada lado), voltadas para dentro
        rnd = random.Random(zid)
        torres = []
        passo = 2600.0
        for lado_i, (ax, ay, nx, ny) in enumerate(((1, 0, 0, 1), (1, 0, 0, -1), (0, 1, 1, 0), (0, 1, -1, 0))):
            k = -tam / 2 + passo / 2
            while k < tam / 2 - passo / 2 + 1:
                if abs(k) > 1800:                        # rua de 36 m no meio do lado
                    bx = ax * k + nx * (tam / 2 - 900)
                    by = ay * k + ny * (tam / 2 - 900)
                    yaw = math.degrees(math.atan2(-ny, -nx))
                    torres.append((bx, by, yaw, rnd.choice(TORRES), rnd.uniform(2300, 3300)))
                k += passo
        for bx, by, yaw, eid, alt in torres:
            sm, _ = malha(eid)
            if not sm:
                continue
            a = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(zc.x + bx, zc.y + by, PROF))
            a.static_mesh_component.set_static_mesh(sm)
            b = sm.get_bounding_box()
            f = alt / max(1.0, b.max.z - b.min.z)
            larg = max(b.max.x - b.min.x, b.max.y - b.min.y) * f
            if larg > 4200:                               # não deixa torre muito larga invadir a rua
                f *= 4200 / larg
            a.set_actor_scale3d(unreal.Vector(f, f, f))
            a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw + 90.0), False)
            o, e = a.get_actor_bounds(False)
            a.set_actor_location(unreal.Vector(zc.x + bx, zc.y + by, PROF + 8 + (a.get_actor_location().z - (o.z - e.z))), False, False)
            marcar(a, '%s_torre_%s' % (zid, eid), zid)
            rel['torres'] = rel.get('torres', 0) + 1
            if rnd.random() < 0.6:                        # faixa vertical de neon na frente da torre
                o, e = a.get_actor_bounds(False)
                dx, dy = -bx, -by
                d = max(1.0, math.hypot(dx, dy))
                fx_, fy_ = o.x - zc.x + dx / d * (min(e.x, e.y) + 30), o.y - zc.y + dy / d * (min(e.x, e.y) + 30)
                h = e.z * 2 * rnd.uniform(0.4, 0.8)
                caixas.append(caixa(fx_, fy_, 300 + h / 2, 45, 45, h, cor(NEON[rnd.randrange(len(NEON))]), brilho=3.0, colisao=False))
        # juntas do calçamento a cada 10 m (o chão deixa de ser um plano liso) e meio-fio claro
        for k in range(1, int(tam / 1000)):
            off = -tam / 2 + k * 1000
            caixas.append(caixa(off, 0, 9, 14, tam, 2, cor((0.04, 0.04, 0.045)), colisao=False))
            caixas.append(caixa(0, off, 9, tam, 14, 2, cor((0.04, 0.04, 0.045)), colisao=False))
        for sx, sy, px, py in ((tam, 120, 0, tam / 2 - 60), (tam, 120, 0, -tam / 2 + 60), (120, tam, tam / 2 - 60, 0), (120, tam, -tam / 2 + 60, 0)):
            caixas.append(caixa(px, py, 14, sx, sy, 12, cor((0.2, 0.2, 0.22))))
        nome = z.get('name') or zid
        letreiros = [letreiro(nome.upper(), 0, -tam * 0.38, 900, 90.0, 140.0, cor(neon, 1.0))]
        bloco('Metropole_%s' % zid, zid, zc, caixas, luzes, letreiros)

        # vapor dos dutos: neblina local baixa
        cls = getattr(unreal, 'LocalFogVolume', None)
        if cls:
            f = ATORES.spawn_actor_from_class(cls, unreal.Vector(zc.x, zc.y, PROF + 600))
            f.set_actor_scale3d(unreal.Vector(tam / 100 / 2, tam / 100 / 2, 8))
            fc = f.get_component_by_class(unreal.LocalFogVolumeComponent)
            if fc:   # densidade padrão (1) num volume deste tamanho vira parede cinza: vapor fraco, só no chão
                fc.set_editor_property('radial_fog_extinction', 0.02)
                fc.set_editor_property('height_fog_extinction', 0.02)
            marcar(f, 'Metropole_vapor_%s' % zid, zid)
            rel['neblinas'] += 1

        # estruturas do original
        for lugar in LUGARES.get(zid, []):
            eid, fx, fy, giro, escala = lugar[0], lugar[1], lugar[2], lugar[3], lugar[4]
            sm, altura = malha(eid)
            if not sm:
                rel['erros'].append('sem malha: ' + eid)
                continue
            x, y = x0 + fx * tam, y0 + fy * tam
            a = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, PROF))
            a.static_mesh_component.set_static_mesh(sm)
            b = sm.get_bounding_box()
            fator = (altura / max(1.0, b.max.z - b.min.z) if altura > 0 else 1.0) * (escala or 1.0)
            if altura >= 500:
                fator *= AMPLIA_PREDIO
            a.set_actor_scale3d(unreal.Vector(fator, fator, fator))
            a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0 + math.degrees(giro or 0.0)), False)
            o, e = a.get_actor_bounds(False)
            a.set_actor_location(unreal.Vector(x, y, PROF + 8 + (a.get_actor_location().z - (o.z - e.z))), False, False)
            marcar(a, '%s_%s' % (zid, eid), zid)
            rel['estruturas'] += 1

    # ---- peça central da Praça: coluna holográfica do original (Aurora), ampliada, com anel de neon
    sm = EAL.load_asset('/Game/EclipseZero/Buildings/Arquitetura/coluna_holo/SM_coluna_holo')
    praca = zonas.get('metro_centro')
    if sm and praca:
        tamp = praca.get('tiles', 15) * TILE * U * AMPLIA
        pcx = ox + praca['c'] * lado + lado / 2
        pcy = oy + praca['r'] * lado + lado / 2
        a = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(pcx, pcy, PROF))
        a.static_mesh_component.set_static_mesh(sm)
        b = sm.get_bounding_box()
        f = 1400.0 / max(1.0, b.max.z - b.min.z)
        a.set_actor_scale3d(unreal.Vector(f, f, f))
        o, e = a.get_actor_bounds(False)
        a.set_actor_location(unreal.Vector(pcx, pcy, PROF + 20 + (a.get_actor_location().z - (o.z - e.z))), False, False)
        marcar(a, 'metro_centro_coluna_holo', 'metro_centro')
        # anel de luzes no chão (caixas não giram: 32 placas pequenas formam o círculo)
        anel = [caixa(math.cos(t) * 900, math.sin(t) * 900, 15, 110, 110, 10, cor(NEON[0]), brilho=4.0, colisao=False)
                for t in [i * math.pi / 16 for i in range(32)]]
        bloco('Metropole_Praca_Centro', 'metro_centro', unreal.Vector(pcx, pcy, PROF), anel,
              [luz(0, 0, 1700, cor(NEON[0]), 1500.0, 2500.0)])
        rel['coluna_holo_m'] = round(e.z * 2 / 100, 1)

    # ---- portas: superfície ↔ Praça Central
    praca = zonas.get('metro_centro')
    tam = praca.get('tiles', 15) * TILE * U * AMPLIA
    px = ox + praca['c'] * lado + lado / 2
    py = oy + praca['r'] * lado + lado / 2 + tam * 0.3
    zs = chao_superficie(cx, cy)
    sup = unreal.Vector(cx, cy, zs + 10)
    porta('Metropole_Entrada', 'metropole', sup, 'METRÓPOLE TECNOLÓGICA · SUBNÍVEIS', 'Descer',
          unreal.Vector(px, py, PROF + 150), 0.0, 'metro_centro')
    porta('Metropole_Saida', 'metro_centro', unreal.Vector(px - 400, py, PROF + 10), 'SUPERFÍCIE', 'Subir',
          unreal.Vector(cx + 400, cy, zs + 150), 0.0, 'metropole_superficie')
    # marco da entrada na superfície (portal escuro com neon), para achar a descida
    bloco('Metropole_Marco', 'metropole', sup, [
        caixa(0, -250, 300, 80, 80, 600, cor(esc)), caixa(0, 250, 300, 80, 80, 600, cor(esc)),
        caixa(0, 0, 630, 80, 600, 80, cor(NEON[0]), brilho=3.0)],
        [luz(150, 0, 400, cor(NEON[0]), 40.0, 1200.0)],
        [letreiro('METRÓPOLE', 60, 0, 760, 0.0, 70.0, cor(NEON[0]))])
    extras(zonas, ox, oy, lado, amb)
    rel['superficie_m'] = [round(cx / 100), round(cy / 100), round(zs / 100, 1)]
    rel['praca_m'] = [round(px / 100), round(py / 100), PROF / 100]
    rel['modelos'] = len(malhas)

    # água: o volume do oceano não pode cobrir a caverna (o herói "nadaria" lá embaixo)
    for a in ATORES.get_all_level_actors():
        if 'WaterBodyOcean' in type(a).__name__:
            o, e = a.get_actor_bounds(False)
            rel['oceano_z_m'] = [round((o.z - e.z) / 100), round((o.z + e.z) / 100)]
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print('METROPOLE ' + json.dumps(rel, ensure_ascii=False))


main()
