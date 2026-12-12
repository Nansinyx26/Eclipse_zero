"""Protótipo do RAIO visível no PIE (antes de ir para o C++): BP_SplineVFX_ElectricLightning (Niagara por spline)
num caminho em zigue-zague do céu até o chão, na frente da câmera:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/raio_teste.py <dist_m> <largura> <brilho> [altura_m] [apagar]
Imprime RAIO {json}."""
import json
import math
import random
import sys

import unreal

a = sys.argv[1:]
num = [float(x) for x in a if x.replace('.', '', 1).isdigit()]
dist = num[0] * 100 if num else 80000.0
larg = num[1] if len(num) > 1 else 200.0
bri = num[2] if len(num) > 2 else 20.0
alt = num[3] * 100 if len(num) > 3 else 150000.0
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {}
if a and a[0] == 'foto':
    # foto <arquivo.png>: Teste_Camera 25 m acima do jogador, mirando 1/4 da altura do raio de teste existente
    import os
    rs = unreal.GameplayStatics.get_all_actors_with_tag(w, unreal.Name('EZ_RaioTeste'))
    camx = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D) if x.get_actor_label() == 'Teste_Camera')
    sc = camx.get_editor_property('capture_component2d')
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    o = unreal.GameplayStatics.get_player_camera_manager(w, 0).get_camera_location() + unreal.Vector(0, 0, 2500)
    if rs:
        sp = rs[0].get_component_by_class(unreal.SplineComponent)
        n = sp.get_number_of_spline_points()
        alvo = sp.get_location_at_spline_point(n - 1, unreal.SplineCoordinateSpace.WORLD) * 0.7 + sp.get_location_at_spline_point(0, unreal.SplineCoordinateSpace.WORLD) * 0.3
        r['vivo'] = True
    else:
        alvo = o + unreal.Vector(100000, 0, 20000)
        r['vivo'] = False
    camx.set_actor_location(o, False, True)
    camx.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(o, alvo), True)
    sc.set_editor_property('fov_angle', 75.0)
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    d_, n_ = os.path.split(a[1])
    os.makedirs(d_, exist_ok=True)
    unreal.RenderingLibrary.export_render_target(w, rt, d_, n_)
    r['arquivo'] = a[1]
    print('RAIO ' + json.dumps(r))
    raise SystemExit
for x in unreal.GameplayStatics.get_all_actors_with_tag(w, unreal.Name('EZ_RaioTeste')):
    x.destroy_actor()
if 'apagar' not in a:
    cam = unreal.GameplayStatics.get_player_camera_manager(w, 0)
    o = cam.get_camera_location()
    f = cam.get_actor_forward_vector()
    f = unreal.Vector(f.x, f.y, 0.0).normal()
    alvo = o + f * dist
    hit = unreal.SystemLibrary.line_trace_single(w, alvo + unreal.Vector(0, 0, 300000), alvo - unreal.Vector(0, 0, 300000),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    chao = hit.to_tuple()[4] if hit and hit.to_tuple()[0] else alvo
    random.seed()
    topo = unreal.Vector(chao.x + random.uniform(-0.15, 0.15) * alt, chao.y + random.uniform(-0.15, 0.15) * alt, chao.z + alt)
    pts = []
    n = 22
    lat = unreal.Vector(0, 0, 0)
    for i in range(n + 1):
        t = i / n
        p = topo + (chao - topo) * t
        if 0 < i < n:   # passeio aleatório (zigue-zague com tendência), volta ao alvo no fim
            lat = lat * 0.6 + unreal.Vector(random.uniform(-1, 1), random.uniform(-1, 1), 0) * alt * 0.03
        else:
            lat = unreal.Vector(0, 0, 0)
        pts.append(p + lat * math.sin(t * math.pi) ** 0.3)
    # o Python não cria atores no mundo do PIE: 'summon' (cheat do PIE) cria na frente do jogador; depois move
    # (EditorAssetLibrary devolve None durante o PIE)
    cls = unreal.load_class(None, '/Game/_SplineVFX/_GenericSource/BP/BP_SplineVFX_ElectricLightning.BP_SplineVFX_ElectricLightning_C')
    antes = set(x.get_name() for x in unreal.GameplayStatics.get_all_actors_of_class(w, cls))
    unreal.SystemLibrary.execute_console_command(w, 'summon ' + cls.get_path_name())
    novos = [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if x.get_name() not in antes]
    if not novos:
        print('RAIO ' + json.dumps({'erro': 'summon nao criou o ator'}))
        raise SystemExit
    ator = novos[0]
    ator.tags = [unreal.Name('EZ_RaioTeste')]
    ator.set_actor_location(pts[0], False, True)
    sp = ator.get_component_by_class(unreal.SplineComponent)
    sp.set_spline_points(pts, unreal.SplineCoordinateSpace.WORLD, False)
    for i in range(len(pts)):
        sp.set_spline_point_type(i, unreal.SplinePointType.LINEAR, False)
    sp.update_spline()
    ns = ator.get_component_by_class(unreal.NiagaraComponent)
    ns.set_variable_float('_Width', larg)
    ns.set_variable_float('_Brightness', bri)
    for kv in [x for x in a if '=' in x]:          # parâmetros extras do Niagara: Nome=valor (ex.: AddDetail=0)
        k, v = kv.split('=')
        ns.set_variable_float(k, float(v))
        r[k] = float(v)
    ns.reinitialize_system()
    r.update({'chao_m': [round(chao.x / 100), round(chao.y / 100), round(chao.z / 100)], 'pontos': len(pts),
              'dist_m': round(dist / 100), 'largura': larg, 'brilho': bri})
print('RAIO ' + json.dumps(r))
