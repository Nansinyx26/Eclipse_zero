"""Gera Tools/ArmorPipeline/Carmesin/encaixe_<classe>.json (configuração do vestir_previa/vestir_exportar) para os
5 heróis de classe vestidos com os conjuntos Level 30 de Ruínas de Carmesin, no corpo MetaHuman do Kael v2.
    python -I Tools/ArmorPipeline/Carmesin/gerar_encaixes.py
Valores-base = os do Kael (encaixe_kael.json), ajustados por classe em AJUSTES depois das prévias.
Corpo (m, olhando para -Y, esquerda = +X): pescoço 1,58; cabeça 1,69; ombro (upperarm) 0,21/1,48; mão 0,54/1,06;
pelve 0,94; joelho 0,49; tornozelo 0,09."""
import copy
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
RAW = 'SourceArt/Armor/Raw/Carmesin/'
CLASSES = ['guerreiro', 'mago', 'assassino', 'patrulheiro', 'guardiao']
JUNTAR_CAPA = {'thigh': 'pelvis', 'calf': 'pelvis', 'foot': 'pelvis', 'ball': 'pelvis', 'upperarm': 'clavicle',
               'lowerarm': 'clavicle', 'hand': 'clavicle'}
# ordem = ordem de exportação (camadas_abaixo precisa da peça de baixo já exportada)
BASE = {
    'calca': {'z': [0.07, 1.10], 'xy': [0, -0.01], 'sx': 1.0, 'sy': 1.0},
    'botas': {'metade': 'x+', 'auto_pe': True, 'z': [-0.03, 0.52], 'xy': [0.143, -0.06], 'espelhar': True,
              'camadas_abaixo': ['calca']},
    'peitoral': {'larg': 0.80, 'topo': 1.66, 'xy': [0, -0.01], 'camadas_abaixo': ['calca']},
    'luvas': {'metade': 'x+', 'seg': ['hand_l', 'middle_03_l:ponta'], 'estender': [0.12, 0.005], 'rolo': 0,
              'esc': 1.05, 'sx': 1.2, 'sy': 1.2, 'pose': {'maos': ['l', 'r']}, 'espelhar': True},
    'capa': {'z': [0.30, 1.62], 'xy': [0, 0.14], 'juntar_ossos': JUNTAR_CAPA, 'camadas_abaixo': ['peitoral']},
    'amuleto': {'z': [1.16, 1.56], 'xy': [0, -0.15], 'camadas_abaixo': ['peitoral']},
    'capuz': {'z': [1.42, 1.98], 'xy': [0, 0.0], 'osso_unico': 'head'},
}
# ajustes por classe (chave -> campos que substituem os da BASE)
AJUSTES = {
    'guerreiro': {},
    'mago': {},
    'assassino': {},
    'patrulheiro': {},
    'guardiao': {},
}

for c in CLASSES:
    pecas = {}
    for nome, p in BASE.items():
        q = copy.deepcopy(p)
        q.update(copy.deepcopy(AJUSTES[c].get(nome, {})))
        q['arquivo'] = RAW + c + '/' + nome + '.glb'
        q['slug'] = nome
        pecas[nome] = q
    cfg = {'_doc': 'Gerado por gerar_encaixes.py: não edite à mão.', 'corpo': 'Data/MetaHuman/Kael/SKM_Kael_Corpo_v2.fbx',
           'saida': 'Data/ArmorPipeline/%s/' % c.capitalize(), 'prefixo': c.capitalize(),
           'previa': 'Saved/ArmorPipeline/Carmesin/%s/' % c, 'previa_reduzir': 0.03,
           'camera': {'centro': [0, 0, 0.98], 'escala': 2.15}, 'pecas': pecas}
    json.dump(cfg, open(os.path.join(AQUI, 'encaixe_%s.json' % c), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('GERAR_ENCAIXES ok: ' + ', '.join(CLASSES))
