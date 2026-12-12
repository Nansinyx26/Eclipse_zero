"""Monta o MetaHuman de um NPC no pipeline de jogo (editor, PIE parado) — como o mh_montar.py, mas SALVA SÓ os
pacotes do NPC e as partes comuns do MetaHuman (o mh_montar.py salva todos os pacotes sujos do editor, inclusive o
trabalho em andamento de outras sessões):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_npc_montar.py <npc_id> <Nome> [HIGH|MEDIUM|LOW]
Ex.: aur_bento Bento HIGH  ->  personagem /Game/EclipseZero/Characters/MetaHumans/NPCs/aur_bento/MHC_NPC_Bento,
     saída /Game/EclipseZero/Characters/MetaHumans/NPCs/aur_bento/Montado/ (Blueprint, malhas, materiais, texturas);
     partes comuns em /Game/EclipseZero/Characters/MetaHumans/Common (as mesmas dos heróis).
Pipeline OPTIMIZED (o de jogo do Creator). Precisa do auto-rig e das texturas antes (mh_preparar.py). Imprime MH_NPC_MONTAR {json}."""
import json
import sys
import time

import unreal

npc_id, nome = sys.argv[1], sys.argv[2]
qualidade = sys.argv[3] if len(sys.argv) > 3 else 'HIGH'
EAL = unreal.EditorAssetLibrary
RAIZ = '/Game/EclipseZero/Characters/MetaHumans'
pasta = '%s/NPCs/%s' % (RAIZ, npc_id)
caminho = '%s/MHC_NPC_%s' % (pasta, nome)
saida = pasta + '/Montado'
a = EAL.load_asset(caminho)
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
r = {'personagem': caminho, 'qualidade': qualidade, 'saida': saida}
inicio = time.time()
if not a or not sub.try_add_object_to_edit(a):
    r['erro'] = 'asset ausente ou já aberto para edição'
else:
    try:
        if not sub.can_build_meta_human(a):
            r['erro'] = 'não pode montar (rig ou texturas faltando: mh_preparar.py)'
        else:
            p = unreal.MetaHumanCharacterEditorBuildParameters()
            p.pipeline_type = unreal.MetaHumanDefaultPipelineType.OPTIMIZED
            p.pipeline_quality = getattr(unreal.MetaHumanQualityLevel, qualidade)
            p.absolute_build_path = saida
            p.common_folder_path = RAIZ + '/Common'
            p.enable_wardrobe_item_validation = False
            sub.build_meta_human(character=a, params=p)
    except Exception as e:
        r['aviso_montagem'] = str(e)[:300]   # o Creator às vezes levanta exceção com a montagem concluída (METAHUMAN_SISTEMA.md §5)
    finally:
        if sub.is_object_added_for_editing(a):
            sub.remove_object_to_edit(a)
r['segundos'] = round(time.time() - inicio, 1)
# salva só o que é deste NPC e das partes comuns do MetaHuman
sujos = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
meus = [p for p in sujos if p.get_name().startswith((pasta, RAIZ + '/Common'))]
if meus:
    unreal.EditorLoadingAndSavingUtils.save_packages(meus, True)
r['salvos'] = len(meus)
r['outros_sujos_nao_salvos'] = [p.get_name() for p in sujos if p not in meus][:10]
gerados = {}
for c in EAL.list_assets(saida, recursive=True):
    d = EAL.find_asset_data(c)
    gerados.setdefault(str(d.asset_class_path.asset_name), []).append(str(d.package_name).split('/')[-1])
r['gerados'] = {k: (len(v), v[:6]) for k, v in gerados.items()}
r['blueprint'] = next((c.split('.')[0] for c in EAL.list_assets(saida, recursive=True)
                       if str(EAL.find_asset_data(c).asset_class_path.asset_name) == 'Blueprint'), None)
print('MH_NPC_MONTAR ' + json.dumps(r, ensure_ascii=False))
