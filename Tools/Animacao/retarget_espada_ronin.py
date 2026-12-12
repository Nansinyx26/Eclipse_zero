"""Redireciona as animações reais de espada do pacote RoninGirl (gratuito, esqueleto no padrão do manequim UE5)
para o Kael com o retargeter existente RTG_Mannequin_Kael (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/retarget_espada_ronin.py
AS_sheath_sword_1 (1,27 s) e AS_sheath_sword_2 (0,83 s) → /Game/EclipseZero/Animations/Kael/Espada/*_Kael.
Os originais do pacote não são tocados. Imprime ESPADA_RONIN {json}."""
import json
import unreal

EAL = unreal.EditorAssetLibrary
fonte = EAL.load_asset('/Game/RoninGirl/SkeletalMeshes/SK_RoninGirl')
alvo = EAL.load_asset('/Game/EclipseZero/Characters/Heroes/Kael/Dedos/kael_rig_dedos')
rtg = EAL.load_asset('/Game/EclipseZero/Animations/Retarget/RTG_Mannequin_Kael')
dados = [EAL.find_asset_data('/Game/RoninGirl/Animations/' + n) for n in ('AS_sheath_sword_1', 'AS_sheath_sword_2')]
novos = unreal.IKRetargetBatchOperation.duplicate_and_retarget(dados, fonte, alvo, rtg, '', '', '', '_Kael',
                                                               '/Game/EclipseZero/Animations/Kael/Espada', False, True, True)
r = {'novos': [str(x.package_name) for x in novos] if novos else []}
for x in r['novos']:
    a = EAL.load_asset(x)
    r[x.split('/')[-1]] = round(a.get_play_length(), 2) if a else None
print('ESPADA_RONIN ' + json.dumps(r))
