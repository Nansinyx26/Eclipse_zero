"""Teste no PIE dos MetaHumans de teste (L_Prototipo_Movimento): toca animações do jogo redirecionadas no corpo,
confere materiais, rosto e grooms e põe o herói olhando para eles. Etapas: animar · olhar · estado"""
import json
import sys

import unreal

etapa = sys.argv[1] if len(sys.argv) > 1 else 'estado'
EAL = unreal.EditorAssetLibrary
A = '/Game/EclipseZero/Characters/MetaHumans/Animation/'
m = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {'etapa': etapa}
atores = [a for a in unreal.GameplayStatics.get_all_actors_of_class(m, unreal.Actor) if a.get_class().get_name().startswith('BP_MH_')]
heroi = unreal.GameplayStatics.get_player_pawn(m, 0)
for a in atores:
    corpo = [c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body'][0]
    rosto = [c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Face'][0]
    if etapa == 'animar':
        anim = EAL.load_asset(A + ('MM_Idle_MH' if 'Masculino' in a.get_class().get_name() else 'MM_Attack_01_MH'))
        corpo.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        corpo.play_animation(anim, True)
    inst = corpo.get_single_node_instance() if hasattr(corpo, 'get_single_node_instance') else None
    grooms = [g for g in a.get_components_by_class(unreal.GroomComponent)]
    r[a.get_class().get_name()] = {
        'anim_corpo': str(corpo.get_editor_property('animation_mode')), 'tocando': bool(corpo.is_playing()) if hasattr(corpo, 'is_playing') else None,
        'mao_r_z': round(corpo.get_socket_location('hand_r').z), 'cabeca_z': round(corpo.get_socket_location('head').z),
        'rosto_cabeca_z': round(rosto.get_socket_location('head').z) if rosto.does_socket_exist('head') else None,
        'materiais_corpo': [str(mt.get_name()) if mt else None for mt in corpo.get_materials()][:3],
        'materiais_rosto': len([mt for mt in rosto.get_materials() if mt]),
        'grooms': [(g.get_name(), str(g.get_editor_property('groom_asset').get_name()) if g.get_editor_property('groom_asset') else None) for g in grooms]}
if etapa == 'olhar' and heroi and atores:
    pc = unreal.GameplayStatics.get_player_controller(m, 0)
    heroi.set_camera_mode(unreal.EZCameraMode.THIRD_PERSON)
    heroi.set_actor_location_and_rotation(unreal.Vector(130.0, 0.0, 100.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), False, True)
    pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-6.0, yaw=0.0))
print('MH_PIE ' + json.dumps(r, ensure_ascii=False))
