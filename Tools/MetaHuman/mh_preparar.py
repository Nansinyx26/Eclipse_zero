"""Prepara um MetaHuman para montar (roda no editor; serviço em nuvem da Epic, precisa do login no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_preparar.py <nome> [rig] [texturas]
- rig: auto-rig do rosto (MetaHumanRigType.JOINTS_AND_BLEND_SHAPES).
- texturas: baixa as texturas de alta resolução (request_texture_sources), que a montagem exige.
Os personagens ficam em /Game/EclipseZero/Characters/MetaHumans/Heroes. Imprime MH_PREPARAR {json}.
"""
import json
import sys

import unreal

nome = sys.argv[1]
etapas = sys.argv[2:] or ['rig', 'texturas']
EAL = unreal.EditorAssetLibrary
caminho = nome if nome.startswith('/') else '/Game/EclipseZero/Characters/MetaHumans/Heroes/' + nome
a = EAL.load_asset(caminho)
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
r = {'personagem': nome, 'etapas': etapas}
if not a or not sub.try_add_object_to_edit(a):
    r['erro'] = 'asset ausente ou já aberto para edição'
else:
    try:
        if 'rig' in etapas:
            req = unreal.MetaHumanCharacterAutoRiggingRequestParams()
            req.blocking = True
            req.report_progress = False
            req.rig_type = unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
            sub.request_auto_rigging(a, req)
        if 'texturas' in etapas:
            tex = unreal.MetaHumanCharacterTextureRequestParams()
            tex.blocking = True
            tex.report_progress = False
            sub.request_texture_sources(a, tex)
        r['pode_montar'] = sub.can_build_meta_human(a)
    except Exception as e:
        r['erro'] = str(e)[:300]
    finally:
        if sub.is_object_added_for_editing(a):
            sub.remove_object_to_edit(a)
    EAL.save_loaded_asset(a, False)
print('MH_PREPARAR ' + json.dumps(r, ensure_ascii=False))
