"""Inventário dos assets do Eclipse Zero web (projeto original), só leitura.

Uso:
    python -I inventario_assets.py <pasta_do_projeto_web> <pasta_de_saida>

Percorre o projeto original sem alterar nada e grava:
    <saida>/inventario_assets.csv   uma linha por arquivo de recurso
    <saida>/inventario_resumo.json  totais por categoria (usado pelo INVENTARIO_ASSETS.md)

Para cada GLB lê apenas o cabeçalho e o bloco JSON (não carrega a malha): malhas, triângulos,
esqueleto (skins/juntas), animações, materiais, imagens embutidas e extensões (ex.: Draco).
Arquivos que são ponteiros do Git LFS (o ZIP do GitHub não traz o conteúdo) ficam marcados
como "LFS_AUSENTE", com o tamanho real que o ponteiro informa.
"""
import csv
import json
import os
import re
import struct
import sys

EXT_RECURSO = {
    '.glb': 'modelo', '.gltf': 'modelo', '.fbx': 'modelo', '.stl': 'modelo', '.blend': 'fonte_blender',
    '.png': 'imagem', '.webp': 'imagem', '.jpg': 'imagem', '.jpeg': 'imagem',
    '.mp3': 'audio', '.wav': 'audio', '.ogg': 'audio',
}
PULAR = ('node_modules', '.git', os.path.join('js', 'vendor'), '.cache_criacao')

# (prefixo do caminho relativo, categoria Unreal, destino em Content/EclipseZero)
REGRAS = [
    ('assets/modelos/armaduras/', 'Armadura de herói', 'Armors/Heroes'),
    ('assets/modelos/', 'Herói', 'Characters/Heroes'),
    ('assets/armaduras_extras/', 'Armadura extra', 'Armors/Extras'),
    ('assets/armas/', 'Arma', 'Weapons'),
    ('assets/models/armas/', 'Arma (cenário/loja)', 'Weapons/World'),
    ('assets/Creatures/Enemies/', 'Inimigo', 'Characters/Enemies'),
    ('assets/Creatures/Prototypes/', 'Criatura (protótipo)', 'Characters/Creatures/Prototypes'),
    ('assets/Creatures/', 'Criatura', 'Characters/Creatures'),
    ('assets/npcs/', 'NPC', 'NPCs'),
    ('assets/estruturas_ambiente/', 'Construção', 'Buildings'),
    ('assets/models/estruturas/', 'Construção', 'Buildings'),
    ('assets/models/arquitetura/', 'Construção', 'Buildings/Architecture'),
    ('assets/models/cenario/', 'Cenário', 'Environments/Props'),
    ('assets/models/natureza/', 'Vegetação', 'Environments/Nature'),
    ('assets/models/utensilios/', 'Utensílio', 'Environments/Props'),
    ('assets/models/previews/', 'Prévia', 'UI/Previews'),
    ('assets/Composição_de_Plantas/', 'Vegetação', 'Environments/Nature'),
    ('assets/baús/', 'Baú', 'Environments/Props/Chests'),
    ('assets/GM/', 'GM (a classificar)', 'Environments/GM'),
    ('assets/Criar_Personagem/', 'Criação de personagem', 'Characters/Creator'),
    ('assets/cabelos/', 'Cabelo', 'Characters/Creator/Hair'),
    ('assets/personagens/barbas/', 'Barba', 'Characters/Creator/Beards'),
    ('assets/_retopo/', 'Derivado (retopologia)', '-'),
    ('assets/extra/', 'Extra', '-'),
    ('assets/tex_hd/', 'Textura HD', 'Textures'),
    ('assets/music/', 'Música', 'Audio/Music'),
    ('assets/musica/', 'Música', 'Audio/Music'),
    ('assets/sfx/', 'Efeito sonoro', 'Audio/SFX'),
    ('dublagem/', 'Dublagem', 'Audio/VO'),
    ('assets/selecionar_personagem/', 'Interface', 'UI/CharacterSelect'),
    ('assets/icons/', 'Interface', 'UI/Icons'),
    ('assets/images/', 'Interface', 'UI/Images'),
    ('assets/backgroundstory/', 'História (arte)', 'UI/Story'),
    ('assets/referencias/', 'Referência', '-'),
    ('assets/fontes/', 'Fonte (Blender)', '-'),
    ('capturas_armaduras/', 'Captura', '-'),
    ('docs/', 'Documentação', '-'),
    ('Edifício_Cyberpunk', 'Construção', 'Buildings'),
]


def classificar(rel):
    for prefixo, cat, destino in REGRAS:
        if rel.startswith(prefixo):
            return cat, destino
    return 'Outro', '-'


def ponteiro_lfs(caminho, tamanho):
    if tamanho > 2048:
        return None
    with open(caminho, 'rb') as f:
        t = f.read(400)
    if not t.startswith(b'version https://git-lfs'):
        return None
    m = re.search(rb'size (\d+)', t)
    return int(m.group(1)) if m else 0


