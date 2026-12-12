"""Importa o LOBO SOMBRA NEON do jogo original e cria BP_Enemy_LoboNeon (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/importar_lobo_neon.py
Fonte: assets/Creatures/Enemies/lobo_sombra_neon/lobo_sombra_neon.glb (malha do Meshy com retopologia, rig e 15
animações feitos pelo original: idle, andar, trotar, correr, atacar, saltar, dano, atordoado, morte, sentar, dormir,
comer, brincar, carinho, uivar; LODs corpo_LOD1..3). Mesmo caminho do lobo de raiz (importar_dados_combate.py):
BP filho de AEZEnemyCharacter com enemy_id 'lobo_neon' (linha da DT_Enemies: variante do original, matilha +
teletransporte). Usado nos acampamentos do Cofre Ômega (construir_metropole.py). Imprime LOBO_NEON {json}."""
import json

import unreal

ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin'
DIR = '/Game/EclipseZero/Characters/Enemies/LoboNeon'
EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
NOMES = ['idle', 'andar', 'trotar', 'correr', 'atacar', 'saltar', 'dano', 'atordoado', 'morte', 'sentar', 'dormir',
         'comer', 'brincar', 'carinho', 'uivar']
r = {'erros': []}

t = unreal.AssetImportTask()
t.set_editor_property('filename', ORIGEM + '/assets/Creatures/Enemies/lobo_sombra_neon/lobo_sombra_neon.glb')
t.set_editor_property('destination_path', DIR)
t.set_editor_property('automated', True)
t.set_editor_property('replace_existing', True)
t.set_editor_property('save', True)
AT.import_asset_tasks([t])
malha, anims = None, {}
for p in EAL.list_assets(DIR, recursive=True):
    obj = EAL.load_asset(p)
    if isinstance(obj, unreal.SkeletalMesh):
        if malha is None or ('_lod' in malha.get_name().lower() and '_lod' not in obj.get_name().lower()):
            malha = obj
    elif isinstance(obj, unreal.AnimSequence):
        n = obj.get_name().lower()
        for chave in sorted(NOMES, key=len, reverse=True):
            if n.endswith(chave) and chave not in anims:
                anims[chave] = obj
                break
if not malha:
    r['erros'].append('GLB importou sem SkeletalMesh')
else:
    caminho = DIR + '/BP_Enemy_LoboNeon'
    if EAL.does_asset_exist(caminho):
        bp = EAL.load_asset(caminho)
    else:
        fab = unreal.BlueprintFactory()
        fab.set_editor_property('parent_class', unreal.EZEnemyCharacter)
        bp = AT.create_asset('BP_Enemy_LoboNeon', DIR, unreal.Blueprint, fab)
    classe = EAL.load_blueprint_class(bp.get_path_name())
    cdo = unreal.get_default_object(classe)
    cdo.set_editor_property('enemy_id', 'lobo_neon')
    cdo.set_editor_property('animations', {unreal.Name(k): v for k, v in anims.items()})
    lim = malha.get_bounds()
    raio = max(28.0, min(45.0, lim.box_extent.x))
    meia = max(raio, lim.box_extent.z)
    cdo.capsule_component.set_capsule_size(raio, meia, False)
    pe = lim.origin.z - lim.box_extent.z
    m = cdo.get_editor_property('mesh')
    m.set_editor_property('skeletal_mesh_asset', malha)
    m.set_editor_property('relative_location', unreal.Vector(0.0, 0.0, -meia - pe))
    m.set_editor_property('relative_rotation', unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    EAL.save_loaded_asset(bp, False)
    r.update({'bp': bp.get_path_name(), 'malha': malha.get_path_name(), 'animacoes': sorted(anims),
              'raio_cm': round(raio), 'altura_cm': round(lim.box_extent.z * 2), 'comprimento_cm': round(lim.box_extent.y * 2)})
print('LOBO_NEON ' + json.dumps(r, ensure_ascii=False))
