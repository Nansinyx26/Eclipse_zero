"""Importa o Kael vestido (Data/Rigged/kael_armadura_rig.glb, de Tools/Blender/vestir_armadura.py) no MESMO esqueleto
do kael_rig (as animações redirecionadas continuam valendo) e, com 'ligar', troca a malha da ficha DA_Hero_Kael_MH:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/importar_armadura_kael.py [ligar|voltar]
'voltar' devolve a malha original (kael_rig). Backup da ficha em Saved/bak_clima/armadura/ antes de mudar.
Imprime ARMADURA_KAEL {json}."""
import json
import os
import shutil
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
GLB = RAIZ + 'Data/Rigged/kael_armadura_rig.glb'
DEST = '/Game/EclipseZero/Characters/Heroes/Kael/Armadura'
ORIGINAL = '/Game/EclipseZero/Characters/Heroes/Kael/Rig/kael_rig/SkeletalMeshes/kael_rig'
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH'
EAL = unreal.EditorAssetLibrary
r = {'erros': []}
acao = sys.argv[1] if len(sys.argv) > 1 else ''


def backup(caminho):
    a = RAIZ + 'Content/' + caminho[len('/Game/'):] + '.uasset'
    d = RAIZ + 'Saved/bak_clima/armadura/' + os.path.basename(a)
    if os.path.exists(a) and not os.path.exists(d):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(a, d)


def achar_malha():
    for p in EAL.list_assets(DEST, recursive=True):
        a = EAL.find_asset_data(p)
        if str(a.asset_class_path.asset_name) == 'SkeletalMesh':
            return a.get_asset()
    return None


if acao != 'voltar':
    orig = EAL.load_asset(ORIGINAL)
    skel = orig.get_editor_property('skeleton')
    pipe = unreal.InterchangeGenericAssetsPipeline()
    sk = pipe.get_editor_property('common_skeletal_meshes_and_animations_properties')
    sk.set_editor_property('skeleton', skel)          # subobjeto: alterar direto (a propriedade é só leitura)
    anim = pipe.get_editor_property('animation_pipeline')
    if anim:
        anim.set_editor_property('import_animations', False)
    params = unreal.ImportAssetParameters()
    params.set_editor_property('is_automated', True)
    params.set_editor_property('replace_existing', True)
    params.set_editor_property('override_pipelines', [unreal.SoftObjectPath(pipe.get_path_name())])
    fonte = unreal.InterchangeManager.create_source_data(GLB)
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    ok = mgr.import_asset(DEST, fonte, params)
    r['importou'] = bool(ok)
    m = achar_malha()
    if m:
        r['malha'] = m.get_path_name()
        r['esqueleto'] = m.get_editor_property('skeleton').get_path_name()
        r['mesmo_esqueleto'] = r['esqueleto'] == skel.get_path_name()
        r['materiais'] = [str(x.material_slot_name) for x in m.materials]
        if m.get_editor_property('physics_asset') is None and orig.get_editor_property('physics_asset'):
            m.set_editor_property('physics_asset', orig.get_editor_property('physics_asset'))
        EAL.save_loaded_asset(m, False)
    else:
        r['erros'].append('malha não apareceu em ' + DEST)

if acao in ('ligar', 'voltar'):
    backup(FICHA)
    da = EAL.load_asset(FICHA)
    nova = EAL.load_asset(ORIGINAL) if acao == 'voltar' else achar_malha()
    if nova:
        da.set_editor_property('skeletal_mesh', nova)
        EAL.save_loaded_asset(da, False)
        r['ficha'] = nova.get_path_name()
print('ARMADURA_KAEL ' + json.dumps(r, ensure_ascii=False))
