"""Limpa as animações da ficha DA_Hero_Kael_V2 que não são do esqueleto do corpo MetaHuman (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_ficha_v2_anims.py
Cada campo de animação com esqueleto diferente vira a equivalente *_MH (Characters/MetaHumans/Animation) ou fica vazio.
(As animações próprias do Kael — sacar/guardar espada, poderes — precisam ser redirecionadas para o MetaHuman: pendente.)
Imprime EZ_V2_ANIMS {json}.
"""
import json

import unreal

EAL = unreal.EditorAssetLibrary
MHA = '/Game/EclipseZero/Characters/MetaHumans/Animation/'
d = EAL.load_asset('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2')
corpo = EAL.load_asset('/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh')
esq = corpo.skeleton
TROCA = {'stowed_locomotion_blend_space': 'BS_Idle_Walk_Run_MH', 'combat_idle_anim': 'MM_Idle_MH', 'dash_anim': 'MM_Dash_MH'}
r = {'trocados': {}, 'limpos': [], 'ok': []}


def compat(a):
    try:
        return a is not None and a.get_editor_property('skeleton') == esq
    except Exception:
        return False


for campo in ('sheathe_anim', 'draw_anim', 'locomotion_blend_space', 'stowed_locomotion_blend_space', 'jump_anim', 'fall_anim',
              'dodge_anim', 'hit_anim', 'death_anim', 'heavy_attack_anim', 'charged_attack_anim', 'combat_idle_anim', 'dash_anim',
              'helmet_anim'):
    a = d.get_editor_property(campo)
    if a is None or compat(a):
        r['ok'].append(campo)
        continue
    novo = EAL.load_asset(MHA + TROCA[campo]) if campo in TROCA else None
    d.set_editor_property(campo, novo)
    if novo:
        r['trocados'][campo] = novo.get_name()
    else:
        r['limpos'].append(campo)
for campo in ('idle_variations', 'combat_idle_variations', 'light_attack_anims'):
    lst = list(d.get_editor_property(campo))
    boas = [a for a in lst if compat(a)]
    if len(boas) != len(lst):
        d.set_editor_property(campo, boas)
        r['limpos'].append('%s (%d->%d)' % (campo, len(lst), len(boas)))
mapa = d.get_editor_property('attack_anims')
bons = {k: v for k, v in mapa.items() if compat(v)}
if len(bons) != len(mapa):
    d.set_editor_property('attack_anims', bons)
    r['limpos'].append('attack_anims (%d->%d)' % (len(mapa), len(bons)))
EAL.save_loaded_asset(d, False)
print('EZ_V2_ANIMS ' + json.dumps(r, ensure_ascii=False))
