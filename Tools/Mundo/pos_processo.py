"""Pós-processo do mundo aberto (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/pos_processo.py
Cria/atualiza em L_Eclipse_Mundo um PostProcessVolume sem limites ('EZ_PosProcesso', sempre carregado) e uma
SceneCapture2D de testes ('Teste_Camera', sem captura contínua). Ajustes (Docs/sistemas/GRAFICOS_UNREAL.md):
- Exposição automática livre (o sol do template não é físico: faixa EV100 8–13 deixou tudo preto) com
  compensação −0,4: a cena estava clara e sem definição.
- Motion blur reduzido (quantidade 0,15, máximo 2%): o padrão (0,5 / 5%) borra a espada nos golpes rápidos.
- Leve contraste/saturação; vinheta suave. Sem mexer em Lumen, sombras ou TSR.
Imprime POS {json}.
"""
import json

import unreal

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not mundo.get_path_name().startswith('/Game/EclipseZero/Maps/L_Eclipse_Mundo'):
    LES.load_level('/Game/EclipseZero/Maps/L_Eclipse_Mundo')
r = {}
atores = {a.get_actor_label(): a for a in EAS.get_all_level_actors()}
ppv = atores.get('EZ_PosProcesso') or EAS.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
ppv.set_actor_label('EZ_PosProcesso')
ppv.set_editor_property('unbound', True)
ppv.set_editor_property('priority', 1.0)
ppv.set_editor_property('is_spatially_loaded', False)
s = ppv.settings
for k, v in {'override_auto_exposure_min_brightness': False, 'override_auto_exposure_max_brightness': False,
             'override_auto_exposure_bias': True, 'auto_exposure_bias': -0.4,
             'override_motion_blur_amount': True, 'motion_blur_amount': 0.15,
             'override_motion_blur_max': True, 'motion_blur_max': 2.0,
             'override_color_contrast': True, 'color_contrast': unreal.Vector4(1.06, 1.06, 1.06, 1.0),
             'override_color_saturation': True, 'color_saturation': unreal.Vector4(1.05, 1.05, 1.05, 1.0),
             'override_vignette_intensity': True, 'vignette_intensity': 0.25}.items():
    try:
        s.set_editor_property(k, v)
    except Exception as e:
        r.setdefault('erros', []).append('%s: %s' % (k, str(e)[:80]))
ppv.set_editor_property('settings', s)
cam = atores.get('Teste_Camera') or EAS.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, -500), unreal.Rotator())
cam.set_actor_label('Teste_Camera')
cam.set_editor_property('is_spatially_loaded', False)
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_every_frame', False)
sc.set_editor_property('capture_on_movement', False)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
r['volume'] = ppv.get_actor_label()
r['camera'] = cam.get_actor_label()
print('POS ' + json.dumps(r))
