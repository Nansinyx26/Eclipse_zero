"""Foto do jogo COM a HUD, mesmo com a janela do editor minimizada (PIE rodando):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_hud.py <prefixo>
1) cena: SceneCapture na câmera do jogador (1920x1080) -> Saved/Screenshots/Retratos/<prefixo>_cena.png
2) HUD: UEZHUDWidget.RenderToTarget (cópia do widget com o mesmo estado, fundo transparente) -> <prefixo>_hud.png
Depois junte as duas: python Tools/Testes/compor_hud.py <prefixo>  (sai <prefixo>_tela.png). Imprime FOTO_HUD {json}.
"""
import json
import sys

import unreal

prefixo = sys.argv[1]
PASTA = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'Screenshots/Retratos'
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
cam = unreal.GameplayStatics.get_player_camera_manager(w, 0)
cap = unreal.GameplayStatics.get_actor_of_class(w, unreal.SceneCapture2D)
r = {}
if cap:
    cap.set_actor_location_and_rotation(cam.get_camera_location(), cam.get_camera_rotation(), False, True)
    sc = cap.get_editor_property('capture_component2d')
    sc.set_editor_property('fov_angle', cam.get_fov_angle())
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, PASTA, prefixo + '_cena.png')
    r['cena'] = prefixo + '_cena.png'
else:
    r['cena'] = 'sem SceneCapture2D no mapa (rode teste_kael_mh.py foto uma vez para criar)'
hud = pc.get_hud_widget()
rt2 = hud.render_to_target(1920, 1080) if hud else None
if rt2:
    unreal.RenderingLibrary.export_render_target(w, rt2, PASTA, prefixo + '_hud.png')
    r['hud'] = prefixo + '_hud.png'
r['combo'] = hud.get_combo_count() if hud else None
print('FOTO_HUD ' + json.dumps(r, ensure_ascii=False))
