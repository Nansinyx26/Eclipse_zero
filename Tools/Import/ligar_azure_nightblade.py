"""Põe a Azure Nightblade no Kael (DA_Hero_Kael_MH) alinhando a guarda dela à guarda da espada antiga, para manter
a calibração de mão/costas que já funcionava. Backup: Saved/Backups_DA/DA_Hero_Kael_MH.uasset.bak_antes_nightblade.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/ligar_azure_nightblade.py [voltar]
Perfil medido (Saved/perfil_espadas.py): antiga com ponta em −Z e guarda em z=+44,6; Nightblade com cabo em −Z e
guarda em z=−25,2. Alinhamento: giro de 180° em Y (inverte a lâmina) + 19,4 cm em Z. Imprime NIGHTBLADE_KAEL {json}.
"""
import json
import sys
import unreal

DA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH'
NOVA = '/Game/EclipseZero/Weapons/Kael/azure_nightblade/Azure_Nightblade/StaticMeshes/Azure_Nightblade'
ANTIGA = '/Game/EclipseZero/Weapons/Kael/kael_espada_oficial/StaticMeshes/kael_espada_oficial'
# calibração da espada antiga (medida e testada antes; valores do DA em 2026-11-27)
MAO = unreal.Transform(location=[-2.13, -44.33, -4.89], rotation=unreal.Quat(-0.416949, -0.440954, -0.595744, 0.526120).rotator(), scale=[0.63, 0.63, 0.63])
COSTAS = unreal.Transform(location=[-5.78, -21.79, -14.77], rotation=unreal.Quat(0.017430, -0.224120, -0.210355, 0.951429).rotator(), scale=[0.63, 0.63, 0.63])
ALINHA = unreal.Transform(location=[0.0, 0.0, 19.4], rotation=unreal.Rotator(roll=0.0, pitch=180.0, yaw=0.0), scale=[1.0, 1.0, 1.0])

da = unreal.load_asset(DA)
if sys.argv[1:] == ['voltar']:
    da.set_editor_property('weapon_mesh', unreal.load_asset(ANTIGA))
    da.set_editor_property('weapon_hand_transform', MAO)
    da.set_editor_property('weapon_back_transform', COSTAS)
    r = {'voltou': 'kael_espada_oficial'}
else:
    mao = unreal.MathLibrary.compose_transforms(ALINHA, MAO)
    costas = unreal.MathLibrary.compose_transforms(ALINHA, COSTAS)
    da.set_editor_property('weapon_mesh', unreal.load_asset(NOVA))
    da.set_editor_property('weapon_hand_transform', mao)
    da.set_editor_property('weapon_back_transform', costas)
    # confere: a guarda nova (0,0,-25,2) deve cair onde caía a guarda antiga (0,0,44,6)
    g_nova = unreal.MathLibrary.transform_location(mao, unreal.Vector(0, 0, -25.2))
    g_antiga = unreal.MathLibrary.transform_location(MAO, unreal.Vector(0, 0, 44.6))
    p_nova = unreal.MathLibrary.transform_location(mao, unreal.Vector(0, 0, 95.1))
    p_antiga = unreal.MathLibrary.transform_location(MAO, unreal.Vector(0, 0, -95.1))
    r = {'guarda_nova': [round(g_nova.x, 2), round(g_nova.y, 2), round(g_nova.z, 2)],
         'guarda_antiga': [round(g_antiga.x, 2), round(g_antiga.y, 2), round(g_antiga.z, 2)],
         'ponta_nova': [round(p_nova.x, 1), round(p_nova.y, 1), round(p_nova.z, 1)],
         'ponta_antiga': [round(p_antiga.x, 1), round(p_antiga.y, 1), round(p_antiga.z, 1)]}
unreal.EditorAssetLibrary.save_loaded_asset(da, only_if_is_dirty=False)
print('NIGHTBLADE_KAEL ' + json.dumps(r))
