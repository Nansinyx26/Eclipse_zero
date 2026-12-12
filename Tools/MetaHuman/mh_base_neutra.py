"""Deixa um personagem-base pronto para a personalização em runtime (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_base_neutra.py <personagem> <claridade_pele>
Olhos claros e neutros (o multiplicador "Iris Color Multiply" tinge a íris clara em qualquer cor) e a pele clara
(o multiplicador da cor assada escurece até os tons escuros da paleta). Mesmas chamadas do MetaHumanGenerator Toolset
(set_eye_color, set_skin_tone). Depois: mh_montar.py <personagem> HIGH. Imprime MH_NEUTRA {json}.
"""
import json
import sys

import unreal

nome = sys.argv[1]
claridade = float(sys.argv[2]) if len(sys.argv) > 2 else 0.15
EAL = unreal.EditorAssetLibrary
a = EAL.load_asset('/Game/EclipseZero/Characters/MetaHumans/Heroes/' + nome)
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
r = {'personagem': nome}
from metahuman_toolset.metahuman import MetaHumanToolset, EyeColor, SkinTone   # o toolset oficial (Python)

s = MetaHumanToolset.begin_edit(a.get_path_name())
try:
    # As structs Python do toolset ignoram argumentos no construtor (gravaria zeros): atribuir campo a campo.
    olho = EyeColor()
    olho.temperature = 0.45
    olho.brightness = 0.92
    pele = SkinTone()
    pele.lightness = claridade
    pele.redness = 0.5
    MetaHumanToolset.set_eye_color(s, olho)
    MetaHumanToolset.set_skin_tone(s, pele)
    e = a.eyes_settings.eye_right.iris
    r['olhos'] = [round(e.primary_color_u, 3), round(e.primary_color_v, 3)]
    r['pele'] = [round(a.skin_settings.skin.u, 3), round(a.skin_settings.skin.v, 3)]
finally:
    MetaHumanToolset.end_edit(s)
EAL.save_loaded_asset(a, False)
print('MH_NEUTRA ' + json.dumps(r, ensure_ascii=False))
