"""Fase 7/8 · Mapa de protótipo para testar o herói, a movimentação e as duas câmeras.

Roda DENTRO do Unreal Editor:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/criar_mapa_prototipo.py

Cria /Game/EclipseZero/Maps/L_Prototipo_Movimento: chão de teste (só para medir movimento; a primeira
região de verdade é a Fase 10), sol/céu/neblina volumétrica, PlayerStart, o Edifício Cyberpunk do jogo
original como referência de escala e o BP_EZGameMode como modo de jogo. Recria o mapa se já existir.
"""
import json
import re

import unreal

ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin'
MAPA = '/Game/EclipseZero/Maps/L_Prototipo_Movimento'
MODO = '/Game/EclipseZero/Blueprints/Core/BP_EZGameMode'

nivel = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
atores = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
biblioteca = unreal.EditorAssetLibrary


def criar(classe, local=(0, 0, 0), giro=(0, 0, 0), rotulo=None):
    """giro = (pitch, yaw, roll). Atenção: unreal.Rotator posicional é (roll, pitch, yaw)."""
    pitch, yaw, roll = giro
    a = atores.spawn_actor_from_class(classe, unreal.Vector(*local), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    if rotulo:
        a.set_actor_label(rotulo)
    return a


UNIDADES_POR_METRO = 34.0   # escala do jogo web (tools/importar_prop.py)


def medidas_reais_cm(estrutura_id):
    """Largura, profundidade e altura reais (cm) de js/assets/estruturas/indice.js do original.
    Os GLB do Meshy vêm normalizados (~1,8 m); o jogo web aplicava estas medidas em código."""
    with open(ORIGEM + '/js/assets/estruturas/indice.js', encoding='utf-8') as f:
        texto = f.read()
    m = re.search(r'"%s":\{[^}]*"w":([\d.]+),"d":([\d.]+),"h":([\d.]+)' % re.escape(estrutura_id), texto)
    if not m:
        raise RuntimeError('medidas não encontradas no indice.js: ' + estrutura_id)
    return [float(v) * 100.0 / UNIDADES_POR_METRO for v in m.groups()]


def importar_predio():
    arquivo = ORIGEM + '/Edifício_Cyberpunk.glb'   # versão de alto detalhe (388 mil triângulos)
    destino = '/Game/EclipseZero/Buildings/Cyberpunk'
    ascii_dir = destino + '/Edificio_Cyberpunk'
    if biblioteca.does_directory_exist(ascii_dir):
        biblioteca.delete_directory(ascii_dir)
    tarefa = unreal.AssetImportTask()
    tarefa.set_editor_property('filename', arquivo)
    tarefa.set_editor_property('destination_path', destino)
    tarefa.set_editor_property('automated', True)
    tarefa.set_editor_property('replace_existing', True)
    tarefa.set_editor_property('save', True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([tarefa])
    # Nome sem acento: caminhos ASCII evitam problemas no empacotamento Android
    biblioteca.rename_directory(destino + '/Edifício_Cyberpunk', ascii_dir)
    for p in biblioteca.list_assets(ascii_dir, recursive=True):
        obj = biblioteca.load_asset(p)
        if isinstance(obj, unreal.StaticMesh):
            novo = ascii_dir + '/StaticMeshes/SM_Edificio_Cyberpunk'
            if biblioteca.rename_asset(obj.get_path_name(), novo):
                return biblioteca.load_asset(novo)
            return obj
    return None


def main():
    relatorio = {}
    # Mapa em branco sem nome e "salvar como" no fim: new_level(MAPA) falha se uma tentativa anterior
    # deixou o pacote na memória sem salvar (ver BUGS_E_SOLUCOES.md). O mapa antigo só é apagado
    # depois que o mapa em branco está aberto (não dá para apagar o nível carregado).
    mundo_novo = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    if not mundo_novo:
        raise RuntimeError('new_blank_map falhou')
    if biblioteca.does_asset_exist(MAPA):
        biblioteca.delete_asset(MAPA)

    # Chão de teste: 200 m x 200 m
    chao = criar(unreal.StaticMeshActor, (0, 0, -50), rotulo='Chao_Teste')
    comp = chao.static_mesh_component
    comp.set_static_mesh(biblioteca.load_asset('/Engine/BasicShapes/Cube'))
    chao.set_actor_scale3d(unreal.Vector(200, 200, 1))

    sol = criar(unreal.DirectionalLight, (0, 0, 2000), (-38, -35, 0), 'Sol')
    sol.light_component.set_editor_property('atmosphere_sun_light', True)
    sol.light_component.set_editor_property('intensity', 8.0)
    criar(unreal.SkyAtmosphere, rotulo='Atmosfera')
    ceu = criar(unreal.SkyLight, (0, 0, 500), rotulo='Luz_Ceu')
    ceu.light_component.set_editor_property('real_time_capture', True)
    neblina = criar(unreal.ExponentialHeightFog, rotulo='Neblina')
    neblina.component.set_editor_property('enable_volumetric_fog', True)
    criar(unreal.VolumetricCloud, rotulo='Nuvens')
    criar(unreal.PlayerStart, (0, 0, 120), rotulo='Inicio_Jogador')

    predio = importar_predio()
    if predio:
        a = criar(unreal.StaticMeshActor, (3500, 0, 0), (0, 0, 0), 'Edificio_Cyberpunk')
        a.static_mesh_component.set_static_mesh(predio)
        _, _, altura_real = medidas_reais_cm('edificio_cyberpunk')
        _, extensao = a.get_actor_bounds(False)
        escala = altura_real / (extensao.z * 2)
        a.set_actor_scale3d(unreal.Vector(escala, escala, escala))
        origem, extensao = a.get_actor_bounds(False)
        a.set_actor_location(unreal.Vector(3500, 0, a.get_actor_location().z - (origem.z - extensao.z)), False, False)
        relatorio['predio'] = {'malha': predio.get_path_name(), 'escala': round(escala, 3),
                               'altura_cm': round(extensao.z * 2), 'largura_cm': round(extensao.x * 2)}

    mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    classe_modo = biblioteca.load_blueprint_class(MODO)
    if classe_modo:
        mundo.get_world_settings().set_editor_property('default_game_mode', classe_modo)
        relatorio['modo'] = MODO

    if not unreal.EditorLoadingAndSavingUtils.save_map(mundo, MAPA):
        raise RuntimeError('save_map falhou: ' + MAPA)
    relatorio['mapa'] = MAPA
    relatorio['atores'] = len(atores.get_all_level_actors())
    print('RELATORIO_MAPA ' + json.dumps(relatorio, ensure_ascii=False))


main()
