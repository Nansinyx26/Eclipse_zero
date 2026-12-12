"""Cria o MetaHuman de um NPC a partir de um preset do MetaHuman Creator Core Data (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_npc_criar.py <npc_id> <Preset> [Nome]
Ex.: aur_bento Jorge Bento  ->  /Game/EclipseZero/Characters/MetaHumans/NPCs/aur_bento/MHC_NPC_Bento
Copia o preset (/MetaHumanCharacter/Optional/Presets/<Preset>; o original não é tocado), como o mh_candidatos.py.
Se o asset já existe, não sobrescreve (só informa). Depois (mesmo caminho completo):
    Tools/MetaHuman/mh_preparar.py <caminho> rig texturas     (auto-rig e texturas: serviço em nuvem da Epic)
    Tools/MetaHuman/mh_montar.py <caminho> HIGH <pasta>/Montado
DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md §7. Imprime MH_NPC {json}."""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
npc_id, preset = sys.argv[1], sys.argv[2]
nome = sys.argv[3] if len(sys.argv) > 3 else preset
pasta = '/Game/EclipseZero/Characters/MetaHumans/NPCs/' + npc_id
destino = '%s/MHC_NPC_%s' % (pasta, nome)
r = {'npc': npc_id, 'preset': preset, 'asset': destino}
if EAL.does_asset_exist(destino):
    r['ja_existia'] = True
else:
    origem = None
    for c in ('/MetaHumanCharacter/Optional/Presets/%s/%s' % (preset, preset), '/MetaHumanCharacter/Optional/Presets/%s' % preset):
        if EAL.does_asset_exist(c):
            origem = c
            break
    if not origem:
        r['erro'] = 'preset não encontrado'
    else:
        copia = EAL.duplicate_asset(origem, destino)
        if copia:
            EAL.save_loaded_asset(copia, False)
            r['criado_de'] = origem
        else:
            r['erro'] = 'duplicate_asset falhou'
a = EAL.load_asset(destino) if 'erro' not in r else None
if a:
    r['classe'] = a.get_class().get_name()
    sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    if sub.try_add_object_to_edit(a):
        try:
            r['pode_montar'] = sub.can_build_meta_human(a)
        finally:
            sub.remove_object_to_edit(a)
print('MH_NPC ' + json.dumps(r, ensure_ascii=False))
