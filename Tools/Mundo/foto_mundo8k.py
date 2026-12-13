"""Fotos de conferência do mundo expandido (roda no editor, mapa L_Eclipse_Mundo_8k aberto):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/foto_mundo8k.py <prefixo> [vistas...] [mundo=20k]
Vistas: 'cima' (ortográfica de cima, a ilha inteira), 'oblíqua' (sul -> norte, 35° para baixo), e pontos
'<regiao>' (câmera a 260 m da região, olhando para ela). Carrega os atores do World Partition antes.
Arquivos: Docs/Evidencias/Mundo8k/<prefixo>_<vista>.png (Mundo20k com mundo=20k). Imprime FOTO8K {json}.
"""
import json
import math
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
sys.path.insert(0, RAIZ + 'Tools/Mundo')
from perfil_mundo import perfil, args_sem_perfil  # noqa: E402
P = perfil()
L = json.load(open(RAIZ + P['dados'] + '/layout.json', encoding='utf-8'))
ESCALA = L['paisagem']['lado_m'] / 8128.0          # câmera oblíqua: medida no 8k, cresce com o mundo
_args = args_sem_perfil()
prefixo = _args[0]
vistas = _args[1:] or ['cima', 'obliqua']
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mundo = UES.get_editor_world()
SAIDA = RAIZ + 'Docs/Evidencias/' + P['dados'].split('/')[-1]
os.makedirs(SAIDA, exist_ok=True)
WPL = unreal.WorldPartitionBlueprintLibrary
guids = [d.guid for d in WPL.get_actor_descs()]
if guids:
    WPL.load_actors(guids)
r = {'arquivos': []}
cam = EAS.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0), unreal.Rotator())
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
for v in vistas:
    W, H = 1600, 1000
    if v == 'cima':
        W = H = 1400
        sc.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC)
        sc.set_editor_property('ortho_width', L['paisagem']['lado_m'] * 100.0)
        cam.set_actor_location(unreal.Vector(0, 0, 150000 * max(1.0, ESCALA)), False, False)
        cam.set_actor_rotation(unreal.Rotator(roll=0, pitch=-90, yaw=0), False)
    else:
        sc.set_editor_property('projection_type', unreal.CameraProjectionMode.PERSPECTIVE)
        sc.set_editor_property('fov_angle', 70.0)
        if v == 'obliqua':
            cam.set_actor_location(unreal.Vector(0, 520000 * ESCALA, 330000 * ESCALA), False, False)
            cam.set_actor_rotation(unreal.Rotator(roll=0, pitch=-35, yaw=-90), False)
        elif v in L['regioes']:
            A = L['regioes'][v]
            alvo = unreal.Vector(A['centro'][0] * 100, A['centro'][1] * 100, A['altura_m'] * 100)
            pos = alvo + unreal.Vector(-A['tam'][0] * 20, 6000 + A['tam'][1] * 45, 4500)     # baixo: mostra a vegetação
            cam.set_actor_location(pos, False, False)
            cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), False)
        else:
            continue
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, W, H, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    sc.capture_scene()
    unreal.RenderingLibrary.export_render_target(mundo, rt, SAIDA, '%s_%s.png' % (prefixo, v))
    r['arquivos'].append('%s/%s_%s.png' % (SAIDA, prefixo, v))
EAS.destroy_actor(cam)
print('FOTO8K ' + json.dumps(r, ensure_ascii=False))
