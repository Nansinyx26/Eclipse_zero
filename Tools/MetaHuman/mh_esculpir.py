"""Esculpe o rosto de um MetaHuman por um preset de landmarks (roda no editor; não usa a nuvem):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_esculpir.py <caminho do asset> <preset>
Mesmas chamadas de example_sculpt_face.py do MetaHuman Creator: get_face_landmarks, translate_face_landmarks,
commit_face_state. Grupos de landmarks (x lateral, y frente, z altura, cm) medidos em mh_variantes_rosto.py.

Preset 'kael' (Kael Veyron; base = preset Mateo do Core Data, o mais próximo entre 8 comparados; assets/images/kael_ficha.jpg, kael_frente.jpg, selecionar_personagem/rosto_kael.jpeg):
rosto jovem e magro, mandíbula marcada e um pouco larga, queixo firme, maçãs altas, nariz reto e estreito,
boca média de lábios finos, sobrancelhas grossas, retas e baixas (olhar intenso).
Imprime MH_ESCULPIR {json}.
"""
import json
import sys

import unreal

GRUPOS = {
    'nariz': [64, 65, 45, 67, 31, 47, 5, 74, 70, 6],
    'boca': [34, 49, 50, 32, 48, 9, 16, 4, 3, 30, 62],
    'olho_e': [52, 51, 44, 22, 33, 53],
    'olho_d': [36, 35, 20, 18, 19, 37],
    'sobrancelhas': [10, 26, 77, 24, 78, 25],
    'mandibula': [46, 68, 1, 28, 43, 63],
    'queixo': [8, 12],
    'largura': [29, 2, 21, 55, 41, 58, 23, 66],
}


def centro(P, idx):
    return [sum(P[i][k] for i in idx) / float(len(idx)) for k in range(3)]


def somar(d, i, v):
    a = d.get(i, (0.0, 0.0, 0.0))
    d[i] = (a[0] + v[0], a[1] + v[1], a[2] + v[2])


def preset_kael(P):
    d = {}
    for i in GRUPOS['mandibula']:                      # mandíbula marcada
        somar(d, i, (P[i][0] * 0.12, 0.0, 0.0))
    for i in GRUPOS['queixo']:                         # queixo firme, um pouco à frente
        somar(d, i, (0.0, 0.6, -0.3))
    for i in GRUPOS['largura']:                        # maçãs um pouco mais altas, rosto magro
        somar(d, i, (P[i][0] * -0.03, 0.0, 0.25))
    c = centro(P, GRUPOS['nariz'])                     # nariz reto e mais estreito
    for i in GRUPOS['nariz']:
        somar(d, i, ((P[i][0] - c[0]) * -0.15, 0.0, 0.0))
    c = centro(P, GRUPOS['boca'])                      # boca um pouco menor
    for i in GRUPOS['boca']:
        somar(d, i, ((P[i][0] - c[0]) * -0.06, 0.0, 0.0))
    for i in GRUPOS['sobrancelhas']:                   # sobrancelhas baixas (olhar intenso)
        somar(d, i, (0.0, 0.1, -0.35))
    return d


PRESETS = {'kael': preset_kael}
caminho, preset = sys.argv[1], sys.argv[2]
EAL = unreal.EditorAssetLibrary
SUB = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
a = EAL.load_asset(caminho)
r = {'asset': caminho, 'preset': preset}
if not a or not SUB.try_add_object_to_edit(a):
    r['erro'] = 'asset ausente ou já aberto para edição'
else:
    try:
        P = [(v.x, v.y, v.z) for v in SUB.get_face_landmarks(character=a)]
        d = PRESETS[preset](P)
        SUB.translate_face_landmarks(character=a, landmark_indices=list(d.keys()),
                                     deltas=[unreal.Vector(*v) for v in d.values()])
        SUB.commit_face_state(character=a)
        Q = [(v.x, v.y, v.z) for v in SUB.get_face_landmarks(character=a)]
        mov = [((Q[i][0] - P[i][0]) ** 2 + (Q[i][1] - P[i][1]) ** 2 + (Q[i][2] - P[i][2]) ** 2) ** 0.5 for i in d]
        r['landmarks'] = len(d)
        r['movimento_cm'] = [round(min(mov), 3), round(max(mov), 3)]
    except Exception as e:
        r['erro'] = str(e)[:300]
    finally:
        if SUB.is_object_added_for_editing(a):
            SUB.remove_object_to_edit(a)
EAL.save_loaded_asset(a, False)
print('MH_ESCULPIR ' + json.dumps(r, ensure_ascii=False))
