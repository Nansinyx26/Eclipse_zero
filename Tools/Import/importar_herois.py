"""Fase 6 · Importa os heróis e as armas do Eclipse Zero web e cria as definições de herói.

Roda DENTRO do Unreal Editor (API `unreal`), pelo cliente de execução remota:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/importar_herois.py

Fonte: clone do projeto original (só leitura) em C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin
(commit 10dbf91). Os GLB são importados pelo Interchange (glTF), sem mover nem alterar o original.
Os dados dos heróis vêm de js/data/characters.js e as armas de js/data/weapons.js desse commit.
O script é idempotente: rodar de novo reimporta por cima e atualiza os assets existentes.
"""
import json
import os

import unreal

ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin'
RAIZ = '/Game/EclipseZero'

# js/data/characters.js (CHARACTER_DEFS) + modelo GLB de cada herói (assets/modelos/)
HEROIS = [
    dict(id='kael', pasta='Kael', glb='assets/modelos/kael_meshy.glb', name='Kael Veyron', title='Unidade Zero',
         color='#2F8CFF', role='Lutador versátil corpo a corpo e mobilidade',
         lore='Kael é a Unidade Zero, uma arma criada para substituir a humanidade. Agora luta para descobrir quem realmente é e qual o seu propósito.',
         hp=100, energy=100, speed=235, radius=14,
         abilities=['kael_espada', 'kael_teleporte', 'kael_explosao', 'kael_furia'],
         armors=['kael_padrao', 'kael_tatico', 'kael_reforcada', 'kael_sombria'],
         weapons=['tempestade_nula', 'granada_plasma'], unlock=('always', 0)),
    dict(id='lyra', pasta='Lyra', glb='assets/modelos/lyra.glb', name='Lyra Kaede', title='Sobrevivente',
         color='#A64DFF', role='Atiradora à distância e dano crítico',
         lore='Lyra perdeu sua família no colapso. Hoje usa seu conhecimento de sobrevivência e seu arco de energia para proteger os que restaram.',
         hp=85, energy=110, speed=245, radius=13,
         abilities=['lyra_tiro', 'lyra_armadilha', 'lyra_flecha', 'lyra_foco'],
         armors=['lyra_padrao', 'lyra_leve', 'lyra_camuflagem', 'lyra_assalto'],
         weapons=['arco_foton'], unlock=('chapter_complete', 1)),
    dict(id='drakos', pasta='Drakos', glb='assets/modelos/drakos.glb', name='Drakos', title='Tanque',
         color='#FF2E3D', role='Tanque e controle de multidão',
         lore='Ex-soldado da Legião de Ferro. Agora luta ao lado de Kael, usando sua força bruta e sua armadura de combate para abrir caminho.',
         hp=150, energy=90, speed=205, radius=17,
         abilities=['drakos_golpe', 'drakos_escudo', 'drakos_investida', 'drakos_zona'],
         armors=['drakos_padrao', 'drakos_pesada', 'drakos_fogo', 'drakos_cerimonial'],
         weapons=['lanca_plasma', 'canhao_pulso'], unlock=('chapter_complete', 2)),
    dict(id='sera', pasta='Sera', glb='assets/modelos/sera.glb', name='Sera Vyne', title='Suporte / Controle',
         color='#19E6D2', role='Suporte, cura e controle',
         lore='Cientista e especialista em IA. Usa tecnologia avançada para controlar o campo de batalha e apoiar o time com suas habilidades únicas.',
         hp=90, energy=130, speed=230, radius=13,
         abilities=['sera_drone', 'sera_campo', 'sera_hack', 'sera_cura'],
         armors=['sera_padrao', 'sera_cientifica', 'sera_operacional', 'sera_elite'],
         weapons=['orbe_controle', 'drone_s01'], unlock=('chapter_complete', 3)),
    dict(id='orion', pasta='Orion', glb='assets/modelos/orion.glb', name='Orion', title='Assassino',
         color='#FF8A1F', role='Assassino, furtividade e dano explosivo',
         lore='Ex-agente clandestino. Move-se como uma sombra e usa velocidade e precisão para eliminar alvos com extrema eficiência.',
         hp=80, energy=100, speed=265, radius=13,
         abilities=['orion_furtividade', 'orion_duplo', 'orion_lamina', 'orion_furia'],
         armors=['orion_padrao', 'orion_tatico', 'orion_urbana', 'orion_ancestral'],
         weapons=['laminas_duplas', 'modulo_stealth'], unlock=('always', 0)),
]

