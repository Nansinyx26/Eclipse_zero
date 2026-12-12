"""ÁREA DE COMPARAÇÃO dos prédios HD (refinamento AAA P3/P4) no L_Eclipse_Mundo (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Predios/area_comparacao.py montar <x_m> <y_m> <id> [<id> ...]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Predios/area_comparacao.py desfazer
Para cada estrutura, uma fileira (de oeste para leste): a malha ATUAL (reduzida, /Buildings/Estruturas/<id>/SM_<id>) e a
HD (/Buildings/Estruturas_HD/<id>/SM_<id>_HD), lado a lado, na MESMA escala dos atores do mundo que usam a reduzida
(maior escala encontrada). Fileiras separadas para o sul. Tudo com a tag EZ_TesteAAA_Predio e rótulo
TesteAAA_Predio_*; os prédios reais NÃO são tocados. Salva só os pacotes dos atores criados/removidos (World Partition:
um pacote por ator). Imprime AREA_PREDIO {json} com a posição de cada peça (para as fotos).
"""
import json
import sys

import unreal

TAG = 'EZ_TesteAAA_Predio'
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
a = sys.argv[1:]
acao = a[0] if a else 'montar'
r = {'acao': acao, 'pecas': {}, 'erros': []}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('AREA_PREDIO ' + json.dumps({'erros': ['PIE rodando: pare o Play antes']}))
    raise SystemExit


def meus():
    return [x for x in EAS.get_all_level_actors() if TAG in [str(t) for t in x.tags]]


def chao(x, y):
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 50000), unreal.Vector(x, y, -50000),
                                                  unreal.TraceTypeQuery.ECC_VISIBILITY, False, meus(),
                                                  unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return t[4].z if t and t[0] else None


def escala_no_mundo(sm):
    """Maior escala dos componentes do mundo que usam a malha reduzida (e quantos são)."""
    esc, n = 0.0, 0
    for x in EAS.get_all_level_actors():
        if TAG in [str(t) for t in x.tags]:
            continue
        for c in x.get_components_by_class(unreal.StaticMeshComponent):
            if c.static_mesh != sm:
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    if t:
                        esc, n = max(esc, t.scale3d.z), n + 1
            else:
                esc, n = max(esc, c.get_world_scale().z), n + 1
    return esc, n


def por(nome, sm, pos, esc):
    ator = EAS.spawn_actor_from_class(unreal.StaticMeshActor, pos, unreal.Rotator(0, 0, 0))
    ator.set_actor_label('TesteAAA_Predio_' + nome)
    ator.set_actor_scale3d(unreal.Vector(esc, esc, esc))
    ator.static_mesh_component.set_static_mesh(sm)
    ator.tags = [unreal.Name(TAG)]
    return ator


velhos = [x.get_package() for x in meus()]
for x in meus():
    EAS.destroy_actor(x)
if acao == 'desfazer':
    r['removidos'] = len(velhos)
else:
    X, Y = float(a[1]) * 100, float(a[2]) * 100
    for eid in a[3:]:
        red = unreal.load_asset('/Game/EclipseZero/Buildings/Estruturas/%s/SM_%s' % (eid, eid))
        hd = unreal.load_asset('/Game/EclipseZero/Buildings/Estruturas_HD/%s/SM_%s_HD' % (eid, eid))
        if not red or not hd:
            r['erros'].append('%s: falta %s' % (eid, 'reduzida' if not red else 'HD'))
            continue
        esc, n = escala_no_mundo(red)
        esc = esc or 5.0
        b = red.get_bounding_box()
        larg = max(b.max.x - b.min.x, b.max.y - b.min.y) * esc
        prof = (b.max.y - b.min.y) * esc
        meio = larg / 2 + 1000                                # 10 m de vão entre as duas
        pos = {}
        for nome, sm, dx in (('atual', red, -meio), ('HD', hd, meio)):
            z = chao(X + dx, Y)
            if z is None:
                z = chao(X, Y) or 0.0
            ator = por('%s_%s' % (eid, nome), sm, unreal.Vector(X + dx, Y, z), esc)
            pos[nome] = [round((X + dx) / 100, 1), round(Y / 100, 1), round(z / 100, 2)]
        r['pecas'][eid] = {'escala': round(esc, 2), 'usos_no_mundo': n, 'largura_m': round(larg / 100, 1),
                           'altura_m': round((b.max.z - b.min.z) * esc / 100, 1), 'pos_m': pos}
        Y -= prof + 4000                                     # próxima fileira 40 m ao sul
pacotes = velhos + [x.get_package() for x in meus()]
if pacotes:
    try:
        r['salvo'] = unreal.EditorLoadingAndSavingUtils.save_packages(pacotes, False)
    except Exception as ex:
        r['erros'].append('salvar: %s' % ex)
print('AREA_PREDIO ' + json.dumps(r, ensure_ascii=False))
