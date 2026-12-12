"""Liga (ou desliga) o MetaHuman, a voz e o lip sync num NPC do mapa do jogo (editor, PIE parado; L_Eclipse_Mundo):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/npc_metahuman_ligar.py <npc_id> <Blueprint MetaHuman>
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/npc_metahuman_ligar.py <npc_id> desligar
Campos de AEZNpcCharacter (Etapa 2, DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md §7):
  meta_human_blueprint  = o Blueprint montado (mh_montar.py)        meta_human_locomotion = BS_Idle_Walk_Run_MH
  voice_folder          = /Game/EclipseZero/Audio/VO/NPCs/<id>      face_anim_folder      = /Game/EclipseZero/Animations/NPCs/<id>/Fala
  face_speech_anim_class = ABP_MH_LiveLink (rosto com DefaultSlot; o pescoço segue o corpo)
'desligar' esvazia os cinco: o NPC volta ao corpo do Meshy (que nunca é apagado, só escondido em jogo).
Marca o ator como modificado (modify) antes de mudar, senão o save do World Partition pula (BUGS_E_SOLUCOES).
Salva SÓ o pacote deste ator (outras sessões podem ter pacotes sujos abertos no editor).
Imprime NPC_MH {json}."""
import json
import sys

import unreal

npc_id, alvo = sys.argv[1], sys.argv[2]
EAL = unreal.EditorAssetLibrary
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
r = {'npc': npc_id, 'mapa': w.get_name()}
if w.get_name() != 'L_Eclipse_Mundo':
    r['erro'] = 'abra o L_Eclipse_Mundo (o mapa do jogo) antes'
else:
    # carrega no editor (World Partition) os atores EZNpcCharacter e acha o deste npc_id
    descs = [d for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
             if d.get_editor_property('native_class') and d.get_editor_property('native_class').get_name() == 'EZNpcCharacter']
    unreal.WorldPartitionBlueprintLibrary.load_actors([d.get_editor_property('guid') for d in descs])
    atores = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
              if isinstance(a, unreal.EZNpcCharacter) and str(a.get_editor_property('npc_id')) == npc_id]
    r['achados'] = [a.get_actor_label() for a in atores]
    if len(atores) != 1:
        r['erro'] = 'esperava 1 ator com este npc_id'
    else:
        a = atores[0]
        a.modify()
        if alvo == 'desligar':
            a.set_editor_property('meta_human_blueprint', None)
            a.set_editor_property('meta_human_locomotion', None)
            a.set_editor_property('voice_folder', '')
            a.set_editor_property('face_anim_folder', '')
            a.set_editor_property('face_speech_anim_class', None)
        else:
            cls = EAL.load_blueprint_class(alvo)
            if not cls:
                r['erro'] = 'Blueprint não encontrado: ' + alvo
            else:
                a.set_editor_property('meta_human_blueprint', cls)
                a.set_editor_property('meta_human_locomotion',
                                      EAL.load_asset('/Game/EclipseZero/Characters/MetaHumans/Animation/BS_Idle_Walk_Run_MH'))
                a.set_editor_property('voice_folder', '/Game/EclipseZero/Audio/VO/NPCs/' + npc_id)
                a.set_editor_property('face_anim_folder', '/Game/EclipseZero/Animations/NPCs/%s/Fala' % npc_id)
                a.set_editor_property('face_speech_anim_class',
                                      EAL.load_blueprint_class('/Game/EclipseZero/Characters/MetaHumans/Common/Animation/ABP_MH_LiveLink'))
        if 'erro' not in r:
            pacote = a.get_package() if hasattr(a, 'get_package') else a.get_outermost()
            r['pacote'] = pacote.get_name()
            r['salvo'] = bool(unreal.EditorLoadingAndSavingUtils.save_packages([pacote], True))
            mh = a.get_editor_property('meta_human_blueprint')
            r.update({'ator': a.get_actor_label(), 'metahuman': str(mh.get_name()) if mh else None,
                      'voz': a.get_editor_property('voice_folder')})
print('NPC_MH ' + json.dumps(r, ensure_ascii=False))
