"""Retrato de um MetaHuman montado para comparar com a arte original (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_retrato.py <Blueprint> <prefixo> [anim] [so_fotos]
Rode uma vez para pôr o ator e de novo com 'so_fotos' depois de alguns segundos (os grooms e bindings só aparecem
depois que o editor renderiza alguns quadros).
Abre L_Prototipo_Movimento, põe o Blueprint em (400, 0, 0) olhando para -X (ator 'Retrato_MH'), aplica a pose
(animação no corpo, opcional) e tira três capturas com câmera: rosto, 3/4 do rosto e corpo inteiro.
Arquivos: Saved/Screenshots/WindowsEditor/<prefixo>_{rosto,tres_quartos,corpo}.png. Imprime MH_RETRATO {json}.
"""
import json
import math
import sys

import unreal

bp, prefixo = sys.argv[1], sys.argv[2]
anim = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None
so_fotos = 'so_fotos' in sys.argv[4:]
EAL = unreal.EditorAssetLibrary
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
mapa = '/Game/EclipseZero/Maps/L_Prototipo_Movimento'
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not mundo or mundo.get_path_name().split('.')[0] != mapa:
    LES.load_level(mapa)
r = {'blueprint': bp}
existentes = {a.get_actor_label(): a for a in EAS.get_all_level_actors()}
if so_fotos and 'Retrato_MH' in existentes:
    ator = existentes['Retrato_MH']
else:
    for rot in ('Retrato_MH', 'Retrato_Camera'):
        if rot in existentes:
            EAS.destroy_actor(existentes[rot])
    cls = EAL.load_blueprint_class(bp)
    # o MetaHuman olha para +Y local: giro 90 -> olha para -X, para a câmera
    ator = EAS.spawn_actor_from_class(cls, unreal.Vector(400, 0, 0), unreal.Rotator(roll=0, pitch=0, yaw=90))
    ator.set_actor_label('Retrato_MH')
corpo = [c for c in ator.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body'][0]
if anim:
    corpo.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    corpo.override_animation_data(EAL.load_asset(anim), False, False, 0.4, 0.0)
cabeca = corpo.get_socket_location('head')
r['cabeca'] = [round(cabeca.x), round(cabeca.y), round(cabeca.z)]
# SceneCapture2D -> render target -> PNG (a captura de alta resolução do editor não roda sem foco na janela)
if not so_fotos:
    print('MH_RETRATO ' + json.dumps(r, ensure_ascii=False))
    raise SystemExit
cam = existentes.get('Retrato_Camera') or EAS.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0), unreal.Rotator())
cam.set_actor_label('Retrato_Camera')
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('fov_angle', 30.0)
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
sc.set_editor_property('capture_every_frame', False)
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
pasta = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'Screenshots/Retratos'
tiros = {'rosto': (-75.0, 0.0, 4.0, 4.0, 1024, 1024), 'tres_quartos': (-65.0, 40.0, 4.0, 4.0, 1024, 1024),
         'corpo': (-520.0, 0.0, -60.0, -75.0, 900, 1400)}
r['arquivos'] = []
for nome, (dx, dy, dz, alvo_z, w, h) in tiros.items():
    alvo = unreal.Vector(cabeca.x, cabeca.y, cabeca.z + alvo_z)
    pos = unreal.Vector(cabeca.x + dx, cabeca.y + dy, cabeca.z + dz)
    d = alvo - pos
    yaw = math.degrees(math.atan2(d.y, d.x))
    pitch = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    cam.set_actor_location_and_rotation(pos, unreal.Rotator(roll=0, pitch=pitch, yaw=yaw), False, True)
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, w, h, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    sc.capture_scene()
    arq = '%s_%s.png' % (prefixo, nome)
    unreal.RenderingLibrary.export_render_target(mundo, rt, pasta, arq)
    r['arquivos'].append(pasta + '/' + arq)
print('MH_RETRATO ' + json.dumps(r, ensure_ascii=False))
