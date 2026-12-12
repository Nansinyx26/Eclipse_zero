"""Liga as animações de espada criadas no projeto às fichas do Kael (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/ligar_golpes_kael.py
DA_Hero_Kael_MH e DA_Hero_Kael (mesmo kael_rig): AttackAnims (golpe da DT_Attacks -> A_Kael_<golpe>),
CombatIdleAnim = A_Kael_guarda, DashAnim = A_Kael_dash, DodgeAnim = A_Kael_esquiva; mantém as listas antigas como
reserva. Imprime LIGAR {json}.
"""
import json

import unreal

PASTA = '/Game/EclipseZero/Animations/Kael/Espada/'
GOLPES = ['light1', 'light2', 'light3', 'uppercut', 'thrust', 'slam', 'heavy', 'charged', 'reverse', 'wave', 'spin',
          'finisher']
EAL = unreal.EditorAssetLibrary
r = {}
for ficha in ('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH', '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael'):
    d = EAL.load_asset(ficha)
    if not d:
        r[ficha] = 'ausente'
        continue
    mapa = {}
    for g in GOLPES:
        a = EAL.load_asset(PASTA + 'A_Kael_' + g)
        if a:
            mapa[g] = a
    d.set_editor_property('attack_anims', mapa)
    for prop, nome in (('combat_idle_anim', 'guarda'), ('dash_anim', 'dash'), ('dodge_anim', 'esquiva')):
        a = EAL.load_asset(PASTA + 'A_Kael_' + nome)
        if a:
            d.set_editor_property(prop, a)
    EAL.save_loaded_asset(d, False)
    r[ficha.split('/')[-1]] = {'golpes': len(mapa), 'guarda': bool(d.get_editor_property('combat_idle_anim'))}
print('LIGAR ' + json.dumps(r, ensure_ascii=False))
