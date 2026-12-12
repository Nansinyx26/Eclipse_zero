"""Foto de perto da arma do herói no PIE (Teste_Camera mirando o meio da arma), em dois passos:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_arma.py mirar <dist_cm> <lado: dir|esq|tras|frente>
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_arma.py salvar <arquivo.png>
Imprime FOTO_ARMA {json} (inclui se a aura está ativa: AEZHeroCharacter::HasWeaponAura).
"""
import builtins
import json
import os
import sys

import unreal

a = sys.argv[1:]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
def _malha(c):
    m = c.get_editor_property('static_mesh')
    return m.get_name().lower() if m else ''


arma = next(c for c in h.get_components_by_class(unreal.StaticMeshComponent) if 'nightblade' in _malha(c) or 'espada' in _malha(c))
cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D)
           if x.get_actor_label() == 'Teste_Camera')
sc = cam.get_editor_property('capture_component2d')
# imagem final (exposição + curva de tom): a cor HDR crua estoura em ambientes escuros com neon (caverna)
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
r = {'aura': h.has_weapon_aura()}
if a[0] == 'mirar':
    dist = float(a[1])
    lado = a[2] if len(a) > 2 else 'dir'
    centro = arma.get_world_location()
    try:
        o, ext, _ = unreal.SystemLibrary.get_component_bounds(arma)
        centro = o
    except Exception:
        pass
    f, d = h.get_actor_forward_vector(), h.get_actor_right_vector()
    v = {'dir': d, 'esq': d * -1.0, 'tras': f * -1.0, 'frente': f}[lado]
    pos = centro + v * dist + unreal.Vector(0, 0, dist * 0.25)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, centro), True)
    sc.set_editor_property('fov_angle', 50.0)
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1000, 1000, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    builtins._ez_foto_arma = rt
    r['centro_m'] = [round(centro.x / 100, 2), round(centro.y / 100, 2), round(centro.z / 100, 2)]
else:
    sc.capture_scene()
    d_, n_ = os.path.split(a[1])
    os.makedirs(d_, exist_ok=True)
    unreal.RenderingLibrary.export_render_target(w, builtins._ez_foto_arma, d_, n_)
    r['arquivo'] = a[1]
print('FOTO_ARMA ' + json.dumps(r))