# js/data/weapons.js (WEAPON_DEFS com glb). A Granada de Plasma não tem GLB no original.
ARMAS = [
    ('Kael', 'tempestade_nula', 'assets/armas/eclipse/kael_espada_oficial.glb'),
    ('Lyra', 'arco_foton', 'assets/armas/eclipse/lyra_arco.glb'),
    ('Drakos', 'lanca_plasma', 'assets/armas/eclipse/drakos_machado.glb'),
    ('Drakos', 'canhao_pulso', 'assets/armas/eclipse/drakos_martelo.glb'),
    ('Sera', 'orbe_controle', 'assets/armas/eclipse/sera_bastao.glb'),
    ('Sera', 'drone_s01', 'assets/armas/eclipse/sera_drone.glb'),
    ('Orion', 'laminas_duplas', 'assets/armas/eclipse/orion_laminas_v2.glb'),
    ('Orion', 'modulo_stealth', 'assets/armas/eclipse/orion_secundaria.glb'),
]

ferramentas = unreal.AssetToolsHelpers.get_asset_tools()
biblioteca = unreal.EditorAssetLibrary


def cor_linear(hexa):
    def canal(v):
        c = int(v, 16) / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    h = hexa.lstrip('#')
    return unreal.LinearColor(canal(h[0:2]), canal(h[2:4]), canal(h[4:6]), 1.0)


def importar(glb_rel, destino):
    arquivo = os.path.join(ORIGEM, glb_rel).replace('\\', '/')
    if not os.path.isfile(arquivo) or os.path.getsize(arquivo) < 4096:
        raise RuntimeError('GLB ausente ou ponteiro LFS: ' + arquivo)
    tarefa = unreal.AssetImportTask()
    tarefa.set_editor_property('filename', arquivo)
    tarefa.set_editor_property('destination_path', destino)
    tarefa.set_editor_property('automated', True)
    tarefa.set_editor_property('replace_existing', True)
    tarefa.set_editor_property('save', True)
    ferramentas.import_asset_tasks([tarefa])
    caminhos = list(tarefa.get_editor_property('imported_object_paths') or [])
    malhas = [p for p in caminhos if isinstance(biblioteca.load_asset(p), unreal.StaticMesh)]
    if not malhas:
        raise RuntimeError('Importação sem StaticMesh: %s -> %s' % (glb_rel, caminhos))
    return malhas[0], caminhos


def obter_ou_criar(nome, pasta, classe, fabrica):
    caminho = '%s/%s' % (pasta, nome)
    if biblioteca.does_asset_exist(caminho):
        return biblioteca.load_asset(caminho)
    return ferramentas.create_asset(nome, pasta, classe, fabrica)


