"""Auditoria do Kael em jogo (PIE rodando): de onde vem cada recurso visível.
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/auditar_kael.py
Imprime AUDITORIA {json}: Blueprint, ficha, malha do corpo, esqueleto, modo de animação, rosto MetaHuman, grooms (e se
renderizam strands ou cards), materiais (e se são translúcidos), arma, câmera, pós-processo e quadros por segundo.
"""
import json

import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
h = unreal.GameplayStatics.get_player_pawn(w, 0)
pc = unreal.GameplayStatics.get_player_controller(w, 0)
r = {'mapa': w.get_name(), 'heroi_classe': h.get_class().get_path_name()}
d = h.get_hero_definition()
r['ficha'] = d.get_path_name() if d else None


def mats(c):
    out = []
    for m in c.get_materials():
        if not m:
            continue
        base = m.get_base_material() if hasattr(m, 'get_base_material') else m
        modo = str(base.get_editor_property('blend_mode')) if base else '?'
        out.append('%s [%s, %s]' % (m.get_name(), base.get_name() if base else '?', modo.split('.')[-1].replace('>', '')))
    return out


m = h.get_editor_property('mesh')
sk = m.get_skeletal_mesh_asset()
r['corpo'] = {'malha': sk.get_path_name() if sk else None, 'esqueleto': sk.skeleton.get_path_name() if sk else None,
              'modo_anim': str(m.get_editor_property('animation_mode')), 'classe_anim': str(m.get_editor_property('anim_class')),
              'anim_atual': h.get_current_anim_name(), 'materiais': mats(m), 'osso_escondido_head': m.is_bone_hidden_by_name('head')}
mh = h.get_meta_human_actor()
if mh:
    r['metahuman'] = {'blueprint': mh.get_class().get_path_name()}
    for c in mh.get_components_by_class(unreal.SkeletalMeshComponent):
        a = c.get_skeletal_mesh_asset()
        r['metahuman'][c.get_name()] = {'malha': a.get_path_name() if a else None, 'visivel': c.is_visible(),
                                        'anim': str(c.get_editor_property('anim_class')), 'materiais': mats(c)[:6]}
    gs = {}
    for g in mh.get_components_by_class(unreal.GroomComponent):
        ga = g.get_editor_property('groom_asset')
        gs[g.get_name()] = {'groom': ga.get_path_name() if ga else None, 'visivel': g.is_visible()}
    r['metahuman']['grooms'] = gs
arma = h.get_editor_property('weapon_visual')
sm = arma.get_editor_property('static_mesh')
r['arma'] = {'malha': sm.get_path_name() if sm else None, 'osso': str(arma.get_attach_socket_name()), 'materiais': mats(arma)}
r['camera'] = {'modo': str(h.get_camera_mode()), 'fov': pc.player_camera_manager.get_fov_angle(),
               'rot': str(pc.player_camera_manager.get_camera_rotation())}
cv = unreal.SystemLibrary.get_console_variable_int_value
cf = unreal.SystemLibrary.get_console_variable_float_value
r['render'] = {'aa_metodo(0 nenhum,1 FXAA,2 TAA,3 MSAA,4 TSR)': cv('r.AntiAliasingMethod'),
               'motion_blur_qualidade': cv('r.MotionBlurQuality'), 'motion_blur_padrao': cv('r.DefaultFeature.MotionBlur'),
               'exposicao_auto': cv('r.DefaultFeature.AutoExposure'), 'tsr_porcento': cf('r.ScreenPercentage'),
               'hair_strands': cv('r.HairStrands.Enable'), 'fps': round(1.0 / max(unreal.GameplayStatics.get_world_delta_seconds(w), 1e-4), 1)}
ppv = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PostProcessVolume)]
r['volumes_pos'] = len(ppv)
print('AUDITORIA ' + json.dumps(r, ensure_ascii=False, indent=1))
