"""Auditoria dos NPCs para o sistema MetaHuman (DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md, Etapa 1). Python puro, SEM a
Unreal aberta (lê só arquivos):
    python -I Tools/Mundo/auditar_npcs_metahuman.py
Fontes:
  - Original (Data/WebExport/runtime, campo 'valor'): WORLD_ZONES (npcs por zona), CIDADE.povo e BAIRRO.povo (Aurora),
    ROTINA (agendas), CONVERSAS; vozes em <original>/dublagem/npcs/<id>/*.mp3.
  - Unreal: pacotes de ator (Content/__ExternalActors__/EclipseZero/Maps/<mapa>) que contêm 'EZNpcCharacter'; deles
    sai o NpcId (FName gravado no pacote) e a malha (/Game/...SkeletalMeshes/...).
  - Classificação das zonas: Docs/sistemas/CIDADES_SEGURAS.md e CIDADES_PERIGOSAS.md (geradas do original).
Um personagem do original = persona.id (ou 'zona:NOME' quando não tem persona); CIDADE/BAIRRO com o mesmo id não
duplicam. Gênero: NÃO existe no original; aqui só o gênero GRAMATICAL do papel (Moradora, Capitã, Ferreira…), marcado
como estimativa. Nada é inventado: NPCs 'a criar' são os do original que ainda não estão em nenhum mapa.
Saída: Data/Mundo/auditoria_npcs_metahuman.json e imprime AUDIT_NPCS_MH {resumo}."""
import glob
import json
import os
import re
import collections

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
ORIG = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/'
MAPAS = ['L_Eclipse_Mundo', 'L_Eclipse_Mundo_8k']

# estilo visual pelo 'theme' da zona no original (proposta para escolher roupa/aparência; não muda o original)
ESTILO = {'aurora': 'medieval-fantasia', 'carmesin': 'medieval-fantasia', 'floresta': 'medieval-fantasia',
          'lagoa': 'medieval-fantasia', 'deserto': 'medieval-fantasia', 'neve': 'medieval-fantasia',
          'vulcao': 'medieval-fantasia', 'interior': 'medieval-fantasia', 'interior_pedra': 'medieval-fantasia',
          'bairro': 'medieval-fantasia', 'carmim': 'fantasia-sombria', 'metropole': 'cyberpunk',
          'interior_neon': 'cyberpunk', 'refuge': 'cyberpunk', 'tunnel': 'cyberpunk', 'tower': 'cyberpunk',
          'lab': 'cyberpunk', 'nulo': 'digital (Nexus Zero)', 'abandonada': 'pós-apocalíptico urbano'}
FEM = re.compile(r'(ora|eira|ã|esa|triz|ina|ã da|oa)$', re.I)
MAS = re.compile(r'(or|eiro|ão|ês|ino|ado|ido|eu)$', re.I)


def carregar(n):
    return json.load(open(RAIZ + 'Data/WebExport/runtime/%s.json' % n, encoding='utf-8'))['valor']


def zonas_doc(arq):
    try:
        return set(re.findall(r'^\| `([a-z0-9_]+)`', open(RAIZ + 'Docs/sistemas/' + arq, encoding='utf-8').read(), re.M))
    except OSError:
        return set()


def genero(papel):
    pal = (papel or '').replace('-', ' ').split()
    if not pal:
        return '?'
    p = pal[0]
    if FEM.search(p) and not p.lower().startswith(('guarda', 'artista', 'florista', 'viajante')):
        return 'F'
    if MAS.search(p):
        return 'M'
    return '?'


def funcao(e):
    papel = (e['papel'] or '').lower()
    serv = [s.lower() for s in e['servicos']]
    if e['missao'] or 'missoes' in serv or 'missão' in papel:
        return 'missão'
    if any(w in papel for w in ('guarda', 'soldad', 'capit', 'sentinela', 'vigia', 'patrulh')):
        return 'guarda'
    if e['mercador'] or 'loja' in serv or 'mercador' in papel or 'comerciante' in papel:
        return 'comércio'
    if serv:
        return 'serviço'
    return 'morador'


