"""Liga a locomoção de espada GUARDADA do Kael (StowedLocomotionBlendSpace = conjunto desarmado redirecionado do
manequim) nas fichas DA_Hero_Kael_MH e DA_Hero_Kael (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/ligar_locomocao_guardada.py [voltar]
Antes: parado/andando com a espada nas costas usava o conjunto Paragon (Kwang), com o braço de quem segura a espada.
'voltar' limpa o campo (volta ao comportamento antigo). Imprime LOCOMOCAO_GUARDADA {json}."""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
BS = '/Game/EclipseZero/Animations/Retarget/Kael/BS_Idle_Walk_Run_Kael'
r = {}
for f in ('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH', '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael'):
    d = EAL.load_asset(f)
    d.set_editor_property('stowed_locomotion_blend_space', None if 'voltar' in sys.argv[1:] else EAL.load_asset(BS))
    EAL.save_loaded_asset(d, False)
    v = d.get_editor_property('stowed_locomotion_blend_space')
    r[f.split('/')[-1]] = v.get_name() if v else None
print('LOCOMOCAO_GUARDADA ' + json.dumps(r))
