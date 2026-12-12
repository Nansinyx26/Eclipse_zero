"""Lista os moradores (AEZNpcCharacter) do mapa aberto no editor: id, nome, função, zona, malha, serviços, agenda.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/auditar_npcs.py
Saída: Data/Mundo/auditoria_npcs.json e imprime AUDIT_NPCS {resumo}.
"""
import json

import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
r = []
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.EZNpcCharacter):
    m = a.get_editor_property('mesh')
    sk = m.get_skeletal_mesh_asset() if m else None
    un = a.get_editor_property('unrigged_visual')
    st = un.get_editor_property('static_mesh') if un else None
    r.append({'id': str(a.get_editor_property('npc_id')), 'nome': str(a.get_editor_property('npc_name')),
              'funcao': str(a.get_editor_property('npc_role')), 'regiao': str(a.get_editor_property('region')),
              'malha': (sk.get_name() if sk else None) or (st.get_name() if st else None),
              'servicos': [str(s) for s in a.get_editor_property('services')],
              'agenda': len(a.get_editor_property('schedule')), 'rota': len(a.get_editor_property('route')),
              'mercador': a.get_editor_property('merchant'), 'missao': a.get_editor_property('quest_giver')})
json.dump(r, open('C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Mundo/auditoria_npcs.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('AUDIT_NPCS ' + json.dumps({'mapa': w.get_name(), 'total': len(r)}))
