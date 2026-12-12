"""Moradores com esqueleto (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/retarget_moradores.py [modelo ...]

Para cada modelo de morador do original (assets/npcs/meshy/<modelo>.glb, riggado por Tools/Blender/rig_heroi.py com
--poses em Data/Rigged/NPCs/<modelo>_rig.glb):
1. Importa o rig (malha com esqueleto + poses "sentado" e "deitado") em /Game/EclipseZero/NPCs/<modelo>/Rig.
2. IK Rig automático do morador + IK Retargeter a partir do manequim UE5 (o IK_Mannequin do Kael é reaproveitado).
3. Redireciona parado/andar/correr e o blend space (SUBSTITUIÇÃO TEMPORÁRIA: o original anima os moradores por
   código em js/mundo/npc3d.js; não há arquivos de animação no original).
Imprime RELATORIO_MORADORES {modelo: {malha, blend_space, sentado, deitado}}.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
FERR = unreal.AssetToolsHelpers.get_asset_tools()
RIGS = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Rigged/NPCs/'
ANIM_DIR = '/Game/EclipseZero/Animations/Retarget'
MANNY = '/Game/Characters/Mannequins'
MODELOS = sys.argv[1:] or ['Bardo', 'npc_camponesa', 'npc_comerciante', 'npc_ferreiro', 'npc_guarda', 'npc_hacker', 'npc_operario']
ANIMS = ['Unarmed/MM_Idle', 'Unarmed/Walk/MF_Unarmed_Walk_Fwd', 'Unarmed/Jog/MF_Unarmed_Jog_Fwd', 'Unarmed/BS_Idle_Walk_Run']
rel = {'erros': []}


def importar(modelo):
    pasta = '/Game/EclipseZero/NPCs/%s/Rig' % modelo
    if not any(isinstance(EAL.load_asset(p), unreal.SkeletalMesh) for p in EAL.list_assets(pasta, recursive=True)):
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', RIGS + modelo + '_rig.glb')
        t.set_editor_property('destination_path', pasta)
        t.set_editor_property('automated', True)
        t.set_editor_property('replace_existing', True)
        t.set_editor_property('save', True)
        FERR.import_asset_tasks([t])
    malha, poses = None, {}
    for p in EAL.list_assets(pasta, recursive=True):
        o = EAL.load_asset(p)
        if isinstance(o, unreal.SkeletalMesh):
            malha = o
        elif isinstance(o, unreal.AnimSequence):
            for pose in ('sentado', 'deitado'):
                if pose in o.get_name().lower():
                    poses[pose] = o
    return malha, poses


def ik_rig(nome, malha, recriar=True):
    caminho = '%s/%s' % (ANIM_DIR, nome)
    if EAL.does_asset_exist(caminho):
        if not recriar:
            return EAL.load_asset(caminho)
        EAL.delete_asset(caminho)
    rig = FERR.create_asset(nome, ANIM_DIR, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    c = unreal.IKRigController.get_controller(rig)
    c.set_skeletal_mesh(malha)
    c.apply_auto_generated_retarget_definition()
    EAL.save_loaded_asset(rig, False)
    return rig


def retargeter(nome, ik_src, ik_tgt, malha_src, malha_tgt):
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
            rel['erros'].append('%s: %s' % (nome, e))
    EAL.save_loaded_asset(rtg, False)
    return rtg


def main():
    manny = EAL.load_asset(MANNY + '/Meshes/SKM_Manny_Simple')
    ik_manny = ik_rig('IK_Mannequin', manny, recriar=False)
    dados = [EAL.find_asset_data('%s/Anims/%s' % (MANNY, a)) for a in ANIMS]
    for modelo in MODELOS:
        malha, poses = importar(modelo)
        if not malha:
            rel['erros'].append('sem malha com esqueleto: ' + modelo)
            continue
        rtg = retargeter('RTG_Mannequin_' + modelo, ik_manny, ik_rig('IK_' + modelo, malha), manny, malha)
        novos = unreal.IKRetargetBatchOperation.duplicate_and_retarget(dados, manny, malha, rtg, '', '', '', '_' + modelo,
                                                                      ANIM_DIR + '/' + modelo, False, True, True)
        pacotes = [str(n.get_editor_property('package_name')) for n in novos]
        bs = next((p for p in pacotes if 'BS_Idle_Walk_Run' in p), None)
        rel[modelo] = {'malha': malha.get_path_name(), 'blend_space': bs, 'animacoes': len(pacotes),
                       'sentado': poses['sentado'].get_path_name() if 'sentado' in poses else None,
                       'deitado': poses['deitado'].get_path_name() if 'deitado' in poses else None}
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print('RELATORIO_MORADORES ' + json.dumps(rel, ensure_ascii=False))


main()
