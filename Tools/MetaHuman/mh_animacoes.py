"""Animações do Eclipse Zero no esqueleto do MetaHuman (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_animacoes.py [personagem]
IK Rig do corpo montado do MetaHuman + IK Retargeter a partir do manequim UE5 (o mesmo IK_Mannequin dos heróis e
moradores) e as animações-base do jogo (parado/andar/correr, pulo, queda, esquiva, golpes, dano, morte, blend space)
em /Game/EclipseZero/Characters/MetaHumans/Animation. O esqueleto do corpo (metahuman_base_skel) é o mesmo para todos
os MetaHumans montados, então as animações servem para todos.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
FERR = unreal.AssetToolsHelpers.get_asset_tools()
nome = sys.argv[1] if len(sys.argv) > 1 else 'MH_Teste_Masculino'
RAIZ = '/Game/EclipseZero/Characters/MetaHumans'
DESTINO = RAIZ + '/Animation'
MANNY = '/Game/Characters/Mannequins'
ANIMS = ['Unarmed/MM_Idle', 'Unarmed/Walk/MF_Unarmed_Walk_Fwd', 'Unarmed/Jog/MF_Unarmed_Jog_Fwd',
         'Unarmed/Jump/MM_Jump', 'Unarmed/Jump/MM_Fall_Loop', 'Unarmed/Jump/MM_Dash',
         'Unarmed/Attack/MM_Attack_01', 'Unarmed/Attack/MM_Attack_02', 'Unarmed/Attack/MM_Attack_03',
         'Unarmed/Attack/MM_ChargedAttack', 'Rifle/HitReact/MM_HitReact_Front_Lgt_01', 'Death/MM_Death_Front_01',
         'Unarmed/BS_Idle_Walk_Run']
rel = {'erros': []}


def ik_rig(nome_rig, malha):
    caminho = '%s/%s' % (DESTINO, nome_rig)
    if EAL.does_asset_exist(caminho):
        EAL.delete_asset(caminho)
    rig = FERR.create_asset(nome_rig, DESTINO, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    c = unreal.IKRigController.get_controller(rig)
    c.set_skeletal_mesh(malha)
    c.apply_auto_generated_retarget_definition()
    EAL.save_loaded_asset(rig, False)
    rel['cadeias_' + nome_rig] = [str(ch.get_editor_property('chain_name')) for ch in c.get_retarget_chains()]
    return rig


def main():
    corpo = EAL.load_asset('%s/Heroes/%s/Body/SKM_%s_BodyMesh' % (RAIZ, nome, nome))
    manny = EAL.load_asset(MANNY + '/Meshes/SKM_Manny_Simple')
    ik_manny = EAL.load_asset('/Game/EclipseZero/Animations/Retarget/IK_Mannequin')
    if not corpo or not manny or not ik_manny:
        rel['erros'].append('faltando: corpo=%s manny=%s ik=%s' % (bool(corpo), bool(manny), bool(ik_manny)))
        print('MH_ANIM ' + json.dumps(rel, ensure_ascii=False))
        return
    rtg_caminho = DESTINO + '/RTG_Mannequin_MetaHuman'
    if EAL.does_asset_exist(rtg_caminho):
        EAL.delete_asset(rtg_caminho)
    rtg = FERR.create_asset('RTG_Mannequin_MetaHuman', DESTINO, unreal.IKRetargeter, unreal.IKRetargetFactory())
    ctl = unreal.IKRetargeterController.get_controller(rtg)
    ik_mh = ik_rig('IK_MetaHuman_Corpo', corpo)
    ctl.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, ik_manny)
    ctl.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, ik_mh)
    for chamada in (lambda: ctl.add_default_ops(), lambda: ctl.assign_ik_rig_to_all_ops(unreal.RetargetSourceOrTarget.TARGET, ik_mh),
                    lambda: ctl.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE, manny),
                    lambda: ctl.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET, corpo),
                    lambda: ctl.auto_map_chains(unreal.AutoMapChainType.FUZZY, True),
                    lambda: ctl.auto_align_all_bones(unreal.RetargetSourceOrTarget.TARGET)):
        try:
            chamada()
        except Exception as e:
            rel['erros'].append('rtg: %s' % e)
    EAL.save_loaded_asset(rtg, False)
    dados = [EAL.find_asset_data('%s/Anims/%s' % (MANNY, a)) for a in ANIMS]
    novos = unreal.IKRetargetBatchOperation.duplicate_and_retarget(dados, manny, corpo, rtg, '', '', '', '_MH',
                                                                  DESTINO, False, True, True)
    rel['animacoes'] = sorted(str(n.get_editor_property('package_name')).split('/')[-1] for n in novos)
    rel['esqueleto'] = corpo.get_editor_property('skeleton').get_path_name()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print('MH_ANIM ' + json.dumps(rel, ensure_ascii=False))


main()
