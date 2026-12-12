"""Liga o SACAR e o GUARDAR v5 (Tools/Animacao/gerar_sacar_guardar.py) nas fichas do Kael e ativa a simulação no
groom do CABELO do MetaHuman (para o vento: AEZHeroCharacter::UpdateHairWind), com backup do groom:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/ligar_sacar_guardar.py
Imprime SACAR_GUARDAR_LIGADO {json}."""
import json
import os
import shutil

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
E = '/Game/EclipseZero/Animations/Kael/Espada/'
GROOM = '/Game/Fab/MetaHuman_Broccoli_Fade_2/Hair_TEKATI_Broccoli_Fade_no2/Hair_TEKATI_Broccoli_Fade_no2'
r = {}
for f in ('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH', '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael'):
    d = EAL.load_asset(f)
    d.set_editor_property('draw_anim', EAL.load_asset(E + 'A_Kael_sacar_espada'))
    d.set_editor_property('draw_attach_time', 0.4)
    d.set_editor_property('sheathe_anim', EAL.load_asset(E + 'A_Kael_guardar_espada_v5'))
    d.set_editor_property('sheathe_attach_time', 0.62)
    EAL.save_loaded_asset(d, False)
    r[f.split('/')[-1]] = [str(d.get_editor_property('draw_anim').get_name()), str(d.get_editor_property('sheathe_anim').get_name())]
arq = RAIZ + 'Content/' + GROOM[len('/Game/'):] + '.uasset'
bak = RAIZ + 'Saved/bak_dedos/' + os.path.basename(arq) + '.antes_simulacao'
if os.path.exists(arq) and not os.path.exists(bak):
    shutil.copy2(arq, bak)
g = EAL.load_asset(GROOM)
fis = list(g.get_editor_property('hair_groups_physics'))
for p in fis:
    s = p.get_editor_property('solver_settings')
    s.set_editor_property('enable_simulation', True)
    p.set_editor_property('solver_settings', s)
g.set_editor_property('hair_groups_physics', fis)
EAL.save_loaded_asset(g, False)
r['groom_simulacao'] = [p.get_editor_property('solver_settings').get_editor_property('enable_simulation') for p in g.get_editor_property('hair_groups_physics')]
print('SACAR_GUARDAR_LIGADO ' + json.dumps(r))