def ler_glb(caminho):
    with open(caminho, 'rb') as f:
        cab = f.read(12)
        if len(cab) < 12 or cab[:4] != b'glTF':
            return {'erro': 'cabeçalho inválido'}
        tam_json, tipo = struct.unpack('<I4s', f.read(8))
        if tipo != b'JSON':
            return {'erro': 'sem bloco JSON'}
        g = json.loads(f.read(tam_json).decode('utf-8', 'replace'))
    acc = g.get('accessors', [])
    tris = 0
    prims = 0
    for m in g.get('meshes', []):
        for p in m.get('primitives', []):
            prims += 1
            if p.get('mode', 4) != 4:
                continue
            if 'indices' in p and p['indices'] < len(acc):
                tris += acc[p['indices']].get('count', 0) // 3
            elif 'POSITION' in p.get('attributes', {}):
                i = p['attributes']['POSITION']
                if i < len(acc):
                    tris += acc[i].get('count', 0) // 3
    skins = g.get('skins', [])
    anims = g.get('animations', [])
    imgs = g.get('images', [])
    return {
        'malhas': len(g.get('meshes', [])),
        'primitivas': prims,
        'triangulos': tris,
        'skins': len(skins),
        'juntas': max((len(s.get('joints', [])) for s in skins), default=0),
        'animacoes': len(anims),
        'nomes_animacoes': '|'.join(a.get('name', '?') for a in anims)[:300],
        'materiais': len(g.get('materials', [])),
        'imagens': len(imgs),
        'extensoes': '|'.join(g.get('extensionsUsed', [])),
        'gerador': g.get('asset', {}).get('generator', '')[:60],
    }


def main():
    raiz, saida = sys.argv[1], sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    linhas = []
    for r, ds, fs in os.walk(raiz):
        rel_dir = os.path.relpath(r, raiz)
        if any(rel_dir == p or rel_dir.startswith(p + os.sep) for p in PULAR):
            ds[:] = []
            continue
        for nome in fs:
            ext = os.path.splitext(nome)[1].lower()
            if ext not in EXT_RECURSO:
                continue
            caminho = os.path.join(r, nome)
            rel = os.path.relpath(caminho, raiz).replace('\\', '/')
            if rel.startswith('js/'):
                continue  # dados convertidos do jogo web, não são recursos de origem
            tam = os.path.getsize(caminho)
            cat, destino = classificar(rel)
            lfs = ponteiro_lfs(caminho, tam)
            linha = {
                'nome': nome, 'caminho': rel, 'formato': ext[1:], 'tipo': EXT_RECURSO[ext],
                'categoria': cat, 'destino_unreal': destino,
                'bytes': lfs if lfs is not None else tam,
                'situacao': 'LFS_AUSENTE' if lfs is not None else 'PRESENTE',
                'importacao': 'nao_aplicavel' if destino == '-' else 'pendente',
            }
            if ext == '.glb' and lfs is None:
                try:
                    linha.update(ler_glb(caminho))
                except Exception as e:  # registra e segue: um GLB ruim não para o inventário
                    linha['erro'] = str(e)[:120]
            linhas.append(linha)

    campos = ['categoria', 'destino_unreal', 'nome', 'caminho', 'formato', 'tipo', 'bytes', 'situacao',
              'importacao', 'malhas', 'primitivas', 'triangulos', 'skins', 'juntas', 'animacoes',
              'nomes_animacoes', 'materiais', 'imagens', 'extensoes', 'gerador', 'erro']
    linhas.sort(key=lambda x: (x['categoria'], x['caminho']))
    with open(os.path.join(saida, 'inventario_assets.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction='ignore')
        w.writeheader()
        w.writerows(linhas)

    resumo = {}
    for l in linhas:
        k = (l['categoria'], l['tipo'])
        r = resumo.setdefault('%s · %s' % k, {'arquivos': 0, 'bytes': 0, 'lfs_ausentes': 0,
                                               'com_esqueleto': 0, 'com_animacao': 0, 'draco': 0})
        r['arquivos'] += 1
        r['bytes'] += l['bytes']
        r['lfs_ausentes'] += l['situacao'] == 'LFS_AUSENTE'
        r['com_esqueleto'] += bool(l.get('skins'))
        r['com_animacao'] += bool(l.get('animacoes'))
        r['draco'] += 'draco' in l.get('extensoes', '').lower()
    with open(os.path.join(saida, 'inventario_resumo.json'), 'w', encoding='utf-8') as f:
        json.dump(resumo, f, ensure_ascii=False, indent=1, sort_keys=True)
    print('arquivos:', len(linhas))
    for k in sorted(resumo):
        print(k, resumo[k])


if __name__ == '__main__':
    main()
