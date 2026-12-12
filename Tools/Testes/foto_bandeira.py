"""Foto das BANDEIRAS com vento no PIE (Tools/Clima/clima_bandeiras.py), câmera parada mirando a bandeira:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_bandeira.py <caixa|estandarte> <arquivo.png> [dist_cm]
caixa      = 1ª caixa-bandeira de um distrito da Aurora (material MI_EZCor_Tecido)
estandarte = estandarte de rua do Bairro da Muralha (MI_estandarte_rubro_vento)
A câmera fica de lado (perpendicular ao balanço) para o movimento aparecer. Imprime FOTO_BANDEIRA {json}."""
import json
import os
import sys

import unreal

a = sys.argv[1:]
alvo, arq = a[0], a[1]
dist = float(a[2]) if len(a) > 2 else 600.0
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {'alvo': alvo}
comp = None
for at in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in at.get_components_by_class(unreal.StaticMeshComponent):
        m = c.get_material(0)
        n = m.get_name() if m else ''
        if (alvo == 'caixa' and n == 'MI_EZCor_Tecido') or (alvo == 'estandarte' and n == 'MI_estandarte_rubro_vento'):
            comp = c
            break
    if comp:
        break
if not comp:
    r['erro'] = 'bandeira não encontrada no PIE'
else:
    o, ext, _ = unreal.SystemLibrary.get_component_bounds(comp)
    # estandarte (balança para fora do plano): olha de lado, ao longo do eixo largo; bandeira de parede (balança ao
    # longo da parede): olha de frente, pelo eixo fino, do lado livre (o outro é a parede)
    largo = unreal.Vector(1, 0, 0) if ext.x >= ext.y else unreal.Vector(0, 1, 0)
    fino = unreal.Vector(0, 1, 0) if ext.x >= ext.y else unreal.Vector(1, 0, 0)
    lado = largo
    if alvo == 'caixa':
        lado = fino
        hit = unreal.SystemLibrary.line_trace_single(w, o, o + fino * dist, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
                                                     unreal.DrawDebugTrace.NONE, True)
        if hit and hit.to_tuple()[0]:
            lado = fino * -1.0
    if len(a) > 3 and a[3] == '45':      # 4º argumento '45': em diagonal (vê a face do tecido e o balanço)
        lado = (largo + fino).normal()
    pos = o + lado * dist + unreal.Vector(0, 0, 60)
    cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D) if x.get_actor_label() == 'Teste_Camera')
    sc = cam.get_editor_property('capture_component2d')
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, o), True)
    sc.set_editor_property('fov_angle', 50.0)
    rt = unreal.RenderingLibrary.create_render_target2d(w, 900, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    d_, n_ = os.path.split(arq)
    os.makedirs(d_, exist_ok=True)
    unreal.RenderingLibrary.export_render_target(w, rt, d_, n_)
    vs = next((x for x in unreal.ObjectIterator(unreal.EZWindSubsystem) if x.get_world() == w), None)
    r.update({'arquivo': arq, 'centro_m': [round(o.x / 100, 1), round(o.y / 100, 1), round(o.z / 100, 1)],
              'vento': round(vs.get_current_intensity(), 2) if vs else None})
print('FOTO_BANDEIRA ' + json.dumps(r, ensure_ascii=False))
