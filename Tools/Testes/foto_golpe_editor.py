"""Confere animações de espada do Kael no editor, quadro a quadro (independe do PIE), no estúdio L_Estudio_Retrato:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_golpe_editor.py preparar <anim> [giro= graus]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_golpe_editor.py pose <anim> <fração>
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_golpe_editor.py foto <anim> <n>
(em chamadas separadas: o editor atualiza os ossos entre uma e outra; o Python da 5.8 não expõe tick/refresh)
Põe 'Golpe_Kael' (malha kael_rig + espada encaixada em hand_r com o encaixe da ficha DA_Hero_Kael_MH) na origem,
toca A_Kael_<anim> em nó único, congela em cada fração (set_position + tick + refresh) e fotografa de corpo inteiro.
Saída: Docs/Evidencias/Combate/ed_<anim>_<n>.png e a tira ed_<anim>_tira.png. Imprime GOLPE_ED {json}.
"""
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
SAI = RAIZ + 'Docs/Evidencias/Combate'
args = sys.argv[1:]
giro = 45.0
for x in list(args):
    if x.startswith('giro='):
        giro = float(x.split('=')[1])
        args.remove(x)
MODO = args[0]                       # preparar | pose | foto
args = args[1:]
anim = args[0]
fracs = [float(x) for x in args[1:]] or [0.0]
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
mundo = UES.get_editor_world()
d = EAL.load_asset('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH')
malha = d.get_editor_property('skeletal_mesh')
malha = malha.load_synchronous() if hasattr(malha, 'load_synchronous') else malha
arma = d.get_editor_property('weapon_mesh')
arma = arma.load_synchronous() if hasattr(arma, 'load_synchronous') else arma
encaixe = d.get_editor_property('weapon_hand_transform')
for a in (EAS.get_all_level_actors() if MODO == 'preparar' else []):
    if a.get_actor_label() in ('Golpe_Kael', 'Golpe_Espada', 'Estudio_MH'):
        if a.get_actor_label() == 'Estudio_MH':
            a.set_actor_hidden_in_game(True)
            a.set_is_temporarily_hidden_in_editor(True)
        else:
            EAS.destroy_actor(a)
if MODO == 'preparar':
    k = EAS.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 90 + giro))
    k.set_actor_label('Golpe_Kael')
    sk = k.skeletal_mesh_component
    sk.set_skeletal_mesh_asset(malha)
    e = EAS.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator())
    e.set_actor_label('Golpe_Espada')
    e.static_mesh_component.set_static_mesh(arma)
    e.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    e.attach_to_component(sk, 'hand_r', unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET,
                          unreal.AttachmentRule.SNAP_TO_TARGET, False)
    e.static_mesh_component.set_relative_transform(encaixe, False, False)
k = next(a for a in EAS.get_all_level_actors() if a.get_actor_label() == 'Golpe_Kael')
sk = k.skeletal_mesh_component
e = next(a for a in EAS.get_all_level_actors() if a.get_actor_label() == 'Golpe_Espada')
seq = EAL.load_asset('/Game/EclipseZero/Animations/Kael/Espada/A_Kael_' + anim)
if MODO == 'preparar' or sk.get_editor_property('animation_data').get_editor_property('anim_to_play') != seq:
    sk.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    sk.set_animation(seq)
    sk.set_play_rate(0.0)
for prop in ('update_animation_in_editor', 'pause_anims'):
    try:
        sk.set_editor_property(prop, prop == 'update_animation_in_editor')
    except Exception:
        pass
cam = next(a for a in EAS.get_all_level_actors() if a.get_actor_label() == 'Estudio_Camera')
cam.set_actor_location(unreal.Vector(-430, 0, 105), False, False)
cam.set_actor_rotation(unreal.Rotator(0, -2, 0), False)
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('fov_angle', 42.0)
for rot, off in (('Estudio_Principal', (-260, -200, 220)), ('Estudio_Preenchimento', (-300, 260, 60)), ('Estudio_Recorte', (220, 240, 260))):
    l = next((a for a in EAS.get_all_level_actors() if a.get_actor_label() == rot), None)
    if l:
        p = unreal.Vector(*off)
        l.set_actor_location(p, False, False)
        l.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(p, unreal.Vector(0, 0, 100)), False)
os.makedirs(SAI, exist_ok=True)
modo = MODO
if modo == 'pose':
    sk.set_position(seq.get_play_length() * fracs[0], False)
    e.static_mesh_component.set_relative_transform(encaixe, False, False)
    arquivos = []
else:
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, 600, 760, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    sc.capture_scene()
    nome = 'ed_%s_%s.png' % (anim, args[1] if len(args) > 1 else '0')
    unreal.RenderingLibrary.export_render_target(mundo, rt, SAI, nome)
    arquivos = [nome]
print('GOLPE_ED ' + json.dumps({'anim': anim, 'quadros': arquivos, 'duracao': round(seq.get_play_length(), 3)}))
