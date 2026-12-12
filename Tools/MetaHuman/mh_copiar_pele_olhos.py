"""Copia pele (tom, textura/idade, rugosidade) e olhos de um MetaHuman para outro (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_copiar_pele_olhos.py <origem> <destino>
Útil depois de trocar a base (mh_trocar_base.py), para não perder a pele e os olhos já acertados.
Imprime MH_COPIA {json}.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
SUB = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
o, d = EAL.load_asset(sys.argv[1]), EAL.load_asset(sys.argv[2])
r = {}
if not o or not d or not SUB.try_add_object_to_edit(d):
    r['erro'] = 'asset ausente ou já aberto'
else:
    try:
        SUB.commit_skin_settings(character=d, skin_settings=o.skin_settings)
        SUB.commit_eyes_settings(character=d, eyes_settings=o.eyes_settings)
        s = d.skin_settings.skin
        r['pele'] = {'textura': s.face_texture_index, 'u': round(s.u, 2), 'v': round(s.v, 2)}
    except Exception as e:
        r['erro'] = str(e)[:300]
    finally:
        SUB.remove_object_to_edit(d)
    EAL.save_loaded_asset(d, False)
print('MH_COPIA ' + json.dumps(r, ensure_ascii=False))
