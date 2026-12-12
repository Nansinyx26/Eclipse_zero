"""Medidas do corpo de um MetaHuman (roda no editor; monte de novo depois com mh_montar.py):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_medidas_corpo.py <asset> "<Medida>=<cm>" ...
Ativa as medidas pedidas (nomes do Creator: Height, Chest, Waist, Bicep, Neck, Forearm, Across Shoulder, Thigh, Calf...)
e aplica como o toolset oficial (metahuman_toolset.set_body_shape): set_body_constraints + commit_body_state +
reset_neck_to_body. Sem o commit a montagem ignora as medidas. Kael v2 (2026-12-04): ombro a ombro 47, peito 118,
cintura 79, bíceps 42, pescoço 44, antebraço 33,5. Imprime MH_MEDIDAS {json} (lido de volta).
"""
import json
import sys

import unreal
import metahuman_toolset.metahuman as m

P = sys.argv[1]
alvo = {k.replace('_', ' '): float(v) for k, v in (a.rsplit('=', 1) for a in sys.argv[2:])}   # '_' = espaço (Across_Shoulder)
s = m.MetaHumanToolset.begin_edit(P)
sub = m._METAHUMAN_SUBSYSTEM
cs = {str(c.name): c for c in sub.get_body_constraints(s.character)}
faltando = [k for k in alvo if k not in cs]
for k, v in alvo.items():
    if k in cs:
        cs[k].is_active = True
        cs[k].target_measurement = v
sub.set_body_constraints(character=s.character, body_constraints=list(cs.values()))
sub.commit_body_state(character=s.character)
m._METAHUMAN_WRAPPER.reset_neck_to_body(s.character)
lido = {str(c.name): round(c.target_measurement, 1) for c in sub.get_body_constraints(s.character) if c.is_active}
m.MetaHumanToolset.end_edit(s)
if sub.is_object_added_for_editing(s.character):   # end_edit não fecha: a montagem recusaria o asset
    sub.remove_object_to_edit(s.character)
unreal.EditorAssetLibrary.save_asset(P, False)
print('MH_MEDIDAS ' + json.dumps({'lido': lido, 'faltando': faltando}, ensure_ascii=False))
