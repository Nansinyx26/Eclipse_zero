"""Executa um script Python dentro do Unreal Editor aberto (execução remota oficial da Unreal).

Uso:
    python -I Tools/UnrealRemote/ez_remote.py <script.py>   (sem tempo limite: espera o script terminar)

Precisa do editor aberto com o projeto EclipseZero e de bRemoteExecution=True no DefaultEngine.ini
(só 127.0.0.1, TTL 0). O script roda no editor com a API `unreal`; a saída (print/log) volta aqui.
Sai com código 1 se o script falhar ou se nenhum editor responder.
"""
import argparse
import os
import sys
import time

MOTOR = r'C:\Program Files\Epic Games\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python'
sys.path.insert(0, MOTOR)
import remote_execution as rex  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('args', nargs='*', help='argumentos repassados ao script (sys.argv no editor)')
    ap.add_argument('--espera-editor', type=float, default=15, help='segundos procurando o editor')
    a = ap.parse_args()

    caminho = os.path.abspath(a.script).replace('\\', '/')
    cfg = rex.RemoteExecutionConfig()
    cfg.multicast_bind_address = '127.0.0.1'
    conexao = rex.RemoteExecution(cfg)
    conexao.start()
    try:
        fim = time.time() + a.espera_editor
        nos = []
        while time.time() < fim and not nos:
            todos = conexao.remote_nodes
            nos = [n for n in todos if 'EclipseZero' in str(n)] or (todos if len(todos) == 1 else [])
            time.sleep(0.25)
        if not nos:
            print('ERRO: nenhum Unreal Editor do EclipseZero respondeu (editor aberto? bRemoteExecution?)')
            return 1
        conexao.open_command_connection(nos[0]['node_id'])
        comando = ' '.join([caminho] + list(a.args))
        r = conexao.run_command(comando, unattended=True, exec_mode=rex.MODE_EXEC_FILE, raise_on_failure=False)
        for linha in r.get('output', []):
            print(linha.get('output', '').rstrip())
        if not r.get('success'):
            print('ERRO no script:', r.get('result'))
            return 1
        return 0
    finally:
        conexao.stop()


if __name__ == '__main__':
    sys.exit(main())
