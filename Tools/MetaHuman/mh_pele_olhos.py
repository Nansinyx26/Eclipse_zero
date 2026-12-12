"""Tom de pele e cor dos olhos de um MetaHuman, sem mexer no formato do rosto (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_pele_olhos.py <asset> <pele_u> <pele_v> <olhos>
pele_u = claro (0) … escuro (1); pele_v = vermelhidão. olhos: 'azul' (íris azul intensa, saturação moderada, sem
brilho exagerado) ou 'manter'. commit_skin_settings / commit_eyes_settings. Depois: montar (mh_montar.py).
Imprime MH_PELE {json}.
"""
import json
import sys

import unreal

caminho, u, v, olhos = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
EAL = unreal.EditorAssetLibrary
SUB = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
a = EAL.load_asset(caminho)
r = {'asset': caminho}
if not SUB.try_add_object_to_edit(a):
    r['erro'] = 'não abriu para edição'
else:
    try:
        sk = a.skin_settings
        s = sk.skin
        r['antes'] = {'u': round(s.u, 2), 'v': round(s.v, 2), 'textura': s.face_texture_index}
        s.set_editor_property('u', u)
        s.set_editor_property('v', v)
        sk.set_editor_property('skin', s)
        SUB.commit_skin_settings(character=a, skin_settings=sk)
        if olhos == 'azul':
            ey = a.eyes_settings
            for lado in ('eye_left', 'eye_right'):
                olho = ey.get_editor_property(lado)
                iris = olho.get_editor_property('iris')
                iris.set_editor_property('primary_color_u', 0.08)
                iris.set_editor_property('primary_color_v', 0.82)
                iris.set_editor_property('secondary_color_u', 0.06)
                iris.set_editor_property('secondary_color_v', 0.70)
                iris.set_editor_property('global_saturation', 1.25)
                iris.set_editor_property('global_tint', unreal.LinearColor(0.75, 0.88, 1.0, 1.0))
                olho.set_editor_property('iris', iris)
                ey.set_editor_property(lado, olho)
            SUB.commit_eyes_settings(character=a, eyes_settings=ey)
        s2 = a.skin_settings.skin
        r['depois'] = {'u': round(s2.u, 2), 'v': round(s2.v, 2)}
    except Exception as e:
        r['erro'] = str(e)[:300]
    finally:
        SUB.remove_object_to_edit(a)
    EAL.save_loaded_asset(a, False)
print('MH_PELE ' + json.dumps(r, ensure_ascii=False))
