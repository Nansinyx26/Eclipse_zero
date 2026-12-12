"""Captura a tela real do jogo no PIE COM a HUD (os SceneCapture não mostram widgets):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_tela.py
Usa 'Shot showui'; o arquivo sai em Saved/Screenshots/WindowsEditor/ScreenShotNNNNN.png (o mais recente).
Imprime FOTO_TELA pedida.
"""
import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
# pelo PlayerController: o 'Shot' é tratado pelo viewport do jogo (sem o jogador o comando não grava nada)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
unreal.SystemLibrary.execute_console_command(w, 'Shot showui', pc)
print('FOTO_TELA pedida')
