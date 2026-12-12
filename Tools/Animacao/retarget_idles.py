"""Redireciona os idles do pacote Free Idle Animation Pack (Fab, esqueleto do manequim UE5) para o Kael (kael_rig)
com o retargeter existente RTG_Mannequin_Kael. Roda no editor, PIE parado:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/retarget_idles.py
Destino: /Game/EclipseZero/Animations/Idles/Kael (sufixo _Kael). Os originais do pacote não são tocados.
Imprime IDLES {json}.
"""
import json

import unreal

EAL = unreal.EditorAssetLibrary
PACK = '/Game/Free_Idle_Animation_Pack_anim/Animation/'
NOMES = ['A_Sword_idle', 'A_Combat_idle', 'A_Looter_idle_look_around', 'A_Guard_idle', 'A_Thief_suspicious_idle',
         'A_Blacksmith_heavy_sword_idle', 'A_Bow_holding_idle_look_around', 'A_Dagger_holding_idle', 'A_Magic_idle',
         'A_Tavern_idle', 'A_Shopkeeper_bored_idle']
DESTINO = '/Game/EclipseZero/Animations/Idles/Kael'
fonte = EAL.load_asset('/Game/Free_Idle_Animation_Pack_anim/Demo/Characters/Mannequins/Meshes/SKM_Manny')
alvo = EAL.load_asset('/Game/EclipseZero/Characters/Heroes/Kael/Rig/kael_rig/SkeletalMeshes/kael_rig')
rtg = EAL.load_asset('/Game/EclipseZero/Animations/Retarget/RTG_Mannequin_Kael')
r = {'fonte': bool(fonte), 'alvo': bool(alvo), 'rtg': bool(rtg), 'erros': []}
dados = []
for n in NOMES:
    a = unreal.EditorAssetLibrary.find_asset_data(PACK + n)
    if a.is_valid():
        dados.append(a)
    else:
        r['erros'].append('sem ' + n)
if not EAL.does_directory_exist(DESTINO):
    EAL.make_directory(DESTINO)
novos = unreal.IKRetargetBatchOperation.duplicate_and_retarget(dados, fonte, alvo, rtg, '', '', '', '_Kael', DESTINO, False, True, True)
r['retargetados'] = []
for d in novos:
    p = str(d.get_editor_property('package_name'))
    nome = p.split('/')[-1]
    dst = '%s/%s' % (DESTINO, nome)
    if p != dst:
        if EAL.does_asset_exist(dst):
            EAL.delete_asset(dst)
        EAL.rename_asset(p, dst)
    s = EAL.load_asset(dst)
    r['retargetados'].append([nome, round(s.get_play_length(), 1), s.get_editor_property('skeleton').get_name()])
    EAL.save_asset(dst, False)
print('IDLES ' + json.dumps(r, ensure_ascii=False))
