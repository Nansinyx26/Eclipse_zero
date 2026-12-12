"""Procura, nas animações do Kael, um gesto que sirva para GUARDAR a espada nas costas: o quadro em que a mão direita
chega mais perto do ponto onde o cabo fica nas costas (osso das costas + WeaponBackTransform + empunhadura).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/achar_guardar_espada.py
Imprime GUARDAR {json}: por animação, a menor distância (cm), o instante e a fração.
"""
import json

import unreal

EAL = unreal.EditorAssetLibrary
APE = unreal.AnimPoseExtensions
d = EAL.load_asset('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH')
mao_t = d.get_editor_property('weapon_hand_transform')
costas_t = d.get_editor_property('weapon_back_transform')
osso_costas = str(d.get_editor_property('weapon_back_bone'))
osso_mao = str(d.get_editor_property('weapon_hand_bone'))
# empunhadura no espaço da arma = onde a mão fica quando a arma está na mão
grip = unreal.MathLibrary.inverse_transform_location(mao_t, unreal.Vector(0, 0, 0))
P = '/Game/EclipseZero/Animations/'
CAND = ['Paragon/KwangManny/Kael/Ability_Q_Throw_Kael', 'Paragon/KwangManny/Kael/Cast_Kael',
        'Paragon/KwangManny/Kael/Ability_R_Intro_Kael', 'Paragon/KwangManny/Kael/Ability_RMB_Kael',
        'Paragon/GreystoneManny/Kael/Ability_Q_Kael', 'Paragon/GreystoneManny/Kael/Ability_Ultimate_Kael',
        'Paragon/GreystoneManny/Kael/Attack_RMB_Kael', 'Paragon/GreystoneManny/Kael/Deflect_InPlace_Kael',
        'Paragon/KwangManny/Kael/PrimaryAttack_A_Slow_Recovery_Kael', 'Paragon/GreystoneManny/Kael/Attack_A_Slow_Recovery_Kael',
        'Paragon/GreystoneManny/Kael/Attack_B_Slow_Recovery_Kael', 'Paragon/GreystoneManny/Kael/Attack_C_Slow_Recovery_Kael',
        'Paragon/GreystoneManny/Kael/Attack_D_Slow_Recovery_Kael', 'Paragon/KwangManny/Kael/PrimaryAttack_C_Slow_Recovery_Kael']
OPC = unreal.AnimPoseEvaluationOptions()
r = {}
for c in CAND:
    seq = EAL.load_asset(P + c)
    if not seq:
        r[c.split('/')[-1]] = 'ausente'
        continue
    n = seq.get_number_of_sampled_keys() if hasattr(seq, 'get_number_of_sampled_keys') else int(seq.get_play_length() * 30)
    melhor = (1e9, 0)
    for q in range(n):
        pose = APE.get_anim_pose_at_frame(seq, q, OPC)
        m = APE.get_bone_pose(pose, osso_mao, unreal.AnimPoseSpaces.WORLD)
        b = APE.get_bone_pose(pose, osso_costas, unreal.AnimPoseSpaces.WORLD)
        alvo = unreal.MathLibrary.transform_location(unreal.MathLibrary.compose_transforms(costas_t, b), grip)
        dist = (m.translation - alvo).length()
        if dist < melhor[0]:
            melhor = (dist, q)
    t = seq.get_play_length() * melhor[1] / max(1, n - 1)
    r[c.split('/')[-1]] = [round(melhor[0], 1), round(t, 2), round(melhor[1] / max(1, n - 1), 2), round(seq.get_play_length(), 2)]
print('GUARDAR ' + json.dumps(dict(sorted(r.items(), key=lambda kv: kv[1][0] if isinstance(kv[1], list) else 1e9))))