def criar_definicao(h, malha):
    fabrica = unreal.DataAssetFactory()
    fabrica.set_editor_property('data_asset_class', unreal.EZHeroDefinition)
    da = obter_ou_criar('DA_Hero_%s' % h['pasta'], RAIZ + '/Data/Heroes', unreal.EZHeroDefinition, fabrica)
    da.set_editor_property('hero_id', h['id'])
    da.set_editor_property('display_name', h['name'])
    da.set_editor_property('title', h['title'])
    da.set_editor_property('role', h['role'])
    da.set_editor_property('lore', h['lore'])
    da.set_editor_property('theme_color', cor_linear(h['color']))
    da.set_editor_property('max_health', float(h['hp']))
    da.set_editor_property('max_energy', float(h['energy']))
    da.set_editor_property('web_move_speed', float(h['speed']))
    da.set_editor_property('web_body_radius', float(h['radius']))
    da.set_editor_property('ability_ids', h['abilities'])
    da.set_editor_property('armor_ids', h['armors'])
    da.set_editor_property('weapon_ids', h['weapons'])
    da.set_editor_property('unlock_type', h['unlock'][0])
    da.set_editor_property('unlock_value', h['unlock'][1])
    da.set_editor_property('unrigged_mesh', biblioteca.load_asset(malha))
    # Os GLB do Meshy olham para +Z do glTF; o Interchange converte (x, y, z) -> (x, z, y), então o
    # modelo chega olhando para +Y. A frente do personagem é +X: giro de -90° no yaw.
    da.set_editor_property('unrigged_mesh_transform', GIRO_MALHA)
    biblioteca.save_loaded_asset(da, only_if_is_dirty=False)
    return da


GIRO_MALHA = unreal.Transform(location=[0.0, 0.0, 0.0], rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0),
                              scale=[1.0, 1.0, 1.0])


def criar_blueprint(nome, pasta, pai):
    fabrica = unreal.BlueprintFactory()
    fabrica.set_editor_property('parent_class', pai)
    bp = obter_ou_criar(nome, pasta, unreal.Blueprint, fabrica)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    return bp


def main():
    relatorio = {'herois': {}, 'armas': {}, 'erros': []}
    definicoes = {}
    for h in HEROIS:
        try:
            malha, caminhos = importar(h['glb'], '%s/Characters/Heroes/%s/Mesh' % (RAIZ, h['pasta']))
            definicoes[h['id']] = criar_definicao(h, malha)
            relatorio['herois'][h['id']] = {'malha': malha, 'assets': len(caminhos)}
        except Exception as e:  # segue com os outros e registra
            relatorio['erros'].append('%s: %s' % (h['id'], e))

    for pasta, arma_id, glb in ARMAS:
        try:
            malha, caminhos = importar(glb, '%s/Weapons/%s' % (RAIZ, pasta))
            relatorio['armas'][arma_id] = {'malha': malha, 'assets': len(caminhos)}
        except Exception as e:
            relatorio['erros'].append('%s: %s' % (arma_id, e))

    if 'kael' in definicoes:
        # Valores no objeto padrão (CDO) e DEPOIS compilar: o BlueprintGeneratedClass só copia para as
        # instâncias as propriedades que diferiam do pai C++ na hora da compilação (BUGS_E_SOLUCOES.md)
        bp_kael = criar_blueprint('BP_Hero_Kael', RAIZ + '/Characters/Heroes/Kael', unreal.EZHeroCharacter)
        classe_kael = biblioteca.load_blueprint_class(bp_kael.get_path_name())
        unreal.get_default_object(classe_kael).set_editor_property('hero_definition', definicoes['kael'])
        unreal.BlueprintEditorLibrary.compile_blueprint(bp_kael)
        biblioteca.save_loaded_asset(bp_kael, only_if_is_dirty=False)

        bp_modo = criar_blueprint('BP_EZGameMode', RAIZ + '/Blueprints/Core', unreal.EZGameMode)
        classe_modo = biblioteca.load_blueprint_class(bp_modo.get_path_name())
        unreal.get_default_object(classe_modo).set_editor_property('default_pawn_class', classe_kael)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp_modo)
        biblioteca.save_loaded_asset(bp_modo, only_if_is_dirty=False)
        relatorio['blueprints'] = [bp_kael.get_path_name(), bp_modo.get_path_name()]

    print('RELATORIO_IMPORTACAO ' + json.dumps(relatorio, ensure_ascii=False))


main()
