"""Liga os efeitos de poder do Free Spline VFX às fichas do Kael (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/VFX/ligar_poderes_kael.py [param=valor ...]
Raio: BP_SplineVFX_ElectricLightning (lâmina e arcos até os alvos). Anel: BP_SplineVFX_EnergyLoop (área e poderes).
Parâmetros opcionais do Niagara (sem "User."), ex.: _ColorHue=0.0 _Width=1.0 _Brightness=1.0. Imprime PODERES {json}.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
B = '/Game/_SplineVFX/_GenericSource/BP/'
raio = unreal.load_class(None, B + 'BP_SplineVFX_ElectricLightning.BP_SplineVFX_ElectricLightning_C')
anel = unreal.load_class(None, B + 'BP_SplineVFX_EnergyLoop.BP_SplineVFX_EnergyLoop_C')
params = {}
for a in sys.argv[1:]:
    k, v = a.split('=')
    params[k] = float(v)
r = {}
for f in ('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH', '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael'):
    d = EAL.load_asset(f)
    d.set_editor_property('power_lightning_fx', raio)
    d.set_editor_property('power_ring_fx', anel)
    d.set_editor_property('power_fx_params', params)
    EAL.save_loaded_asset(d, False)
    r[f.split('/')[-1]] = [str(d.get_editor_property('power_lightning_fx')), str(d.get_editor_property('power_ring_fx')), params]
print('PODERES ' + json.dumps(r, ensure_ascii=False))
