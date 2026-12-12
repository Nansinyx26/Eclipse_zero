"""Animações próprias do Kael (kael_rig) no corpo do MetaHuman v2 (metahuman_base_skel). Roda no editor, PIE parado:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/retarget_kael_mh.py [filtro]
- RTG_Kael_MetaHuman (origem IK_Kael com a malha kael_rig; destino IK_MetaHuman_Corpo com o corpo do Kael v2).
- Duplica e redireciona tudo de /Game/EclipseZero/Animations/Kael/Espada que esteja no esqueleto do kael_rig
  (poderes, sacar/guardar, golpes) para /Game/EclipseZero/Animations/Kael/Espada_MH com sufixo _MH.
  As originais ficam intactas. Uma _MH que já exista é apagada e refeita (é derivada, não original).
Imprime EZ_RTG_KAEL {json}.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
ORIGEM = '/Game/EclipseZero/Animations/Kael/Espada'
DESTINO = '/Game/EclipseZero/Animations/Kael/Espada_MH'
RTG = '/Game/EclipseZero/Animations/Retarget/RTG_Kael_MetaHuman'
KAEL = '/Game/EclipseZero/Characters/Heroes/Kael/Rig/kael_rig/SkeletalMeshes/kael_rig'
CORPO = '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh'
filtro = sys.argv[1] if len(sys.argv) > 1 else ''
r = {'erros': []}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_RTG_KAEL ' + json.dumps({'erro': 'PIE rodando'}))
    raise SystemExit

kael = EAL.load_asset(KAEL)
corpo = EAL.load_asset(CORPO)
ik_k = EAL.load_asset('/Game/EclipseZero/Animations/Retarget/IK_Kael')
ik_mh = EAL.load_asset('/Game/EclipseZero/Characters/MetaHumans/Animation/IK_MetaHuman_Corpo')
if not (kael and corpo and ik_k and ik_mh):
    print('EZ_RTG_KAEL ' + json.dumps({'erro': 'faltando', 'kael': bool(kael), 'corpo': bool(corpo), 'ik_k': bool(ik_k), 'ik_mh': bool(ik_mh)}))
    raise SystemExit
esq_k = kael.skeleton

# ---- retargeter ----
if EAL.does_asset_exist(RTG):
    rtg = EAL.load_asset(RTG)
else:
    rtg = AT.create_asset('RTG_Kael_MetaHuman', RTG.rsplit('/', 1)[0], unreal.IKRetargeter, unreal.IKRetargetFactory())
    ctl = unreal.IKRetargeterController.get_controller(rtg)
    ctl.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, ik_k)
    ctl.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, ik_mh)
    for chamada in (lambda: ctl.add_default_ops(), lambda: ctl.assign_ik_rig_to_all_ops(unreal.RetargetSourceOrTarget.TARGET, ik_mh),
                    lambda: ctl.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE, kael),
                    lambda: ctl.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET, corpo),
                    lambda: ctl.auto_map_chains(unreal.AutoMapChainType.FUZZY, True),
                    lambda: ctl.auto_align_all_bones(unreal.RetargetSourceOrTarget.TARGET)):
        try:
            chamada()
        except Exception as e:
            r['erros'].append('rtg: %s' % e)
    EAL.save_loaded_asset(rtg, False)
r['rtg'] = rtg.get_path_name()

# ---- animações do kael_rig ----
dados, pulou = [], []
for p in EAL.list_assets(ORIGEM, recursive=False):
    ad = EAL.find_asset_data(p)
    if str(ad.asset_class_path.asset_name) != 'AnimSequence':
        continue
    nome = str(ad.asset_name)
    if filtro and filtro not in nome:
        continue
    a = ad.get_asset()
    if a.get_editor_property('skeleton') != esq_k:
        pulou.append(nome)
        continue
    alvo = '%s/%s_MH' % (DESTINO, nome)
    if EAL.does_asset_exist(alvo):
        EAL.delete_asset(alvo)
    dados.append(ad)
r['pulou_outro_esqueleto'] = pulou
novos = unreal.IKRetargetBatchOperation.duplicate_and_retarget(dados, kael, corpo, rtg, '', '', '', '_MH', DESTINO, False, True, True)
lista = []
for n in novos:
    a = n.get_asset()
    lista.append([str(n.asset_name), round(a.get_play_length(), 2)])
r['animacoes'] = sorted(lista)
r['n'] = len(lista)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)
print('EZ_RTG_KAEL ' + json.dumps(r, ensure_ascii=False))
