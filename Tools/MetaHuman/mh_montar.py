"""Monta um MetaHuman no pipeline otimizado para jogos (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_montar.py <nome> [HIGH|MEDIUM|LOW] [pasta]
Pipeline OPTIMIZED (o de jogo do MetaHuman Creator), qualidade HIGH para PC e LOW para Android.
Saída: /Game/EclipseZero/Characters/MetaHumans/<pasta, padrão Heroes>/<nome>/; partes comuns em .../MetaHumans/Common.
Lista os assets gerados (Blueprint, malhas, materiais, texturas). Imprime MH_MONTAR {json}.
"""
import json
import sys
import time

import unreal

nome = sys.argv[1]
qualidade = sys.argv[2] if len(sys.argv) > 2 else 'HIGH'
pasta = sys.argv[3] if len(sys.argv) > 3 else 'Heroes'
EAL = unreal.EditorAssetLibrary
RAIZ = '/Game/EclipseZero/Characters/MetaHumans'
# <nome> pode ser um caminho completo (ex.: /Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron);
# [pasta] também (saída absoluta, sem sufixo de qualidade no nome).
caminho_asset = nome if nome.startswith('/') else '%s/Heroes/%s' % (RAIZ, nome)
nome = caminho_asset.rsplit('/', 1)[1]
saida = pasta if pasta.startswith('/') else '%s/%s' % (RAIZ, pasta)
a = EAL.load_asset(caminho_asset)
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
r = {'personagem': nome, 'qualidade': qualidade}
inicio = time.time()
if not a or not sub.try_add_object_to_edit(a):
    r['erro'] = 'asset ausente ou já aberto para edição'
else:
    try:
        if not sub.can_build_meta_human(a):
            r['erro'] = 'não pode montar (rig ou texturas faltando)'
        else:
            p = unreal.MetaHumanCharacterEditorBuildParameters()
            p.pipeline_type = unreal.MetaHumanDefaultPipelineType.OPTIMIZED
            p.pipeline_quality = getattr(unreal.MetaHumanQualityLevel, qualidade)
            p.absolute_build_path = saida
            p.common_folder_path = RAIZ + '/Common'
            p.enable_wardrobe_item_validation = False
            if pasta != 'Heroes' and not pasta.startswith('/'):
                p.name_override = '%s_%s' % (nome, qualidade)
            sub.build_meta_human(character=a, params=p)
    except Exception as e:
        r['erro'] = str(e)[:300]
    finally:
        if sub.is_object_added_for_editing(a):
            sub.remove_object_to_edit(a)
r['segundos'] = round(time.time() - inicio, 1)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
gerados = {}
for caminho in EAL.list_assets(saida, recursive=True):
    if '/%s' % nome not in caminho or caminho.split('.')[0].endswith('/' + nome):
        continue
    d = EAL.find_asset_data(caminho)
    classe = str(d.asset_class_path.asset_name)
    gerados.setdefault(classe, []).append(str(d.package_name).split('/')[-1])
r['gerados'] = {k: (len(v), v[:6]) for k, v in gerados.items()}
print('MH_MONTAR ' + json.dumps(r, ensure_ascii=False))
