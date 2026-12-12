"""Gera ASSET_MANIFEST.csv (raiz do projeto): todos os recursos do original e a situação de cada um.

Uso: python -I Tools/Inventario/gerar_manifest.py
Entrada: Docs/Inventario/inventario_assets.csv (inventario_assets.py) + Docs/Inventario/importados.json.
Situações: IMPORTADO · IMPORTADO_COM_PROBLEMA · PENDENTE · PENDENTE_COM_PROBLEMA · NAO_IMPORTAR · LFS_AUSENTE.
"""
import csv
import json
import os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
INV = os.path.join(RAIZ, 'Docs', 'Inventario', 'inventario_assets.csv')
REG = os.path.join(RAIZ, 'Docs', 'Inventario', 'importados.json')
SAIDA = os.path.join(RAIZ, 'ASSET_MANIFEST.csv')


def main():
    with open(REG, encoding='utf-8') as f:
        reg = json.load(f)
    importados = reg['importados']
    problemas_cat = reg.get('problemas_por_categoria', {})
    linhas = []
    contagem = {}
    with open(INV, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            imp = importados.get(r['caminho'])
            problema = ''
            if imp:
                problema = imp.get('problema', '')
                situacao = 'IMPORTADO_COM_PROBLEMA' if problema else 'IMPORTADO'
            elif r['situacao'] == 'LFS_AUSENTE':
                situacao = 'LFS_AUSENTE'
            elif r['destino_unreal'] == '-':
                situacao = 'NAO_IMPORTAR'
            else:
                problema = problemas_cat.get(r['categoria'], '')
                if r.get('erro'):
                    problema = (problema + '; ' if problema else '') + 'leitura do GLB: ' + r['erro']
                situacao = 'PENDENTE_COM_PROBLEMA' if problema else 'PENDENTE'
            contagem[situacao] = contagem.get(situacao, 0) + 1
            linhas.append({
                'situacao': situacao, 'categoria': r['categoria'], 'tipo': r['tipo'], 'formato': r['formato'],
                'nome': r['nome'], 'caminho_original': r['caminho'], 'bytes': r['bytes'],
                'destino_unreal': imp['unreal'] if imp else r['destino_unreal'],
                'data_importacao': imp.get('data', '') if imp else '',
                'triangulos': r.get('triangulos', ''), 'esqueleto_juntas': r.get('juntas', ''),
                'animacoes': r.get('animacoes', ''), 'problema': problema,
            })
    campos = list(linhas[0].keys())
    with open(SAIDA, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)
    print('ASSET_MANIFEST.csv:', len(linhas), 'recursos', contagem)


if __name__ == '__main__':
    main()
