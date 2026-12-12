"""Foto rápida de um MetaHuman montado no mundo do EDITOR, sem PIE e sem trocar de mapa (o editor é compartilhado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_npc_foto.py colocar <Blueprint>
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_npc_foto.py foto <arquivo.png> [rosto|corpo]
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_npc_foto.py limpar
Atores TRANSITÓRIOS (não vão para o save do mapa) 500 m acima do início, sob o sol: o Blueprint ('EZ_FotoNPC') e uma
SceneCapture2D ('EZ_FotoNPC_Cam'). Os grooms aparecem depois de alguns quadros: 'foto' em chamada separada. Rodar
'limpar' no fim (regra: nada de boneco de teste no mapa do jogo, BUGS_E_SOLUCOES "Kael clássico"). Imprime MH_NPC_FOTO {json}."""
import json
import os
import sys

import unreal

a = sys.argv[1:]
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ORIGEM = unreal.Vector(0.0, 0.0, 50000.0)
r = {'modo': a[0]}


def achar(rotulo):
    # o get_all_level_actors do editor não lista atores transitórios: procura em todos os atores do mundo
    return [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
            if x.get_actor_label() == rotulo or x.get_name().startswith(('BP_MHC_NPC_', 'EZ_FotoNPC')) and rotulo == 'EZ_FotoNPC'
            or (rotulo == 'EZ_FotoNPC_Cam' and x.get_actor_label() == rotulo)]


if a[0] == 'limpar':
    n = 0
    for rot in ('EZ_FotoNPC', 'EZ_FotoNPC_Cam'):
        for x in achar(rot):
            AS.destroy_actor(x)
            n += 1
    r['apagados'] = n
elif a[0] == 'colocar':
    for x in achar('EZ_FotoNPC'):
        AS.destroy_actor(x)
    cls = unreal.EditorAssetLibrary.load_blueprint_class(a[1])
    ator = AS.spawn_actor_from_class(cls, ORIGEM, unreal.Rotator(0, 0, 0), True)
    ator.set_actor_label('EZ_FotoNPC')
    r['ator'] = ator.get_name() if ator else None
else:
    alvo = achar('EZ_FotoNPC')
    if not alvo:
        r['erro'] = 'rode colocar antes'
    else:
        corpo = next((c for c in alvo[0].get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Face'), None)
        cabeca = corpo.get_socket_location('head') if corpo else ORIGEM + unreal.Vector(0, 0, 165)
        rosto = (a[2] if len(a) > 2 else 'rosto') == 'rosto'
        foco = cabeca if rosto else ORIGEM + unreal.Vector(0, 0, 95)
        dist = 70.0 if rosto else 330.0
        # câmera do lado de onde vem o sol (senão o rosto sai em contraluz) e o personagem virado para ela
        sol = next((x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.DirectionalLight)), None)
        lado = unreal.Vector(0, 1, 0)
        if sol:
            f = sol.get_actor_forward_vector()
            lado = unreal.Vector(-f.x, -f.y, 0).normal()
        alvo[0].set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=unreal.MathLibrary.make_rot_from_x(lado).yaw - 90.0), True)   # o MetaHuman olha para +Y local
        cabeca = corpo.get_socket_location('head') if corpo else cabeca
        foco = cabeca if rosto else ORIGEM + unreal.Vector(0, 0, 95)
        pos = foco + lado * dist + unreal.Vector(0, 0, 15 if rosto else 0)
        cams = achar('EZ_FotoNPC_Cam')
        cam = cams[0] if cams else AS.spawn_actor_from_class(unreal.SceneCapture2D, pos, unreal.Rotator(0, 0, 0), True)
        cam.set_actor_label('EZ_FotoNPC_Cam')
        cam.set_actor_location(pos, False, True)
        cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, foco), True)
        sc = cam.get_editor_property('capture_component2d')
        sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
        sc.set_editor_property('fov_angle', 40.0 if rosto else 50.0)
        rt = unreal.RenderingLibrary.create_render_target2d(w, 1000, 1000, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        sc.set_editor_property('texture_target', rt)
        sc.capture_scene()
        d_, n_ = os.path.split(a[1])
        os.makedirs(d_, exist_ok=True)
        unreal.RenderingLibrary.export_render_target(w, rt, d_, n_)
        r['arquivo'] = a[1]
print('MH_NPC_FOTO ' + json.dumps(r, ensure_ascii=False))
