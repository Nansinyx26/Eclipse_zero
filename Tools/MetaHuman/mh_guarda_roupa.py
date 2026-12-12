"""Cabelos, pelos e roupa de um MetaHuman pelo guarda-roupa do Creator (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_guarda_roupa.py <nome> <slot>=<item> ... [melanina=0..1]
Slot=- limpa o slot. Ex.: MH_Teste_Masculino Hair=WI_Hair_S_Messy Eyebrows=WI_Eyebrows_M_Natural Beard=WI_Beard_S_Full Outfits=WI_DefaultGarment
Itens do MetaHuman Creator Core Data (/MetaHumanCharacter/Optional/Grooms/Bindings/<tipo>/ e .../Clothing/), como em
example_add_grooms.py e example_add_clothing.py. Monte de novo depois (mh_montar.py). Imprime MH_ROUPA {json}.
"""
import json
import sys

import unreal

PASTAS = {'Hair': 'Grooms/Bindings/Hair', 'Eyebrows': 'Grooms/Bindings/Eyebrows', 'Eyelashes': 'Grooms/Bindings/Eyelashes',
          'Beard': 'Grooms/Bindings/Beards', 'Mustache': 'Grooms/Bindings/Mustaches', 'Peachfuzz': 'Grooms/Bindings/Peachfuzz',
          'Outfits': 'Clothing'}
nome = sys.argv[1]
pedidos = [a.split('=', 1) for a in sys.argv[2:] if '=' in a]
melanina = next((float(v) for k, v in pedidos if k == 'melanina'), None)
EAL = unreal.EditorAssetLibrary
a = EAL.load_asset(nome if nome.startswith('/') else '/Game/EclipseZero/Characters/MetaHumans/Heroes/' + nome)
col = a.internal_collection
r = {'personagem': nome, 'itens': {}, 'erros': []}
chaves = {}
for slot, item in pedidos:
    if slot == 'melanina':
        continue
    if item == '-':                              # limpa o slot (ex.: Beard=- num preset que vinha com barba)
        col.default_instance.set_single_slot_selection(slot, unreal.MetaHumanPaletteItemKey())
        r['itens'][slot] = 'removido'
        continue
    if item.startswith('/'):        # item fora do Core Data (ex.: groom do Fab em /Game/Fab/...)
        wi = EAL.load_asset(item)
        item = item.split('/')[-1].split('.')[0]
    else:
        wi = EAL.load_asset('/MetaHumanCharacter/Optional/%s/%s.%s' % (PASTAS.get(slot, slot), item, item))
    if not wi:
        r['erros'].append('item não encontrado: %s/%s' % (slot, item))
        continue
    chave = col.try_add_item_from_wardrobe_item(slot, wi)
    # set_single_slot_selection substitui o que já houver no slot (presets do Core Data vêm com seleções próprias)
    col.default_instance.set_single_slot_selection(slot, chave)
    ok = any(str(x.selection.slot_name) == slot for x in col.default_instance.get_slot_selection_data())
    r['itens'][slot] = '%s (%s)' % (item, 'ok' if ok else 'seleção recusada')
    chaves[slot] = chave
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
if sub.try_add_object_to_edit(a):
    try:
        sub.assemble_for_preview(character=a)
        if melanina is not None:
            for slot in ('Hair', 'Eyebrows', 'Beard', 'Mustache'):
                if slot not in chaves:
                    continue
                params = col.default_instance.get_instance_parameters(item_path=unreal.MetaHumanPaletteItemPath(item_key=chaves[slot]))
                p = next((x for x in params if x.name == 'Melanin'), None)
                if p:
                    p.set_float(value=melanina)
                    r['itens'][slot] += ' melanina=%.2f' % melanina
    except Exception as e:
        r['erros'].append(str(e)[:300])
    finally:
        if sub.is_object_added_for_editing(a):
            sub.remove_object_to_edit(a)
EAL.save_loaded_asset(a, False)
print('MH_ROUPA ' + json.dumps(r, ensure_ascii=False))