Z = carregar('WORLD_ZONES')
SEG, PER = zonas_doc('CIDADES_SEGURAS.md'), zonas_doc('CIDADES_PERIGOSAS.md')
ROT = carregar('ROTINA')
pers = collections.OrderedDict()


def add(pid, nome, zid, d, fonte):
    z = Z.get(zid, {})
    if pid in pers:
        pers[pid]['fontes'].append(fonte)
        return
    pers[pid] = {'id': pid, 'nome': nome, 'zona': zid, 'zona_nome': z.get('name', zid), 'regiao': z.get('region', ''),
                 'tema': z.get('theme', ''), 'nivel': z.get('lv'), 'estilo': ESTILO.get(z.get('theme'), '?'),
                 'seguranca': 'segura' if zid in SEG else ('perigosa' if zid in PER else '?'),
                 'modelo_original': d.get('model'), 'variante': d.get('variant'), 'meshy_original': d.get('meshy'),
                 'papel': d.get('papel', ''), 'servicos': list(d.get('servicos') or []),
                 'mercador': bool(d.get('merchant')), 'missao': bool(d.get('quest')),
                 'falas': len(d.get('lines') or d.get('ola') or []), 'temas': len(d.get('temas') or []),
                 'rotina': pid in ROT, 'fontes': [fonte], 'chaves': {pid, '%s:%s' % (zid, nome)}}


for zid, z in Z.items():
    for n in z.get('npcs') or []:
        p = n.get('persona') or {}
        d = dict(p)
        d.update({'model': n.get('model'), 'variant': n.get('variant'), 'merchant': n.get('merchant'),
                  'quest': n.get('quest'), 'lines': n.get('lines')})
        add(p.get('id') or '%s:%s' % (zid, n['name']), n['name'], zid, d, 'WORLD_ZONES')
for fonte, dados, zpad in (('CIDADE', carregar('CIDADE'), 'aurora'), ('BAIRRO', carregar('BAIRRO'), 'aurora_bairro')):
    for p in dados.get('povo') or []:
        add(p['id'], p.get('nome', p['id']), p.get('zona', zpad), p, fonte)

# vozes do original
vozes = {}
dv = ORIG + 'dublagem/npcs/'
for d in sorted(os.listdir(dv)) if os.path.isdir(dv) else []:
    vozes[d] = len(glob.glob(dv + d + '/*.mp3'))
for e in pers.values():
    cand = [e['id'], e['id'].split(':')[-1].lower().replace(' ', '_'), e['nome'].lower().replace(' ', '_')]
    e['voz'] = next((c for c in cand if c in vozes), None)
    e['falas_dubladas'] = vozes.get(e['voz'], 0) if e['voz'] else 0
    e['funcao'] = funcao(e)
    e['genero_papel'] = genero(e['papel'])
usadas = {e['voz'] for e in pers.values() if e['voz']}
# gênero pela VOZ usada no original (manifesto js/assets/vozes_npcs.js, vozes prontas do ElevenLabs): o sinal mais
# confiável que o original tem; quem não tem voz fica '?'
VOZ_F = {'lily', 'sarah', 'jessica', 'bella', 'alice', 'matilda', 'laura'}
VOZ_M = {'roger', 'chris', 'adam', 'brian', 'liam', 'harry', 'charlie', 'daniel', 'eric', 'callum', 'will', 'bill', 'george'}
try:
    _t = open(ORIG + 'js/assets/vozes_npcs.js', encoding='utf-8').read()
    MANIF = json.loads(re.search(r'const VOZES_NPC = (\{.*?\});', _t, re.S).group(1))
except (OSError, AttributeError, ValueError):
    MANIF = {}
for e in pers.values():
    vz = (MANIF.get(e['voz']) or {}).get('voz') if e['voz'] else None
    e['voz_original'] = vz
    e['genero_voz'] = 'F' if vz in VOZ_F else ('M' if vz in VOZ_M else '?')

# Unreal: atores EZNpcCharacter dos dois mapas
todas_chaves = {}
for e in pers.values():
    for k in e['chaves']:
        todas_chaves[k.upper()] = e['id']
