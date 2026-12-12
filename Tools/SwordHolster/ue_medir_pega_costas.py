"""Mede, nas animações de sacar e guardar do Kael v2, a distância entre a pega da mão (socket Sword_Grip_R) e o cabo da
espada nas costas no quadro da troca (DrawAttachTime / SheatheAttachTime), com o encaixe antigo (WeaponBackTransform =
identidade) e o atual do DA. Só leitura. Roda no editor:
    python -I Tools/UnrealRemote/ez_remote.py Tools/SwordHolster/ue_medir_pega_costas.py
Pose avaliada com a malha do corpo (proporções do Kael), espaço do componente. Imprime EZ_PEGA {json}.
"""
import json
import sys

import unreal

sys.stdout.reconfigure(encoding="utf-8")
EAL = unreal.EditorAssetLibrary
ML = unreal.MathLibrary
APE = unreal.AnimPoseExtensions
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
CORPO = '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh'
d = EAL.load_asset(FICHA)
corpo = EAL.load_asset(CORPO)


def sock_local(nome):
    s = corpo.find_socket(nome)
    return str(s.get_editor_property('bone_name')), unreal.Transform(
        s.get_editor_property('relative_location'), s.get_editor_property('relative_rotation'), s.get_editor_property('relative_scale'))


osso_c, loc_c = sock_local(str(d.get_editor_property('weapon_back_bone')))
osso_m, loc_m = sock_local('Sword_Grip_R')
novo = d.get_editor_property('weapon_back_transform')
op = unreal.AnimPoseEvaluationOptions()
op.set_editor_property('optional_skeletal_mesh', corpo)
r = {'osso_costas': osso_c, 'osso_mao': osso_m}


def lista(v):
    return [round(v.x, 1), round(v.y, 1), round(v.z, 1)]


for nome, prop_anim, prop_t in (('sacar', 'draw_anim', 'draw_attach_time'), ('guardar', 'sheathe_anim', 'sheathe_attach_time')):
    soft = d.get_editor_property(prop_anim)
    anim = unreal.SystemLibrary.load_asset_blocking(soft) if soft else None
    if not anim:
        r[nome] = 'sem animação'
        continue
    t0 = d.get_editor_property(prop_t)
    linhas = []
    for dt in (-0.1, 0.0, 0.1):
        t = max(0.0, t0 + dt)
        pose = APE.get_anim_pose_at_time(anim, t, op)
        costas = ML.compose_transforms(loc_c, APE.get_bone_pose(pose, osso_c, unreal.AnimPoseSpaces.WORLD))
        pega = ML.compose_transforms(loc_m, APE.get_bone_pose(pose, osso_m, unreal.AnimPoseSpaces.WORLD)).translation
        cabo_antigo = costas.translation
        cabo_novo = ML.compose_transforms(novo, costas).translation
        linhas.append({'t': round(t, 2), 'pega_mao': lista(pega), 'cabo_antigo': lista(cabo_antigo), 'cabo_novo': lista(cabo_novo),
                       'dist_antigo_cm': round((pega - cabo_antigo).length(), 1), 'dist_novo_cm': round((pega - cabo_novo).length(), 1)})
    r[nome] = {'anim': anim.get_name(), 'troca_s': round(t0, 2), 'quadros': linhas}
print('EZ_PEGA ' + json.dumps(r, ensure_ascii=False))
