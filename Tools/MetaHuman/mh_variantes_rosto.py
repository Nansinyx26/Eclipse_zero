"""Variações do rosto para os controles do criador em runtime (roda no editor; não usa a nuvem):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_variantes_rosto.py <personagem> [traço ...]

Para cada traço: duplica o personagem, esculpe os landmarks da região (translate_face_landmarks + commit_face_state,
como em example_sculpt_face.py), exporta a cabeça (export_geometry) e apaga a cópia. A cabeça sem mudança também é
exportada ("Base"). Saída: /Game/EclipseZero/Characters/MetaHumans/Presets/Geo/<personagem>/<traço>/<personagem>_Head.
Depois, a diferença de cada variação vira morph target no rosto montado (UEZMetaHumanLibrary::BakeMorphFromVariant).

Grupos de landmarks (79 pontos; x lateral, y frente, z altura), medidos no MetaHuman masculino de teste.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
SUB = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
nome = sys.argv[1]
pedidos = sys.argv[2:]
RAIZ = '/Game/EclipseZero/Characters/MetaHumans'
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
    n = float(len(idx))
    return [sum(P[i][k] for i in idx) / n for k in range(3)]


def deltas_do_traco(traco, P):
    """{índice: (dx, dy, dz)} em cm para a variação '+' do traço (o morph negativo faz o contrário)."""
    d = {}
    if traco == 'nariz':                       # nariz maior: escala em volta do centro, ponta um pouco à frente
        c = centro(P, GRUPOS['nariz'])
        for i in GRUPOS['nariz']:
            d[i] = tuple((P[i][k] - c[k]) * 0.5 for k in range(3))
        d[64] = (d[64][0], d[64][1] + 0.6, d[64][2])
    elif traco == 'boca':                      # boca mais larga (cantos mais longe do meio)
        c = centro(P, GRUPOS['boca'])
        for i in GRUPOS['boca']:
            d[i] = ((P[i][0] - c[0]) * 0.35, 0.0, 0.0)
    elif traco == 'olhos':                     # olhos maiores, cada um em volta do próprio centro
        for g in ('olho_e', 'olho_d'):
            c = centro(P, GRUPOS[g])
            for i in GRUPOS[g]:
                d[i] = ((P[i][0] - c[0]) * 0.25, 0.0, (P[i][2] - c[2]) * 0.3)
    elif traco == 'sobrancelhas':              # sobrancelhas mais altas
        for i in GRUPOS['sobrancelhas']:
            d[i] = (0.0, 0.0, 1.0)
    elif traco == 'mandibula':                 # mandíbula mais larga
        for i in GRUPOS['mandibula']:
            d[i] = (P[i][0] * 0.2, 0.0, 0.0)
    elif traco == 'queixo':                    # queixo mais saliente
        for i in GRUPOS['queixo']:
            d[i] = (0.0, 1.4, -0.6)
    elif traco == 'largura':                   # rosto mais largo (maçãs)
        for i in GRUPOS['largura']:
            d[i] = (P[i][0] * 0.12, 0.0, 0.0)
    return d


def exportar(personagem, pasta):
    g = unreal.MetaHumanGeometryExportParams()
    g.project_path = pasta
    g.head_skeletal_mesh = True
    g.body_skeletal_mesh = False
    g.full_body_skeletal_mesh = False
    g.overwrite_existing_assets = True
    unreal.MetaHumanCharacterExportBlueprintLibrary.export_geometry(personagem, g)


def main():
    rel = {'personagem': nome, 'tracos': {}, 'erros': []}
    origem = '%s/Heroes/%s' % (RAIZ, nome)
    base = EAL.load_asset(origem)
    tracos = pedidos or ['nariz', 'boca', 'olhos', 'sobrancelhas', 'mandibula', 'queixo', 'largura']
    if not pedidos:
        if SUB.try_add_object_to_edit(base):
            try:
                exportar(base, '%s/Presets/Geo/%s/Base' % (RAIZ, nome))
            finally:
                SUB.remove_object_to_edit(base)
    for traco in tracos:
        temp = '%s/Presets/Temp/%s_%s' % (RAIZ, nome, traco)
        if EAL.does_asset_exist(temp):
            EAL.delete_asset(temp)
        copia = EAL.duplicate_asset(origem, temp)
        if not copia or not SUB.try_add_object_to_edit(copia):
            rel['erros'].append('cópia falhou: ' + traco)
            continue
        try:
            L = SUB.get_face_landmarks(character=copia)
            P = [(v.x, v.y, v.z) for v in L]
            d = deltas_do_traco(traco, P)
            SUB.translate_face_landmarks(character=copia, landmark_indices=list(d.keys()),
                                         deltas=[unreal.Vector(*v) for v in d.values()])
            SUB.commit_face_state(character=copia)
            exportar(copia, '%s/Presets/Geo/%s/%s' % (RAIZ, nome, traco))
            rel['tracos'][traco] = len(d)
        except Exception as e:
            rel['erros'].append('%s: %s' % (traco, str(e)[:200]))
        finally:
            if SUB.is_object_added_for_editing(copia):
                SUB.remove_object_to_edit(copia)
        unreal.EditorAssetLibrary.save_loaded_asset(copia, False)
        EAL.delete_asset(temp)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print('MH_VARIANTES ' + json.dumps(rel, ensure_ascii=False))


main()
