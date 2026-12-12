"""Fase 7 · Kael com esqueleto e animações-base (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/retarget_heroi.py

1. Importa Data/Rigged/kael_rig.glb (gerado por Tools/Blender/rig_heroi.py a partir do GLB original).
2. IK Rigs automáticos do manequim UE5 e do Kael + IK Retargeter (cadeias mapeadas por nome).
3. Redireciona as animações-base do manequim (parado/andar/correr, pulo, dash, golpes, dano, morte, blend space e
   ABP_Unarmed). SUBSTITUIÇÃO TEMPORÁRIA: o original anima por código; as animações de cada classe vêm na Fase 9.
4. Montagens dos golpes e liga malha, ABP e montagens ao BP_Hero_Kael / DA_Hero_Kael.
"""
import json

import unreal

EAL = unreal.EditorAssetLibrary
FERR = unreal.AssetToolsHelpers.get_asset_tools()
KAEL = '/Game/EclipseZero/Characters/Heroes/Kael'
RIG_DIR = KAEL + '/Rig'
ANIM_DIR = '/Game/EclipseZero/Animations/Retarget'
MANNY = '/Game/Characters/Mannequins'
rel = {'erros': []}


def importar_rig():
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Rigged/kael_rig.glb')
    t.set_editor_property('destination_path', RIG_DIR)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', True)
    FERR.import_asset_tasks([t])
    for p in EAL.list_assets(RIG_DIR, recursive=True):
        o = EAL.load_asset(p)
        if isinstance(o, unreal.SkeletalMesh):
            return o
    return None


def ik_rig(nome, malha):
    caminho = '%s/%s' % (ANIM_DIR, nome)
    if EAL.does_asset_exist(caminho):
        EAL.delete_asset(caminho)
    rig = FERR.create_asset(nome, ANIM_DIR, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    c = unreal.IKRigController.get_controller(rig)
    c.set_skeletal_mesh(malha)
    c.apply_auto_generated_retarget_definition()
    try:
        c.apply_auto_fbik()
    except Exception as e:  # o FBIK é opcional para redirecionar
        rel['erros'].append('auto_fbik %s: %s' % (nome, e))
    EAL.save_loaded_asset(rig, False)
    rel[nome] = [str(ch.get_editor_property('chain_name')) for ch in c.get_retarget_chains()]
    return rig


def retargeter(ik_src, ik_tgt, malha_src, malha_tgt):
    nome = 'RTG_Mannequin_Kael'
    caminho = '%s/%s' % (ANIM_DIR, nome)
    if EAL.does_asset_exist(caminho):
        EAL.delete_asset(caminho)
    rtg = FERR.create_asset(nome, ANIM_DIR, unreal.IKRetargeter, unreal.IKRetargetFactory())
    c = unreal.IKRetargeterController.get_controller(rtg)
    c.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, ik_src)
    c.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, ik_tgt)
    for chamada in (lambda: c.add_default_ops(), lambda: c.assign_ik_rig_to_all_ops(unreal.RetargetSourceOrTarget.TARGET, ik_tgt),
                    lambda: c.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE, malha_src),
                    lambda: c.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET, malha_tgt),
                    lambda: c.auto_map_chains(unreal.AutoMapChainType.FUZZY, True),
                    lambda: c.auto_align_all_bones(unreal.RetargetSourceOrTarget.TARGET),
                    lambda: c.run_op_initial_setup()):
        try:
            chamada()
        except Exception as e:
            rel['erros'].append('rtg: %s' % e)
    EAL.save_loaded_asset(rtg, False)
    return rtg


ANIMS = ['Unarmed/MM_Idle', 'Unarmed/Walk/MF_Unarmed_Walk_Fwd', 'Unarmed/Jog/MF_Unarmed_Jog_Fwd',
         'Unarmed/Jump/MM_Jump', 'Unarmed/Jump/MM_Fall_Loop', 'Unarmed/Jump/MM_Land', 'Unarmed/Jump/MM_Dash',
         'Unarmed/Attack/MM_Attack_01', 'Unarmed/Attack/MM_Attack_02', 'Unarmed/Attack/MM_Attack_03',
         'Unarmed/Attack/MM_ChargedAttack', 'Rifle/HitReact/MM_HitReact_Front_Lgt_01', 'Death/MM_Death_Front_01',
         'Unarmed/BS_Idle_Walk_Run', 'Unarmed/ABP_Unarmed']


def main():
    kael = importar_rig()
    manny = EAL.load_asset(MANNY + '/Meshes/SKM_Manny_Simple')
    if not kael or not manny:
        rel['erros'].append('malha ausente: kael=%s manny=%s' % (kael, manny))
        print('RELATORIO_RETARGET ' + json.dumps(rel, ensure_ascii=False))
        return
    rel['kael_mesh'] = kael.get_path_name()
    rtg = retargeter(ik_rig('IK_Mannequin', manny), ik_rig('IK_Kael', kael), manny, kael)

    dados = [EAL.find_asset_data('%s/Anims/%s' % (MANNY, a)) for a in ANIMS]
    # Assinatura da 5.8: ..., suffix, target_path, use_source_path, include_referenced_assets, overwrite_existing_files
    novos = unreal.IKRetargetBatchOperation.duplicate_and_retarget(dados, manny, kael, rtg, '', '', '', '_Kael',
                                                                  ANIM_DIR + '/Kael', False, True, True)
    rel['retargetados'] = [str(n.get_editor_property('package_name')) for n in novos]

    # Montagens dos golpes (DefaultSlot), com a duração ajustada no C++ pelo tempo do golpe original
    skel = kael.get_editor_property('skeleton')
    montagens = {}
    for n in novos:
        pkg = str(n.get_editor_property('package_name'))
        if '/Attack/' in pkg or 'HitReact' in pkg or 'Death' in pkg:
            seq = EAL.load_asset(pkg)
            if not isinstance(seq, unreal.AnimSequence):
                continue
            nome = 'AM_' + pkg.split('/')[-1]
            caminho = KAEL + '/Montages/' + nome
            if EAL.does_asset_exist(caminho):
                EAL.delete_asset(caminho)
            f = unreal.AnimMontageFactory()
            f.set_editor_property('source_animation', seq)
            f.set_editor_property('target_skeleton', skel)
            m = FERR.create_asset(nome, KAEL + '/Montages', unreal.AnimMontage, f)
            EAL.save_loaded_asset(m, False)
            montagens[pkg.split('/')[-1]] = m.get_path_name()
    rel['montagens'] = montagens

    abp = next((str(n.get_editor_property('package_name')) for n in novos if 'ABP_Unarmed' in str(n.get_editor_property('package_name'))), None)
    rel['abp'] = abp
    print('RELATORIO_RETARGET ' + json.dumps(rel, ensure_ascii=False))


main()
