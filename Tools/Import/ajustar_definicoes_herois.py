"""Aplica o giro da malha sem esqueleto (-90° no yaw) nas 5 definições de herói já importadas.

Roda DENTRO do editor: python -I Tools/UnrealRemote/ez_remote.py Tools/Import/ajustar_definicoes_herois.py
(O importar_herois.py já faz isto nas importações novas; este script corrige os assets existentes.)
"""
import unreal

GIRO = unreal.Transform(location=[0.0, 0.0, 0.0], rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0),
                        scale=[1.0, 1.0, 1.0])
for nome in ('Kael', 'Lyra', 'Drakos', 'Sera', 'Orion'):
    caminho = '/Game/EclipseZero/Data/Heroes/DA_Hero_' + nome
    da = unreal.EditorAssetLibrary.load_asset(caminho)
    da.set_editor_property('unrigged_mesh_transform', GIRO)
    unreal.EditorAssetLibrary.save_loaded_asset(da, only_if_is_dirty=False)
    print('AJUSTADO', caminho, da.get_editor_property('unrigged_mesh_transform').rotation.rotator())
