"""Liga as partículas em volta da espada do Kael (T-024) às fichas DA_Hero_Kael_MH e DA_Hero_Kael (editor, PIE parado).
    python -I Tools/UnrealRemote/ez_remote.py Tools/VFX/ligar_aura_espada.py <ParticleFollow|Magic|EnergyLoop|nenhum> [param=valor ...]
Usa os atores do Free Spline VFX (/Game/_SplineVFX/_GenericSource/BP/BP_SplineVFX_<nome>); a spline vai da
empunhadura à ponta e segue a arma (AEZHeroCharacter::UpdateWeaponAura). Parâmetros do Niagara sem "User.",
ex.: _ColorHue=0.6 _Width=1 _Brightness=2. Imprime AURA {json}.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
nome = sys.argv[1] if len(sys.argv) > 1 else 'ParticleFollow'
params = {}
for a in sys.argv[2:]:
    k, v = a.split('=')
    params[k] = float(v)
cls = None
if nome != 'nenhum':
    cls = unreal.load_class(None, '/Game/_SplineVFX/_GenericSource/BP/BP_SplineVFX_%s.BP_SplineVFX_%s_C' % (nome, nome))
r = {'efeito': nome, 'classe': str(cls), 'params': params}
for f in ('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH', '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael'):
    d = EAL.load_asset(f)
    d.set_editor_property('weapon_aura_fx', cls)
    d.set_editor_property('weapon_aura_params', params)
    EAL.save_loaded_asset(d, False)
print('AURA ' + json.dumps(r, ensure_ascii=False))
