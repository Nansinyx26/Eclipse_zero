"""Veste peças de armadura no MetaHuman avulso do estúdio (roda no editor; teste antes de ir para o herói do jogo):
    editor (PIE parado): python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_armadura_estudio.py vestir <SkeletalMesh> ...
    PIE:                 python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_armadura_estudio.py seguir
'vestir': no ator 'Estudio_Avulso' de L_Estudio_Retrato (mh_foto_avulso.py colocar), apaga componentes 'EZ_Arm_*' antigos e
cria um SkeletalMeshComponent por peça, filho do 'Body', pelo SubobjectDataSubsystem (componente de instância registrado e
salvo no nível; o construtor Python não registra e o PIE não deixa criar). Salva o nível.
'seguir': no PIE, liga o leader pose das peças ao Body (para acompanharem as animações) e os limites do Body. Imprime EZ_ARM_ESTUDIO {json}.
"""
import json
import sys

import unreal

modo = sys.argv[1]
r = {'modo': modo}
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)


def ator(mundo):
    for a in unreal.GameplayStatics.get_all_actors_of_class(mundo, unreal.Actor):
        if a.get_actor_label() == 'Estudio_Avulso':
            return a
    return None


if modo == 'vestir':
    mundo = UES.get_editor_world()
    a = ator(mundo)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    SDL = unreal.SubobjectDataBlueprintFunctionLibrary
    handles = sds.k2_gather_subobject_data_for_instance(a)
    corpo_h = None
    velhos = []
    for h in handles:
        d = SDL.get_data(h)
        nome = str(SDL.get_variable_name(d))      # componentes do BP: nome da variável (o objeto é o modelo *_GEN_VARIABLE)
        o = SDL.get_object(d)
        if nome == 'Body':
            corpo_h = h
        # componentes de instância (as peças) não têm variável: qualquer malha com esqueleto além de Body/Face sai
        elif isinstance(o, unreal.SkeletalMeshComponent) and nome not in ('Face',):
            velhos.append(h)
    if velhos:
        sds.delete_subobjects(handles[0], velhos, None)
        r['apagados'] = len(velhos)
    r['pecas'] = []
    for caminho in sys.argv[2:]:
        sk = unreal.EditorAssetLibrary.load_asset(caminho)
        p = unreal.AddNewSubobjectParams(parent_handle=corpo_h, new_class=unreal.SkeletalMeshComponent, blueprint_context=None)
        novo, falha = sds.add_new_subobject(p)
        if not SDL.is_handle_valid(novo):
            r.setdefault('erros', []).append('%s: %s' % (sk.get_name(), falha))
            continue
        sds.rename_subobject(novo, unreal.Text('EZ_Arm_' + sk.get_name()))
        comp = SDL.get_object(SDL.get_data(novo))
        if hasattr(comp, 'set_skeletal_mesh_asset'):
            comp.set_skeletal_mesh_asset(sk)
        else:
            comp.set_skinned_asset_and_update(sk)
        comp.set_relative_transform(unreal.Transform(), False, False)
        if not len(sk.get_editor_property('mesh_clothing_assets')):   # limites do corpo (ver 'seguir')
            comp.set_editor_property('use_bounds_from_leader_pose_component', True)
            comp.set_editor_property('bounds_scale', 1.15)
        r['pecas'].append(comp.get_name())
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
elif modo == 'seguir':
    mundo = UES.get_game_world()
    a = ator(mundo)
    corpo = next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body')
    r['seguindo'] = []
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_name() not in ('Body', 'Face'):     # as peças (o nome dado no editor nem sempre pega)
            c.set_leader_pose_component(corpo)
            # limites do corpo (seguem a animação): com os próprios, presos na pose de referência, o Nanite cortava
            # metade da peça nos closes. O manto (tecido simulado) mantém os próprios.
            sk = c.get_skeletal_mesh_asset()
            if sk and not len(sk.get_editor_property('mesh_clothing_assets')):
                c.set_editor_property('use_bounds_from_leader_pose_component', True)
                c.set_editor_property('bounds_scale', 1.15)
            r['seguindo'].append(c.get_name())
print('EZ_ARM_ESTUDIO ' + json.dumps(r, ensure_ascii=False))
