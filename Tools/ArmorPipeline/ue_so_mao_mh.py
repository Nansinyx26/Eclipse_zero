"""Kael v2: só a mão do MetaHuman (pedido 2026-12-11 "deixa só a mão criada pelo MetaHuman, a outra precisa tirar,
tá com dedos muito grandes"). Roda no editor, PIE parado, DEPOIS da compilação que criou SkinLayerArmorPieces:
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_so_mao_mh.py usar|voltar|estado
- Backup (1ª vez) de DA_Hero_Kael_V2.uasset e das listas em Saved/Backups/so_mao_mh_2026-12-11/ (nunca sobrescreve).
- 'usar': tira SKM_Kael_Armored_Gauntlet_fix (manopla do Meshy: a mão dela tem dedos ~4 cm maiores que os do MetaHuman)
  da ficha; fica a peça Luvas_MetaHuman (mão real do corpo MetaHuman + couro de 1,5 mm). Preenche SkinLayerArmorPieces
  (peças sobre a pele: subarmadura, calça, botas, luvas), usado pelo inventário para mostrar o corpo quando uma delas sai.
- 'voltar': ficha volta às listas do backup (manopla de volta, SkinLayerArmorPieces como estava).
Nenhuma malha, material ou textura é alterado ou apagado. Imprime EZ_SO_MAO {json}.
"""
import json
import os
import shutil
import sys

import unreal

modo = sys.argv[1] if len(sys.argv) > 1 else 'estado'
EAL = unreal.EditorAssetLibrary
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
MANOPLA = 'SKM_Kael_Armored_Gauntlet_fix'
PELE = ('Subarmadura', 'pants', 'Botas', 'Luvas')   # partes do nome das peças que ficam direto sobre a pele
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
BAK = RAIZ + 'Saved/Backups/so_mao_mh_2026-12-11/'
r = {'modo': modo}


def nomes(lista):
    return [p.get_name() if p else None for p in lista]


ficha = EAL.load_asset(FICHA)
pecas = list(ficha.get_editor_property('armor_pieces'))
pele = list(ficha.get_editor_property('skin_layer_armor_pieces'))
r['antes'] = {'pecas': nomes(pecas), 'pele': nomes(pele)}
if modo == 'estado':
    print('EZ_SO_MAO ' + json.dumps(r, ensure_ascii=False))
    raise SystemExit
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_SO_MAO ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit
os.makedirs(BAK, exist_ok=True)
if not os.path.exists(BAK + 'DA_Hero_Kael_V2.uasset'):
    shutil.copy2(RAIZ + 'Content/EclipseZero/Data/Heroes/DA_Hero_Kael_V2.uasset', BAK + 'DA_Hero_Kael_V2.uasset')
    with open(BAK + 'listas_anteriores.json', 'w', encoding='utf-8') as f:
        json.dump({'pecas': [p.get_path_name() if p else None for p in pecas],
                   'pele': [p.get_path_name() if p else None for p in pele]}, f, ensure_ascii=False, indent=1)
    r['backup'] = BAK
else:
    r['backup'] = 'já existia (mantido)'

if modo == 'usar':
    pecas = [p for p in pecas if p and p.get_name() != MANOPLA]
    pele = [p for p in pecas if any(k in p.get_name() for k in PELE)]
else:
    with open(BAK + 'listas_anteriores.json', encoding='utf-8') as f:
        ant = json.load(f)
    pecas = [EAL.load_asset(c.split('.')[0]) for c in ant['pecas'] if c]
    pele = [EAL.load_asset(c.split('.')[0]) for c in ant['pele'] if c]
ficha.set_editor_property('armor_pieces', pecas)
ficha.set_editor_property('skin_layer_armor_pieces', pele)
EAL.save_loaded_asset(ficha, False)
r['depois'] = {'pecas': nomes(ficha.get_editor_property('armor_pieces')),
               'pele': nomes(ficha.get_editor_property('skin_layer_armor_pieces'))}
print('EZ_SO_MAO ' + json.dumps(r, ensure_ascii=False))
