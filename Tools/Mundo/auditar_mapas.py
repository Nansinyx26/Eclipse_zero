"""Auditoria dos mapas, regiões, cidades, masmorras e conexões do jogo original (Fase 7 da sessão 10).
    python -I Tools/Mundo/auditar_mapas.py
Lê só os dados exportados do original (Data/WebExport/runtime: WORLD_REGIONS, WORLD_ZONES, WORLD_MASMORRAS,
WORLD_FAIXAS, WORLD_START) e escreve:
  Docs/sistemas/MAPAS_E_REGIOES.md   regiões, zonas, masmorras, portais, segredos e o que já existe na Unreal
  Docs/sistemas/CIDADES_SEGURAS.md   assentamentos seguros (marcas do original) e situação de cada um
  Docs/sistemas/CIDADES_PERIGOSAS.md assentamentos e regiões urbanas hostis (marcas do original) e situação
Regras de classificação (só marcas do original, nada inventado):
  segura   = hub sem acampamentos, ou 'seguro' verdadeiro, ou 'cidade' (Aurora e interiores, Pulso Neon)
  perigosa = vila com nome e acampamentos de inimigos, território 'forte' com acampamentos, ou zona com
             acampamentos nas regiões urbanas hostis (temas abandonada, carmim, nulo, metropole, tower, lab)
"""
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RT = os.path.join(RAIZ, 'Data', 'WebExport', 'runtime')
DOCS = os.path.join(RAIZ, 'Docs', 'sistemas')


def ler(nome):
    with open(os.path.join(RT, nome + '.json'), encoding='utf-8') as f:
        d = json.load(f)
    return d['valor'] if isinstance(d, dict) and 'valor' in d else d


REG = ler('WORLD_REGIONS')
REG = list(REG.values()) if isinstance(REG, dict) else REG
ZON = ler('WORLD_ZONES')
MAS = ler('WORLD_MASMORRAS')
FAIX = ler('WORLD_FAIXAS')
START = ler('WORLD_START')
REG_POR_ID = {r['id']: r for r in REG}

# O que já existe na Unreal (sessões 5–8): Velmora (zonas originais) e o Refúgio da Aurora com interiores.
CONSTRUIDO = {'velmora': 'Velmora: zonas originais com estruturas, lobos, baús, moradores e loja (sem relevo/água/mata)',
              'aurora': 'Aurora: praça, Bairro da Muralha, 5 interiores, moradores com rotina, loja (lugar provisório)'}
ZONAS_CONSTRUIDAS_AURORA = {'aurora', 'aurora_bairro', 'aurora_taverna', 'aurora_hospedaria', 'aurora_conselho',
                            'aurora_quartel', 'aurora_animais'}
URBANO_HOSTIL = {'abandonada', 'carmim', 'nulo', 'metropole', 'tower', 'lab', 'carmesin'}


def camps(z):
    return len(z.get('camps') or [])


def npcs(z):
    return len(z.get('npcs') or [])


def lv(z):
    v = z.get('lv')
    return '%s–%s' % (v[0], v[1]) if isinstance(v, list) else str(v)


def situacao(z):
    if z['id'] in ZONAS_CONSTRUIDAS_AURORA:
        return 'construída (Aurora)'
    if z['region'] == 'velmora' and not z.get('instancia'):
        return 'estruturas e inimigos (Velmora)'
    return 'não construída'


def segura(z):
    if z.get('instancia'):                     # andares de masmorra ficam na tabela de masmorras
        return False
    return bool(z.get('cidade')) or bool(z.get('seguro')) or (bool(z.get('hub')) and camps(z) == 0)


def perigosa(z):
    if z.get('instancia') or segura(z) or camps(z) == 0:
        return False
    return bool(z.get('vila')) or z.get('territorio') == 'forte' or z.get('theme') in URBANO_HOSTIL


zonas = list(ZON.values())
mas = list(MAS.items()) if isinstance(MAS, dict) else list(enumerate(MAS))

