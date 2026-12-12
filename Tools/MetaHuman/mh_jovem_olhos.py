"""Rosto mais jovem e olhos azuis vivos num MetaHuman (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_jovem_olhos.py <asset> <textura_rosto> [saturacao_iris]
- Pele: troca o conjunto de textura do rosto (skin.face_texture_index; os conjuntos do Creator variam a idade aparente:
  rugas, marcas e poros) e deixa a pele um pouco mais lisa (roughness 1,0). commit_skin_settings.
- Olhos: íris com saturação global alta e tom azul claro, nos dois olhos. commit_eyes_settings.
Depois: mh_preparar.py <asset> texturas (a textura nova vem do serviço da Epic) e mh_montar.py. Imprime MH_JOVEM {json}.
"""
import json
import sys

import unreal

caminho, indice = sys.argv[1], int(sys.argv[2])
sat = float(sys.argv[3]) if len(sys.argv) > 3 else 1.6
EAL = unreal.EditorAssetLibrary
SUB = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
a = EAL.load_asset(caminho)
r = {'asset': caminho}
if not SUB.try_add_object_to_edit(a):
    r['erro'] = 'não abriu para edição'
else:
    try:
        sk = a.skin_settings
        r['textura_antes'] = sk.skin.face_texture_index
        s = sk.skin
        s.set_editor_property('face_texture_index', indice)
        s.set_editor_property('roughness', 1.0)
        sk.set_editor_property('skin', s)
        SUB.commit_skin_settings(character=a, skin_settings=sk)
        ey = a.eyes_settings
        for lado in ('eye_left', 'eye_right'):
            olho = ey.get_editor_property(lado)
            iris = olho.get_editor_property('iris')
            iris.set_editor_property('global_saturation', sat)
            iris.set_editor_property('global_tint', unreal.LinearColor(0.55, 0.78, 1.0, 1.0))
            iris.set_editor_property('primary_color_u', 0.05)
            iris.set_editor_property('primary_color_v', 0.85)
            iris.set_editor_property('secondary_color_u', 0.05)
            iris.set_editor_property('secondary_color_v', 0.75)
            olho.set_editor_property('iris', iris)
            ey.set_editor_property(lado, olho)
        SUB.commit_eyes_settings(character=a, eyes_settings=ey)
        r['textura_depois'] = a.skin_settings.skin.face_texture_index
        r['iris_saturacao'] = a.eyes_settings.eye_right.iris.global_saturation
    except Exception as e:
        r['erro'] = str(e)[:300]
    finally:
        SUB.remove_object_to_edit(a)
EAL.save_loaded_asset(a, False)
print('MH_JOVEM ' + json.dumps(r, ensure_ascii=False))
