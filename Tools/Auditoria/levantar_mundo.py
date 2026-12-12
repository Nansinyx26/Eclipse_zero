"""Levantamento rápido do L_Eclipse_Mundo para a auditoria visual AAA (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Auditoria/levantar_mundo.py
Conta atores por prefixo do rótulo e por classe, e lista tudo que parece muralha/portão/torre. Grava
Saved/auditoria_aaa/levantamento.json e imprime LEVANTAMENTO {resumo}."""
import collections
import json
import os
import re

import unreal

SAIDA = unreal.Paths.project_saved_dir() + 'auditoria_aaa/'
os.makedirs(SAIDA, exist_ok=True)
atores = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
prefixo = collections.Counter()
classe = collections.Counter()
muros = []
PAL = re.compile(r'mural|muro|wall|port[aã]o|gate|torre|tower|ameia|bastiao|fortific', re.I)
for a in atores:
    rot = a.get_actor_label()
    cl = a.get_class().get_name()
    classe[cl] += 1
    prefixo[rot.split('_')[0] if '_' in rot else rot[:12]] += 1
    if PAL.search(rot) or PAL.search(cl):
        org, ext = a.get_actor_bounds(False)
        malhas = sorted(set(c.static_mesh.get_path_name().split('.')[0] for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh))
        muros.append({'rotulo': rot, 'classe': cl, 'pos_m': [round(org.x / 100), round(org.y / 100), round(org.z / 100)],
                      'tam_m': [round(ext.x / 50, 1), round(ext.y / 50, 1), round(ext.z / 50, 1)], 'malhas': malhas[:6],
                      'tags': [str(t) for t in a.tags][:4]})
r = {'atores': len(atores), 'prefixos': prefixo.most_common(60), 'classes': classe.most_common(40), 'muros': muros}
json.dump(r, open(SAIDA + 'levantamento.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LEVANTAMENTO ' + json.dumps({'atores': len(atores), 'prefixos': prefixo.most_common(60), 'classes': classe.most_common(25),
                                    'muros': len(muros)}, ensure_ascii=False))