ue = []
for mapa in MAPAS:
    for f in glob.glob(RAIZ + 'Content/__ExternalActors__/EclipseZero/Maps/%s/**/*.uasset' % mapa, recursive=True):
        b = open(f, 'rb').read()
        if b'EZNpcCharacter' not in b:
            continue
        ss = [s.decode('utf-8', 'replace') for s in re.findall(rb'[\x20-\x7e\xc0-\xff]{3,120}', b)]
        # nomes com acento (ÍTALO, INÊS…) ficam em UTF-16 no pacote
        ss += [s.decode('utf-16-le', 'replace') for s in re.findall(rb'(?:[\x20-\x7e\xc0-\xff]\x00){3,120}', b)]
        npc_id = next((s for s in ss if s.upper() in todas_chaves), None) or \
            next((s for s in ss if re.match(r'^[a-z0-9_]+:[^/]+$', s) or re.match(r'^(aur|met|mes|pub|nz|ruc|cm|pm|mo)_[a-z_]+$', s)), None)
        malha = next((s.split('/')[-1] for s in ss if '/SkeletalMeshes/' in s), None)
        mh = any('/MetaHumans/' in s for s in ss)
        ue.append({'mapa': mapa, 'npc_id': npc_id, 'original': todas_chaves.get((npc_id or '').upper()),
                   'malha': (malha or '')[:40] or None, 'metahuman': mh, 'pacote': os.path.basename(f)})

por_orig = collections.defaultdict(list)
for u in ue:
    if u['original']:
        por_orig[u['original']].append(u['mapa'])
for e in pers.values():
    e['na_unreal'] = sorted(set(por_orig.get(e['id'], [])))
    e['copias_unreal'] = len(por_orig.get(e['id'], []))
    e['chaves'] = sorted(e['chaves'])

res = {
    'original': {'personagens': len(pers), 'entradas_WORLD_ZONES': sum(len(z.get('npcs') or []) for z in Z.values()),
                 'zonas_com_npc': len({e['zona'] for e in pers.values()}), 'com_rotina': sum(e['rotina'] for e in pers.values()),
                 'com_voz': sum(1 for e in pers.values() if e['voz']), 'falas_dubladas': sum(e['falas_dubladas'] for e in pers.values()),
                 'pastas_de_voz': len(vozes), 'vozes_sem_personagem': sorted(set(vozes) - usadas)},
    'unreal': {'atores': len(ue), 'por_mapa': dict(collections.Counter(u['mapa'] for u in ue)),
               'sem_correspondencia': [u['npc_id'] for u in ue if not u['original']],
               'malhas': dict(collections.Counter(u['malha'] for u in ue)), 'metahuman': sum(u['metahuman'] for u in ue),
               'personagens_com_copia_dupla': sorted(k for k, v in por_orig.items() if len(v) > 1)},
    'cruzamento': {'ja_na_unreal': sum(1 for e in pers.values() if e['na_unreal']),
                   'a_criar': sum(1 for e in pers.values() if not e['na_unreal'])},
    'por_estilo': dict(collections.Counter(e['estilo'] for e in pers.values())),
    'por_seguranca': dict(collections.Counter(e['seguranca'] for e in pers.values())),
    'por_funcao': dict(collections.Counter(e['funcao'] for e in pers.values())),
    'genero_papel': dict(collections.Counter(e['genero_papel'] for e in pers.values())),
    'genero_voz': dict(collections.Counter(e['genero_voz'] for e in pers.values())),
    # corpo atual na Unreal × gênero da voz (camponesa = único corpo feminino entre as malhas do Meshy)
    'corpo_trocado': sorted({'%s (voz %s, corpo %s)' % (u['original'], pers[u['original']]['genero_voz'], u['malha'])
                             for u in ue if u['original'] and pers[u['original']]['genero_voz'] != '?'
                             and (('camponesa' in (u['malha'] or '')) != (pers[u['original']]['genero_voz'] == 'F'))}),
    'personagens': list(pers.values()), 'atores_unreal': ue,
}
json.dump(res, open(RAIZ + 'Data/Mundo/auditoria_npcs_metahuman.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('AUDIT_NPCS_MH ' + json.dumps({k: res[k] for k in ('original', 'unreal', 'cruzamento', 'por_estilo', 'por_seguranca',
                                                         'por_funcao', 'genero_papel')}, ensure_ascii=False))