# ---------------- MAPAS_E_REGIOES.md ----------------------------------------------------------------
L = ['# Mapas e regiões do Eclipse Zero (auditoria do original)', '',
     'Gerado por `Tools/Mundo/auditar_mapas.py` a partir de `Data/WebExport/runtime/` (dados lidos do jogo web rodando).',
     'Nomes, níveis, temas e ligações são os do original; nada aqui é inventado. Escala: `TILE` = 56 unidades = 1,65 m;',
     '34 unidades = 1 m. O plano de construção está em `MUNDO_REGIOES.md`; cidades em `CIDADES_SEGURAS.md` e',
     '`CIDADES_PERIGOSAS.md`.', '',
     '## Resumo', '',
     '| Item | Quantidade |', '|---|---|',
     '| Regiões | %d |' % len(REG), '| Zonas (inclui interiores e andares de masmorra) | %d |' % len(zonas),
     '| Zonas de superfície | %d |' % sum(1 for z in zonas if not z.get('instancia')),
     '| Andares de masmorra (instâncias) | %d |' % sum(1 for z in zonas if z.get('instancia')),
     '| Masmorras | %d |' % len(mas), '| Zonas com portal de viagem | %d |' % sum(1 for z in zonas if z.get('portal')),
     '| Zonas com segredo | %d |' % sum(1 for z in zonas if z.get('secret')),
     '| Terminais com falas | %d |' % sum(1 for z in zonas if z.get('terminal')),
     '| Assentamentos seguros | %d |' % sum(1 for z in zonas if segura(z)),
     '| Assentamentos/zonas urbanas hostis | %d |' % sum(1 for z in zonas if perigosa(z)),
     '| Início do jogo | `%s` |' % (START if isinstance(START, str) else json.dumps(START, ensure_ascii=False)), '',
     '## Regiões (mapa-múndi do original)', '',
     '| Ordem | Região | Bioma | Níveis | Posição no mapa (at, r) | Hub | Chefe | Aberta | Zonas | Situação na Unreal |',
     '|---|---|---|---|---|---|---|---|---|---|']
for r in sorted(REG, key=lambda r: r.get('order', 0)):
    n = sum(1 for z in zonas if z['region'] == r['id'] and not z.get('instancia'))
    sit = CONSTRUIDO.get(r['id'], 'não construída')
    if r['id'] == 'carmesin':
        sit = CONSTRUIDO['aurora'] + '; demais zonas não construídas'
    L.append('| %s | %s (`%s`) | %s | %s | %s, %s | `%s` | %s | %s | %d | %s |' % (
        r.get('order'), r['name'], r['id'], r.get('biome', ''), '%s–%s' % tuple(r['lv']), r['at'], r.get('r'),
        r.get('hub'), (r.get('boss') or {}).get('name', ''), 'sim' if r.get('open') else 'não', n, sit))
L += ['', '## Faixas de progressão', '']
for f in (FAIX if isinstance(FAIX, list) else FAIX.values()):
    L.append('- %s' % json.dumps(f, ensure_ascii=False))
L += ['', '## Zonas por região', '',
      'Colunas: grade (r, c) dentro da região · nível · tema · lado em tiles · acampamentos de inimigos · NPCs · marcas.', '']
for r in sorted(REG, key=lambda r: r.get('order', 0)):
    L += ['### %s (`%s`)' % (r['name'], r['id']), '', '| Zona | Nome | Grade | Nível | Tema | Tiles | Acamp. | NPCs | Marcas | Unreal |',
          '|---|---|---|---|---|---|---|---|---|---|']
    for z in sorted((z for z in zonas if z['region'] == r['id'] and not z.get('instancia')), key=lambda z: (z['r'], z['c'])):
        marcas = [m for m in ('hub', 'seguro', 'cidade', 'portal', 'aberto') if z.get(m)]
        if z.get('vila'):
            marcas.append('vila: %s' % z['vila'].get('nome'))
        if z.get('territorio'):
            marcas.append('território: %s' % z['territorio'])
        if z.get('secret'):
            marcas.append('segredo')
        if z.get('terminal'):
            marcas.append('terminal')
        if z.get('distrito'):
            marcas.append('distrito: %s' % z['distrito'])
        L.append('| `%s` | %s | %s, %s | %s | %s | %s | %d | %d | %s | %s |' % (
            z['id'], z['name'], z['r'], z['c'], lv(z), z['theme'], z.get('tiles'), camps(z), npcs(z),
            ', '.join(marcas), situacao(z)))
    L.append('')
L += ['## Masmorras (níveis à parte, entrada por portal na zona)', '',
      '| Masmorra | Nome | Região | Zona de entrada | Oculta | Tema | Nível | Inimigos | Chefe | Andares |',
      '|---|---|---|---|---|---|---|---|---|---|']
for k, m in mas:
    andares = sum(1 for z in zonas if z.get('instancia') == k)
    L.append('| `%s` | %s | %s | `%s` | %s | %s | %s | %s | %s | %d |' % (
        k, m.get('nome'), m.get('reg'), m.get('zona'), 'sim' if m.get('oculta') else 'não', m.get('tema'), m.get('lv'),
        ', '.join(m.get('mobs') or []), (m.get('chefe') or {}).get('nome', ''), andares))
