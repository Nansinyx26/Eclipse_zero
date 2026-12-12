"""Pior caso dos PODERES para medir custo (PIE): dispara Corte, Lâmina e Explosão em rodízio a cada 0,35 s de jogo,
zerando a recarga e enchendo a energia (bem acima do que o jogador consegue: a Lâmina tem 9 s de recarga).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/custo_poderes.py iniciar [1,2,3]|parar   (lista = quais poderes)
Medir com o CsvProfiler (Tools/Testes/custo_poderes.sh). Imprime CUSTO_PODERES {json}."""
import builtins
import json
import sys

import unreal

acao = sys.argv[1] if len(sys.argv) > 1 else 'iniciar'
r = {'acao': acao}
velho = getattr(builtins, '_ez_custo_poderes', None)
if velho is not None:
    unreal.unregister_slate_post_tick_callback(velho['h'])
    for a in velho.get('malhas', []) + velho.get('luzes_anim', []):
        a.destroy_actor()
    r['disparos'] = velho['n']
    builtins._ez_custo_poderes = None
if acao == 'iniciar':
    w0 = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    h0 = unreal.GameplayStatics.get_player_pawn(w0, 0)
    pc0 = unreal.GameplayStatics.get_player_controller(w0, 0)
    # o herói fica preso no ponto e na direção do início (os golpes têm avanço próprio e a câmera mudaria de área,
    # gerando grama nova: a medida virava a da grama, não a dos efeitos)
    # itens: 1-4 = poder; 'nome' = só o nome do golpe na HUD; 'som' = só o som; outro nome (storm, volt, plasma,
    # light1) = só o golpe da espada, sem as ondas/efeitos do poder
    lista = [int(x) - 1 if x.isdigit() else x for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [0, 1, 2]
    intervalo = float(sys.argv[3]) if len(sys.argv) > 3 else 0.35
    st = {'h': None, 'n': 0, 't': 0.0, 'lista': lista, 'dt': intervalo, 'pos': h0.get_actor_location(), 'rot': h0.get_actor_rotation(), 'cam': pc0.get_control_rotation()}

    def tique(_dt):
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if not w:
            unreal.unregister_slate_post_tick_callback(st['h'])
            builtins._ez_custo_poderes = None
            return
        agora = unreal.GameplayStatics.get_time_seconds(w)
        if agora - st['t'] < st['dt']:
            h = unreal.GameplayStatics.get_player_pawn(w, 0)
            h.set_actor_location(st['pos'], False, True)
            # luzes animadas a cada quadro (como as dos AEZArcaneFx: intensidade cai e o efeito cresce)
            k = 1.0 - min(1.0, (agora - st['t']) / 0.6)
            for a in st.get('luzes_anim', []):
                a.point_light_component.set_intensity(30.0 * k)
                a.add_actor_world_offset(unreal.Vector(0, 0, 1), False, True)
            return
        st['t'] = agora
        h = unreal.GameplayStatics.get_player_pawn(w, 0)
        h.set_actor_location(st['pos'], False, True)
        h.set_actor_rotation(st['rot'], True)
        unreal.GameplayStatics.get_player_controller(w, 0).set_control_rotation(st['cam'])
        ab = h.get_abilities()
        h.get_component_by_class(unreal.EZAttributeComponent).add_energy(100.0)
        ab.reset_cooldowns()
        item = st['lista'][st['n'] % len(st['lista'])]
        if item in ('malhas', 'malhas_onda'):
            # só nascer/morrer de 6 planos móveis (sem luz, sem material especial): testa o custo do vaivém de primitivas
            for a in st.get('malhas', []):
                a.destroy_actor()
            st['malhas'] = []
            p0 = h.get_actor_location()
            plano = unreal.load_asset('/Engine/BasicShapes/Plane')
            for k in range(6):
                tr = unreal.Transform(p0 + unreal.Vector(300 + k * 120, 0, 0), unreal.Rotator(0, 0, 0), unreal.Vector(2, 2, 1))
                a = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.StaticMeshActor, tr)
                unreal.GameplayStatics.finish_spawning_actor(a, tr)
                smc = a.static_mesh_component
                smc.set_mobility(unreal.ComponentMobility.MOVABLE)
                smc.set_static_mesh(plano)
                smc.set_cast_shadow(False)
                if item == 'malhas_onda':
                    mid = smc.create_dynamic_material_instance(0, unreal.load_asset('/Game/EclipseZero/VFX/Poderes/M_EZ_OndaArcana'))
                    mid.set_scalar_parameter_value('Vida', 1.0)
                st['malhas'].append(a)
        elif item == 'efeitos_py':
            # imitação dos AEZArcaneFx da Explosão em Python: círculo 10 m (runas do portal), anel 14 m, esfera 3 m (fresnel)
            for a in st.get('malhas', []):
                a.destroy_actor()
            st['malhas'] = []
            p0 = h.get_actor_location() - unreal.Vector(0, 0, 90)
            for malha, mat, esc, dz in [('/Engine/BasicShapes/Plane', '/Game/EclipseZero/VFX/Portais/M_EZ_PortalRunas', unreal.Vector(10.4, 10.4, 1), 6),
                                        ('/Engine/BasicShapes/Plane', '/Game/EclipseZero/VFX/Portais/M_EZ_AnelLuz', unreal.Vector(14, 14, 1), 8),
                                        ('/Engine/BasicShapes/Sphere', '/Game/EclipseZero/VFX/Poderes/M_EZ_EsferaArcana', unreal.Vector(3, 3, 3), 90)]:
                tr = unreal.Transform(p0 + unreal.Vector(0, 0, dz), unreal.Rotator(0, 0, 0), esc)
                a = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.StaticMeshActor, tr)
                unreal.GameplayStatics.finish_spawning_actor(a, tr)
                smc = a.static_mesh_component
                smc.set_mobility(unreal.ComponentMobility.MOVABLE)
                smc.set_static_mesh(unreal.load_asset(malha))
                smc.set_cast_shadow(False)
                smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                smc.create_dynamic_material_instance(0, unreal.load_asset(mat))
                st['malhas'].append(a)
        elif item == 'luzes_anim':
            for a in st.get('luzes_anim', []):
                a.destroy_actor()
            st['luzes_anim'] = []
            p0 = h.get_actor_location()
            for k in range(3):
                tr = unreal.Transform(p0 + unreal.Vector(0, k * 150, 0), unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1))
                a = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.PointLight, tr)
                unreal.GameplayStatics.finish_spawning_actor(a, tr)
                lc = a.point_light_component
                lc.set_mobility(unreal.ComponentMobility.MOVABLE)
                lc.set_cast_shadows(False)
                lc.set_intensity_units(unreal.LightUnits.CANDELAS)
                lc.set_attenuation_radius(1250.0)
                lc.set_intensity(30.0)
                st['luzes_anim'].append(a)
        elif item == 'luzes':
            # só nascer/morrer de 3 luzes pontuais sem sombra (como as das ondas)
            for a in st.get('malhas', []):
                a.destroy_actor()
            st['malhas'] = []
            p0 = h.get_actor_location()
            for k in range(3):
                tr = unreal.Transform(p0 + unreal.Vector(300 + k * 200, 0, 50), unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1))
                a = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.PointLight, tr)
                unreal.GameplayStatics.finish_spawning_actor(a, tr)
                lc = a.point_light_component
                lc.set_cast_shadows(False)
                lc.set_intensity(8.0)
                lc.set_attenuation_radius(400.0)
                st['malhas'].append(a)
        elif item == 'nome':
            unreal.GameplayStatics.get_player_controller(w, 0).show_attack_name(unreal.Text('Lâmina Dimensional'))
        elif item == 'som':
            unreal.GameplayStatics.play_sound_at_location(w, unreal.load_asset('/Game/EclipseZero/Audio/Poderes/SW_Poder_TempestadeLaminas'), h.get_actor_location())
        elif isinstance(item, str):
            cb = h.get_component_by_class(unreal.EZCombatComponent)
            if cb.is_attacking():
                cb.cancel_attack()
            cb.start_attack_by_id(unreal.Name(item))
        else:
            ab.try_activate(item)
        st['n'] += 1
    st['h'] = unreal.register_slate_post_tick_callback(tique)
    builtins._ez_custo_poderes = st
print('CUSTO_PODERES ' + json.dumps(r))
