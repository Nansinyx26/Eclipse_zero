"""Liga as animações do Paragon (Kwang/Greystone, redirecionadas para o kael_rig) ao Kael (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/ligar_paragon_kael.py
- Golpes: mapeamento pelo MOVIMENTO medido (Tools/Animacao/analisar_anims.py -> Data/Combate/ANIMATION_MANIFEST.csv).
  A estocada (thrust) continua com a animação criada no projeto (não há estocada pura nesses heróis).
- Guarda (CombatIdleAnim) = Kwang Idle; reação = Greystone HitReact_Front; morte = Greystone Death;
  pulo = Kwang Jump_Start/Apex.
- Locomoção: blend space 2D novo BS_Kael_Paragon (X direção −180…180, Y velocidade 0…650): parado = Idle, 375 =
  Jog Fwd/Bwd/Left/Right, 650 = Sprint_Fwd.
Fichas: DA_Hero_Kael_MH e DA_Hero_Kael. Imprime LIGAR_PARAGON {json}.
"""
import json

import unreal

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
K = '/Game/EclipseZero/Animations/Paragon/KwangManny/Kael/'
G = '/Game/EclipseZero/Animations/Paragon/GreystoneManny/Kael/'
PROPRIA = '/Game/EclipseZero/Animations/Kael/Espada/'
GOLPES = {
    'light1': G + 'Attack_C_Fast_Kael', 'light2': G + 'Attack_B_Slow_Kael', 'light3': G + 'Attack_A_Fast_Kael',
    'uppercut': K + 'PrimaryAttack_A_Slow_Kael', 'slam': G + 'Ability_E_Kael', 'heavy': K + 'PrimaryAttack_C_Slow_Kael',
    'charged': G + 'Attack_C_Med_Kael', 'reverse': K + 'PrimaryAttack_D_Slow_Kael', 'wave': G + 'Attack_A_Slow_Kael',
    'spin': K + 'Ability_R_Kael', 'finisher': G + 'Ability_R_Kael', 'thrust': PROPRIA + 'A_Kael_thrust',
}
r = {'golpes': {}, 'erros': []}


def a(caminho):
    x = EAL.load_asset(caminho)
    if not x:
        r['erros'].append('ausente: ' + caminho)
    return x


# blend space de locomoção
bs_caminho = '/Game/EclipseZero/Animations/Paragon/BS_Kael_Paragon'
d0 = EAL.load_asset('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH')
malha = d0.get_editor_property('skeletal_mesh')
malha = malha.load_synchronous() if hasattr(malha, 'load_synchronous') else malha
esq = malha.get_editor_property('skeleton')
bs = EAL.load_asset(bs_caminho)
if not bs:
    fab = unreal.BlendSpaceFactoryNew()
    fab.set_editor_property('target_skeleton', esq)
    bs = AT.create_asset('BS_Kael_Paragon', '/Game/EclipseZero/Animations/Paragon', unreal.BlendSpace, fab)
eixos = bs.get_editor_property('blend_parameters')
for i, (nome, mn, mx, grade) in enumerate((('Direction', -180.0, 180.0, 8), ('Speed', 0.0, 650.0, 4))):
    p = eixos[i]
    p.set_editor_property('display_name', nome)
    p.set_editor_property('min', mn)
    p.set_editor_property('max', mx)
    p.set_editor_property('grid_num', grade)
    eixos[i] = p
bs.set_editor_property('blend_parameters', eixos)
amostras = []
for anim, x, y in ((K + 'Idle_Kael', d, 0.0) for d in (-180.0, -90.0, 0.0, 90.0, 180.0)):
    pass
pontos = [(K + 'Idle_Kael', dd, 0.0) for dd in (-180.0, -90.0, 0.0, 90.0, 180.0)] + [
    (K + 'Jog_Fwd_Kael', 0.0, 375.0), (K + 'Jog_Bwd_Kael', -180.0, 375.0), (K + 'Jog_Bwd_Kael', 180.0, 375.0),
    (K + 'Jog_Left_Kael', -90.0, 375.0), (K + 'Jog_Right_Kael', 90.0, 375.0),
    (K + 'Sprint_Fwd_Kael', 0.0, 650.0), (K + 'Jog_Left_Kael', -90.0, 650.0), (K + 'Jog_Right_Kael', 90.0, 650.0),
    (K + 'Jog_Bwd_Kael', -180.0, 650.0), (K + 'Jog_Bwd_Kael', 180.0, 650.0)]
for caminho, x, y in pontos:
    an = a(caminho)
    if not an:
        continue
    s = unreal.BlendSample()
    s.set_editor_property('animation', an)
    s.set_editor_property('sample_value', unreal.Vector(x, y, 0))
    s.set_editor_property('rate_scale', 1.0)
    amostras.append(s)
bs.set_editor_property('sample_data', amostras)
# Trocar sample_data pelo Python NÃO recalcula a grade/triangulação: o blend space devolve a pose de referência
# (braços abertos) no jogo. Abrir o editor do asset recalcula (BUGS_E_SOLUCOES); depois fecha e salva.
AES = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
AES.open_editor_for_assets([bs])
AES.close_all_editors_for_asset(bs)
EAL.save_loaded_asset(bs, False)
r['blend_space'] = [bs_caminho, len(bs.get_editor_property('sample_data'))]

for ficha in ('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH', '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael'):
    d = EAL.load_asset(ficha)
    mapa = {}
    for g, c in GOLPES.items():
        an = a(c)
        if an:
            mapa[g] = an
    d.set_editor_property('attack_anims', mapa)
    for prop, c in (('combat_idle_anim', K + 'Idle_Kael'), ('hit_anim', G + 'HitReact_Front_Kael'),
                    ('death_anim', G + 'Death_Kael'), ('jump_anim', K + 'Jump_Start_Kael'),
                    ('fall_anim', K + 'Jump_Apex_Kael')):
        an = a(c)
        if an:
            d.set_editor_property(prop, an)
    d.set_editor_property('locomotion_blend_space', bs)
    EAL.save_loaded_asset(d, False)
    r['golpes'][ficha.split('/')[-1]] = len(mapa)
print('LIGAR_PARAGON ' + json.dumps(r, ensure_ascii=False))
