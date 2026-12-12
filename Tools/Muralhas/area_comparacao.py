"""ÁREA DE COMPARAÇÃO das muralhas (refinamento AAA, prioridade 2) no L_Eclipse_Mundo (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Muralhas/area_comparacao.py montar [x_m y_m]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Muralhas/area_comparacao.py desfazer
Campo aberto ao norte de Aurora (padrão x = 200 m, y = −360 m; −Y = norte), lado de fora virado para −Y (norte):
  oeste  réplica da muralha ATUAL de Aurora: /Engine/BasicShapes/Cube 16 × 1,2 × 6,5 m com M_EZCor na cor lida do
         EZCityBlock aurora_bairro_base (a mesma das muralhas reais)
  leste  kit novo: reta + contraforte + reta + torre redonda + portão (folhas fechadas, grade levadiça meio erguida)
  tochas de teste (luz pontual quente, 120 cd, 15 m) iguais diante do portão e da réplica, para a foto noturna
Tudo com a tag EZ_TesteAAA_Muralha e rótulo TesteAAA_Muralha_*; as muralhas reais NÃO são tocadas. Salva só os
pacotes dos atores criados (nunca "salvar tudo": outra sessão pode ter coisas abertas). Imprime AREA_MURALHA {json}."""
import json
import math
import sys

import unreal

TAG = 'EZ_TesteAAA_Muralha'
KIT = '/Game/EclipseZero/Buildings/Muralhas/'
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
a = sys.argv[1:]
acao = a[0] if a else 'montar'
r = {'acao': acao, 'atores': [], 'erros': []}


def meus():
    return [x for x in EAS.get_all_level_actors() if TAG in [str(t) for t in x.tags]]


def chao(x, y):
    # ignora as peças desta área (senão a folha do portão, a grade e as tochas vão parar em cima do portão)
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 50000), unreal.Vector(x, y, -50000),
                                                  unreal.TraceTypeQuery.ECC_VISIBILITY, False, meus(),
                                                  unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return t[4].z if t and t[0] else None


def cor_atual():
    """Cor das muralhas reais (caixa de 1,2 m × ~46 m × 6,5 m do bairro de Aurora)."""
    for x in EAS.get_all_level_actors():
        if x.get_actor_label() == 'aurora_bairro_base':
            for b in x.get_editor_property('boxes'):
                s = b.get_editor_property('size')
                if s.z > 500 and max(s.x, s.y) > 3000 and min(s.x, s.y) < 200:
                    return b.get_editor_property('color')
    return unreal.LinearColor(0.07, 0.07, 0.08, 1)


def por(nome, malha, pos, yaw, escala=unreal.Vector(1, 1, 1)):
    m = unreal.load_asset(malha)
    if not m:
        r['erros'].append('sem malha ' + malha)
        return None
    ator = EAS.spawn_actor_from_class(unreal.StaticMeshActor, pos, unreal.Rotator(0, 0, yaw))
    ator.set_actor_label('TesteAAA_Muralha_' + nome)
    ator.set_actor_scale3d(escala)
    smc = ator.static_mesh_component
    smc.set_static_mesh(m)
    ator.tags = [unreal.Name(TAG)]
    r['atores'].append(nome)
    r.setdefault('z_m', {})[nome] = round(pos.z / 100, 2)
    return ator


# pacotes dos atores antigos desta área: salvar depois de apagar grava a remoção (World Partition)
velhos = [x.get_package() for x in meus()]
if acao == 'desfazer':
    for x in meus():
        EAS.destroy_actor(x)
    r['removidos'] = len(velhos)
else:
    for x in meus():
        EAS.destroy_actor(x)
    X = float(a[1]) * 100 if len(a) > 2 else 20000.0
    Y = float(a[2]) * 100 if len(a) > 2 else -36000.0
    # o lado de fora do kit é +Y local: yaw 180 vira o lado de fora para −Y do mundo (norte)
    YAW = 180.0

    def mundo(lx, ly, dz=0.0):
        c, s_ = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
        vx, vy = lx * c - ly * s_, lx * s_ + ly * c
        z = chao(X + vx, Y + vy)
        if z is None:
            z = chao(X, Y) or 0.0
        return unreal.Vector(X + vx, Y + vy, z + dz)

    # ATUAL (réplica): 16 m de cubo esticado com a cor chapada das muralhas reais (a 34 m do kit, à esquerda de quem
    # olha do sul)
    cor = cor_atual()
    r['cor_atual'] = [round(cor.r, 3), round(cor.g, 3), round(cor.b, 3)]
    cubo = por('Atual_Cubo', '/Engine/BasicShapes/Cube', mundo(3400, 0, 325), YAW, unreal.Vector(16.0, 1.2, 6.5))
    if cubo:
        smc = cubo.static_mesh_component
        smc.set_material(0, unreal.load_asset('/Game/EclipseZero/Materials/M_EZCor'))
        smc.set_default_custom_primitive_data_vector4(0, unreal.Vector4(cor.r, cor.g, cor.b, 1.0))
    # NOVO (kit): coordenadas locais do kit (X = comprimento, +Y = fora)
    por('Reta_1', KIT + 'Reta/SM_Muralha_Reta', mundo(0, 0), YAW)
    por('Contraforte', KIT + 'Contraforte/SM_Muralha_Contraforte', mundo(0, 120), YAW)
    por('Reta_2', KIT + 'Reta/SM_Muralha_Reta', mundo(-800, 0), YAW)
    por('Torre', KIT + 'Torre_Redonda/SM_Muralha_Torre_Redonda', mundo(-1390, 60), YAW)
    por('Portao', KIT + 'Portao/SM_Muralha_Portao', mundo(-2180, 0), YAW)
    por('Portao_Folhas', KIT + 'Portao_Folhas/SM_Muralha_Portao_Folhas', mundo(-2180, 40), YAW)
    por('Portao_Grade', KIT + 'Portao_Grade/SM_Muralha_Portao_Grade', mundo(-2180, 60, 150), YAW)   # meio erguida: a 4,2 m o topo passava do parapeito
    # tochas de teste (iguais nos dois lados, para a foto noturna; o campo aberto não tem nenhuma luz à noite)
    def tocha(nome, pos):
        luz = EAS.spawn_actor_from_class(unreal.PointLight, pos, unreal.Rotator(0, 0, 0))
        luz.set_actor_label('TesteAAA_Muralha_' + nome)
        luz.tags = [unreal.Name(TAG)]
        c = luz.point_light_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
        c.set_intensity(120.0)
        c.set_light_color(unreal.LinearColor(1.0, 0.55, 0.25, 1.0))
        c.set_attenuation_radius(1500.0)
        r['atores'].append(nome)
    for i, lx in enumerate((-2180 - 420, -2180 + 420)):
        tocha('Tocha_Kit_%d' % i, mundo(lx, 280, 350))
    for i, lx in enumerate((3400 - 420, 3400 + 420)):
        tocha('Atual_Tocha_%d' % i, mundo(lx, 180, 350))
    r['centro_m'] = [round(X / 100), round(Y / 100)]
    r['chao_m'] = round((chao(X, Y) or 0) / 100, 2)
# salva só os pacotes dos atores desta área (World Partition: um pacote por ator)
pacotes = velhos + [x.get_package() for x in meus()]
if pacotes:
    try:
        r['salvo'] = unreal.EditorLoadingAndSavingUtils.save_packages(pacotes, False)
    except Exception as ex:
        r['erros'].append('salvar: %s' % ex)
print('AREA_MURALHA ' + json.dumps(r, ensure_ascii=False))