L += ['', '## Conexões', '',
      '- **Dentro de cada região:** as zonas são vizinhas na grade (r, c) e o jogador passa andando de uma para outra.',
      '- **Portais de viagem** (zonas marcadas `portal`): %s.' % ', '.join('`%s`' % z['id'] for z in zonas if z.get('portal')),
      '- **Entre regiões:** pelo mapa-múndi (posição `at` de cada região) e pelos portais dos hubs. No mundo contínuo da',
      '  Unreal as regiões ficam nas posições do mapa-múndi, ligadas por estradas e terreno de transição (conteúdo novo,',
      '  marcado como tal em `MUNDO_REGIOES.md`).',
      '- **Masmorras:** entrada na zona indicada; níveis à parte com carregamento (permitido para áreas especiais).', '']
with open(os.path.join(DOCS, 'MAPAS_E_REGIOES.md'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(L))


# ---------------- CIDADES_SEGURAS.md / CIDADES_PERIGOSAS.md ------------------------------------------
def tabela(filtro):
    out = ['| Zona | Nome | Região | Nível | Tema | NPCs | Acamp. | Marcas | Situação na Unreal |', '|---|---|---|---|---|---|---|---|---|']
    for z in sorted((z for z in zonas if filtro(z)), key=lambda z: (REG_POR_ID[z['region']].get('order', 0), z['r'], z['c'])):
        marcas = [m for m in ('hub', 'seguro', 'cidade', 'portal') if z.get(m)]
        if z.get('vila'):
            marcas.append('vila: %s' % z['vila'].get('nome'))
        if z.get('territorio'):
            marcas.append('território: %s' % z['territorio'])
        if z.get('predio'):
            marcas.append('prédio: %s' % z['predio'])
        out.append('| `%s` | %s | %s | %s | %s | %d | %d | %s | %s |' % (
            z['id'], z['name'], REG_POR_ID[z['region']]['name'], lv(z), z['theme'], npcs(z), camps(z),
            ', '.join(marcas), situacao(z)))
    return out


S = ['# Cidades seguras', '', 'Gerado por `Tools/Mundo/auditar_mapas.py`. Critério (marcas do original): hub sem acampamentos de inimigos,',
     'zona `seguro`, ou zona `cidade` (Refúgio da Aurora e interiores, Pulso Neon). %d zonas.' % sum(1 for z in zonas if segura(z)), '',
     'Direção visual pedida: iluminação acolhedora, ruas organizadas, arquitetura preservada, vegetação e decoração,',
     'mercados movimentados, NPCs com rotina, zona de proteção (sem combate hostil).', ''] + tabela(segura) + [
     '', '## Situação', '- Construída: Refúgio da Aurora (praça, Bairro da Muralha, taverna, hospedaria, conselho, quartel, viveiro).',
     '- Todas as outras: não construídas. Ordem e progresso em `ESTADO_ATUAL.md`.', '']
with open(os.path.join(DOCS, 'CIDADES_SEGURAS.md'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(S))
P = ['# Cidades e assentamentos perigosos', '',
     'Gerado por `Tools/Mundo/auditar_mapas.py`. Critério (marcas do original): vila com nome e acampamentos de inimigos,',
     'território `forte` com acampamentos, ou zona com acampamentos nas regiões urbanas hostis (temas abandonada, carmim,',
     'nulo, metrópole, torre, laboratório, carmesin). %d zonas.' % sum(1 for z in zonas if perigosa(z)), '',
     'Direção visual pedida: arquitetura degradada, ruas perigosas, fortificações, inimigos e chefes, iluminação sombria',
     'sem prejudicar a visibilidade, identidade própria por região (cada uma com paleta e composição diferentes).', ''] + tabela(perigosa) + [
     '', '## Situação', '- Velmora: Forte Abandonado e Acampamento dos Caçadores têm estruturas e lobos; sem ambientação própria.',
     '- Todas as outras: não construídas.', '']
with open(os.path.join(DOCS, 'CIDADES_PERIGOSAS.md'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(P))
print(json.dumps({'regioes': len(REG), 'zonas': len(zonas), 'seguras': sum(1 for z in zonas if segura(z)),
                  'perigosas': sum(1 for z in zonas if perigosa(z)), 'masmorras': len(mas)}))
