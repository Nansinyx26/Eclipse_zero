"""Mede onde está o tempo do quadro no PIE (profiler CSV da engine).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/perfil_quadro.py iniciar|parar
'parar' grava Saved/Profiling/CSV/*.csv (1ª coluna EVENTS vazia; ver FrameTime, GameThreadTime, GPUTime e, para a VRAM,
GPUMem/LocalUsedMB × GPUMem/LocalBudgetMB).
"""
import sys

import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w, 'CsvProfile Start' if sys.argv[1] == 'iniciar' else 'CsvProfile Stop')
print('PERFIL', sys.argv[1])
