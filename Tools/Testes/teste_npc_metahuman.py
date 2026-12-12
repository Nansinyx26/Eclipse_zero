"""Teste do NPC com MetaHuman, voz dublada e lip sync (Etapa 2: Docs/sistemas/DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md §7).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/teste_npc_metahuman.py <etapa> <npc_id> [arg]
Etapas:
  codigos <id>              (editor ou PIE) código de cada fala (saudações, respostas, rumores) e se o som e a
                            animação do rosto existem; mostra as falas sem dublagem no original
  estado <id>               (PIE) MetaHuman montado? corpo, locomoção, AnimBP do rosto, escondido, falando
  falar <id> ola|tema N|rumor N   (PIE) toca a fala direto no NPC (sem abrir o diálogo)
  parar <id>                (PIE) para a fala
  mh <id> on|off            (PIE) mostra/esconde o MetaHuman e para/volta o tick dele (comparação de custo A/B)
Imprime NPC_MH_TESTE {json}.
"""
import json
import sys

import unreal

etapa = sys.argv[1] if len(sys.argv) > 1 else 'estado'
npc_id = sys.argv[2] if len(sys.argv) > 2 else 'aur_bento'
arg = sys.argv[3:]
EAL = unreal.EditorAssetLibrary
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
pie = ues.get_game_world()
r = {'etapa': etapa, 'npc': npc_id, 'pie': bool(pie)}


def achar_npc():
    if pie:
        lista = unreal.GameplayStatics.get_all_actors_of_class(pie, unreal.EZNpcCharacter)
    else:
        lista = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
                 if isinstance(a, unreal.EZNpcCharacter)]
    achados = [a for a in lista if str(a.get_editor_property('npc_id')) == npc_id]
    return achados[0] if achados else None


def falas(npc):
    out = [('ola %d' % i, str(t)) for i, t in enumerate(npc.get_editor_property('greetings'))]
    out += [('tema %d' % i, str(t.get_editor_property('answer'))) for i, t in enumerate(npc.get_editor_property('topics'))]
    out += [('rumor %d' % i, str(t)) for i, t in enumerate(npc.get_editor_property('rumors'))]
    return out


def parte(mh, nome):
    for c in mh.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_name() == nome:
            return c
    return None


npc = achar_npc()
if not npc:
    r['erro'] = 'NPC não encontrado (no editor, carregue o ator do World Partition; no PIE, chegue perto da região)'
elif etapa == 'codigos':
    voz = npc.get_editor_property('voice_folder') or '/Game/EclipseZero/Audio/VO/NPCs/' + npc_id
    rosto = npc.get_editor_property('face_anim_folder') or '/Game/EclipseZero/Animations/NPCs/%s/Fala' % npc_id
    lista = []
    for rot, texto in falas(npc):
        cod = unreal.EZNpcCharacter.voice_code(texto)
        lista.append({'fala': rot, 'codigo': cod, 'texto': texto[:50],
                      'som': EAL.does_asset_exist('%s/SW_%s_%s' % (voz, npc_id, cod)),
                      'rosto': EAL.does_asset_exist('%s/A_%s_fala_%s' % (rosto, npc_id, cod))})
    r['falas'] = lista
    r['com_som'] = sum(1 for f in lista if f['som'])
    r['com_rosto'] = sum(1 for f in lista if f['rosto'])
elif not pie:
    r['erro'] = 'esta etapa precisa do PIE'
else:
    mh = npc.get_meta_human_actor()
    if etapa == 'falar':
        tipo = arg[0] if arg else 'ola'
        n = int(arg[1]) if len(arg) > 1 else 0
        textos = dict(falas(npc))
        texto = textos.get('%s %d' % (tipo, n))
        r['texto'] = (texto or '')[:60]
        r['codigo'] = unreal.EZNpcCharacter.voice_code(texto) if texto else None
        r['tocou'] = bool(npc.speak_line(texto)) if texto else False
    elif etapa == 'parar':
        npc.stop_speaking()
    elif etapa == 'mh' and mh:
        ligado = (arg[0] if arg else 'on') == 'on'
        mh.set_actor_hidden_in_game(not ligado)
        for c in mh.get_components_by_class(unreal.ActorComponent):
            c.set_component_tick_enabled(ligado)
        r['mh_ligado'] = ligado
    # estado (sempre)
    corpo = npc.get_anim_mesh()
    r.update({
        'ator': npc.get_actor_label(), 'atividade': str(npc.get_current_activity()),
        'escondido': bool(npc.get_editor_property('hidden')), 'anim': npc.get_current_anim_name(),
        'usa_esqueleto': bool(npc.uses_skeleton()), 'falando': bool(npc.is_speaking()),
        'local': [round(v) for v in (npc.get_actor_location().x, npc.get_actor_location().y, npc.get_actor_location().z)],
        'metahuman': mh.get_class().get_name() if mh else None,
        'corpo_anima': corpo.get_name() + ' / ' + str(corpo.get_editor_property('animation_mode')) if corpo else None,
    })
    if mh:
        rosto = parte(mh, 'Face')
        r['mh_escondido'] = bool(mh.get_editor_property('hidden'))
        r['partes'] = sorted(c.get_name() for c in mh.get_components_by_class(unreal.SkeletalMeshComponent))
        r['grooms'] = len(mh.get_components_by_class(unreal.GroomComponent))
        if rosto:
            inst = rosto.get_anim_instance()
            r['rosto'] = {'modo': str(rosto.get_editor_property('animation_mode')),
                          'animbp': inst.get_class().get_name() if inst else None,
                          'montagem': bool(inst.is_any_montage_playing()) if inst and hasattr(inst, 'is_any_montage_playing') else None,
                          'cabeca_rosto_z': round(rosto.get_socket_location('head').z, 1),
                          'cabeca_corpo_z': round(corpo.get_socket_location('head').z, 1) if corpo else None}
print('NPC_MH_TESTE ' + json.dumps(r, ensure_ascii=False))
