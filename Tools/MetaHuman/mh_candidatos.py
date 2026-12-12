"""Compara rostos de presets do MetaHuman Creator Core Data (roda no editor; não usa a nuvem):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_candidatos.py exportar <Preset> ...
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_candidatos.py mostrar <Preset> ...
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_candidatos.py foto <arquivo>
exportar: duplica cada preset (/MetaHumanCharacter/Optional/Presets/<P>) numa cópia temporária, exporta só a cabeça
          (export_geometry) para .../MetaHumans/Presets/Geo/Candidatos/<P>/ e apaga a cópia.
mostrar:  põe as cabeças lado a lado em L_Prototipo_Movimento (atores 'Candidato_<P>', a partir de (400, -300, 160)).
foto:     uma captura frontal da fileira (Saved/Screenshots/Retratos/<arquivo>.png).
Imprime MH_CANDIDATOS {json}.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SUB = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
RAIZ = '/Game/EclipseZero/Characters/MetaHumans/Presets'
modo, args = sys.argv[1], sys.argv[2:]
r = {'modo': modo, 'ok': [], 'erros': []}
PASSO = 35.0


def cabeca(p):
    pasta = '%s/Geo/Candidatos/%s' % (RAIZ, p)
    for c in EAL.list_assets(pasta, recursive=True):
        if c.split('.')[0].endswith('_Head'):
            return EAL.load_asset(c)
    return None


if modo == 'exportar':
    for p in args:
        temp = '%s/Temp/C_%s' % (RAIZ, p)
        if EAL.does_asset_exist(temp):
            EAL.delete_asset(temp)
        copia = EAL.duplicate_asset('/MetaHumanCharacter/Optional/Presets/%s/%s' % (p, p), temp)
        if not copia:
            copia = EAL.duplicate_asset('/MetaHumanCharacter/Optional/Presets/%s' % p, temp)
        if not copia or not SUB.try_add_object_to_edit(copia):
            r['erros'].append(p + ': cópia falhou')
            continue
        try:
            g = unreal.MetaHumanGeometryExportParams()
            g.project_path = '%s/Geo/Candidatos/%s' % (RAIZ, p)
            g.head_skeletal_mesh = True
            g.body_skeletal_mesh = False
            g.full_body_skeletal_mesh = False
            g.overwrite_existing_assets = True
            unreal.MetaHumanCharacterExportBlueprintLibrary.export_geometry(copia, g)
            r['ok'].append(p)
        except Exception as e:
            r['erros'].append('%s: %s' % (p, str(e)[:200]))
        finally:
            if SUB.is_object_added_for_editing(copia):
                SUB.remove_object_to_edit(copia)
        EAL.save_loaded_asset(copia, False)
        EAL.delete_asset(temp)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
elif modo == 'mostrar':
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith('Candidato_') or a.get_actor_label() in ('Retrato_MH', 'Retrato_Camera'):
            EAS.destroy_actor(a)
    for i, p in enumerate(args):
        m = cabeca(p)
        if not m:
            r['erros'].append(p + ': cabeça não exportada')
            continue
        # cabeça exportada olha para +Y: giro 90 -> olha para -X (para a câmera)
        a = EAS.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(400, -PASSO * (len(args) - 1) / 2 + PASSO * i, 0),
                                       unreal.Rotator(roll=0, pitch=0, yaw=90))
        a.set_actor_label('Candidato_' + p)
        a.skeletal_mesh_component.set_skeletal_mesh_asset(m)
        r['ok'].append(p)
elif modo == 'foto':
    atores = sorted([a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith('Candidato_')],
                    key=lambda a: a.get_actor_location().y)
    zs = [a.skeletal_mesh_component.get_socket_location('head').z for a in atores if a.skeletal_mesh_component.does_socket_exist('head')]
    z = (sum(zs) / len(zs) if zs else 160.0) + 6.0
    largura = PASSO * len(atores)
    cam = EAS.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(400 - max(largura * 1.25, 90.0), 0, z), unreal.Rotator())
    sc = cam.get_editor_property('capture_component2d')
    sc.set_editor_property('fov_angle', 40.0)
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, 600 * len(atores), 800, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    sc.capture_scene()
    pasta = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'Screenshots/Retratos'
    unreal.RenderingLibrary.export_render_target(mundo, rt, pasta, args[0] + '.png')
    EAS.destroy_actor(cam)
    r['ok'] = [a.get_actor_label() for a in atores]
    r['arquivo'] = pasta + '/' + args[0] + '.png'
print('MH_CANDIDATOS ' + json.dumps(r, ensure_ascii=False))
