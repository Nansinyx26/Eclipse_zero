"""Abre no editor o mapa do perfil do mundo (Tools/Mundo/perfil_mundo.py), se ainda não for o mapa aberto:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/abrir_mapa_perfil.py mundo=30k
Usado pelo Tools/Mundo/fase1_mundo.sh antes dos passos que trabalham no mapa aberto (início, clima, flora, fauna,
streaming, verificação e fotos), para retomar depois de reiniciar o editor. Não salva nada.
Saída: ABRIR {"mapa": ..., "antes": ..., "agora": ..., "abriu": bool}
"""
import json
import os
import sys

import unreal

sys.path.insert(0, 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Tools/Mundo')
from perfil_mundo import perfil  # noqa: E402

P = perfil()
ed = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
antes = ed.get_editor_world().get_path_name().split('.')[0]
abriu = False
if antes != P['mapa']:
    abriu = bool(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(P['mapa']))
agora = ed.get_editor_world().get_path_name().split('.')[0]
print('ABRIR ' + json.dumps({'mapa': P['mapa'], 'antes': antes, 'agora': agora, 'abriu': abriu}))
if agora != P['mapa']:
    print('ERRO: o mapa do perfil não abriu')
