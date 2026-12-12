"""Regenera a grama em volta do herói no PIE (com a janela minimizada o sistema de grama não tem câmeras) e informa
quantas instâncias de grama existem. python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/grama_aqui.py [raio_m]
Imprime GRAMA_AQUI {json}.
"""
import json
import sys

import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
p = h.get_actor_location()
cam = unreal.GameplayStatics.get_player_camera_manager(w, 0).get_camera_location()
n = unreal.EZWorldLibrary.regenerate_grass_at(w, [p, cam], False)
print('GRAMA_AQUI ' + json.dumps({'instancias': n, 'heroi_m': [round(p.x / 100), round(p.y / 100), round(p.z / 100)]}))
