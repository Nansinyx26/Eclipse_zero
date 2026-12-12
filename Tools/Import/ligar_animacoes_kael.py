"""Liga a malha com esqueleto e as animações-base redirecionadas à ficha do Kael (roda no editor).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/ligar_animacoes_kael.py
As animações são as do manequim UE5 redirecionadas (substituição temporária até as animações de classe).
"""
import json

import unreal

EAL = unreal.EditorAssetLibrary
A = '/Game/EclipseZero/Animations/Retarget/Kael/'


def anim(nome):
    obj = EAL.load_asset(A + nome)
    if obj is None:
        raise RuntimeError('animação ausente: ' + A + nome)
    return obj


da = EAL.load_asset('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael')
malha = EAL.load_asset('/Game/EclipseZero/Characters/Heroes/Kael/Rig/kael_rig/SkeletalMeshes/kael_rig')
da.set_editor_property('skeletal_mesh', malha)
# Origem nos pés (rig_heroi.py) → desce meia cápsula (95 cm); GLB olha para +Y → -90° no yaw
da.set_editor_property('skeletal_mesh_transform', unreal.Transform(
    location=[0.0, 0.0, -95.0], rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0), scale=[1.0, 1.0, 1.0]))
da.set_editor_property('locomotion_blend_space', anim('BS_Idle_Walk_Run_Kael'))
da.set_editor_property('jump_anim', anim('MM_Jump_Kael'))
da.set_editor_property('fall_anim', anim('MM_Fall_Loop_Kael'))
da.set_editor_property('dodge_anim', anim('MM_Dash_Kael'))
da.set_editor_property('hit_anim', anim('MM_HitReact_Front_Lgt_01_Kael'))
da.set_editor_property('death_anim', anim('MM_Death_Front_01_Kael'))
da.set_editor_property('light_attack_anims', [anim('MM_Attack_01_Kael'), anim('MM_Attack_02_Kael'), anim('MM_Attack_03_Kael')])
da.set_editor_property('heavy_attack_anim', anim('MM_Attack_03_Kael'))
da.set_editor_property('charged_attack_anim', anim('MM_ChargedAttack_Kael'))
EAL.save_loaded_asset(da, False)

bs = anim('BS_Idle_Walk_Run_Kael')
eixo = None
try:
    eixo = str(bs.get_editor_property('blend_parameters')[0])[:200]
except Exception as e:
    eixo = 'n/d: %s' % e
print('RELATORIO_ANIM ' + json.dumps({'malha': malha.get_path_name(), 'ossos': malha.get_editor_property('skeleton').get_name(),
                                      'eixo_blend_space': eixo}, ensure_ascii=False))
