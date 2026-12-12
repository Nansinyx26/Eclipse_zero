"""Trechos de RUA com as peças modulares na área de demonstração (L_Demo_Pisos), sem tocar nos mapas do jogo
(editor, PIE parado; abre o nível):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Pisos/criar_demo_pecas.py
Medieval (em y = +13 m): rua de paralelepípedo 10 × 3,46 m entre meio-fio de pedra e canaleta de pedra, calçada de
lajes 13 cm mais alta, bueiro de ferro no fim da canaleta, escada de pedra subindo para uma plataforma de lajes.
Cyberpunk (em y = −22 m): o mesmo com asfalto, meio-fio técnico (cantoneira de aço virada para a rua), canaleta com
grade, calçada de concreto, tampa de manutenção, degraus técnicos com LED e plataforma de painel.
Os trechos ficam DENTRO do Demo_Chao (x −12..84 m, y −29..19 m, z −6 cm): fora dele as frestas mostravam o mar e a
rua não tinha chão. Colisão: caixas escondidas no jogo sob a rua (topo 0), calçadas e plataformas; degraus com a
própria malha. Idempotente (tag
EZ_DemoPecas). Imprime DEMO_PECAS {json}."""
import json

import unreal

EAL = unreal.EditorAssetLibrary
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
NIVEL = '/Game/EclipseZero/Maps/L_Demo_Pisos'
TAG = 'EZ_DemoPecas'
PECAS = '/Game/EclipseZero/Environment/Ground/ModularMeshes/Pecas/'
G = '/Game/EclipseZero/Environment/Ground/'
r = {'erros': []}
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0] != NIVEL:
    unreal.EditorLoadingAndSavingUtils.load_map(NIVEL)
for a in ATORES.get_all_level_actors():
    if TAG in [str(t) for t in a.tags]:
        ATORES.destroy_actor(a)


def malha(nome):
    for p in EAL.list_assets(PECAS + nome, recursive=True):
        o = EAL.load_asset(p)
        if isinstance(o, unreal.StaticMesh):
            return o
    r['erros'].append('malha não achada: ' + nome)
    return None


def lado_y(sm, zmin):
    """Sinal do Y médio dos vértices acima de zmin (cm): para onde a escada sobe / onde fica a cantoneira."""
    v = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(sm, 0, 0)[0]
    ys = [p.y for p in v if p.z > zmin]
    return 1.0 if ys and sum(ys) / len(ys) > 0 else -1.0


GRADE = next((EAL.load_asset(p) for p in EAL.list_assets(G + 'ModularMeshes', recursive=True)
              if p.split('.')[0].endswith('/SM_Piso_Grade_8m')), None)
CUBO = EAL.load_asset('/Engine/BasicShapes/Cube')


def ator(sm, loc, yaw=0.0, escala=(1, 1, 1), mat=None, rotulo='Peca'):
    a = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, loc, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(rotulo)
    a.tags = [unreal.Name(TAG)]
    a.set_actor_scale3d(unreal.Vector(*escala))
    a.static_mesh_component.set_editor_property('static_mesh', sm)
    if mat:
        a.static_mesh_component.set_editor_property('override_materials', [EAL.load_asset(mat)])
    return a


def piso(cx, cy, z, lx, ly, mi, rotulo):
    a = ator(GRADE, unreal.Vector(cx, cy, z), 0.0, (lx / 800.0, ly / 800.0, 1.0), mi, rotulo)
    a.static_mesh_component.set_collision_profile_name('NoCollision')


def bloco_colisao(cx, cy, z0, lx, ly, h, rotulo):
    a = ator(CUBO, unreal.Vector(cx, cy, z0 + h / 2), 0.0, (lx / 100.0, ly / 100.0, h / 100.0), None, rotulo)
    a.set_actor_hidden_in_game(True)
    a.static_mesh_component.set_editor_property('visible', False)


def trecho(ox, oy, estilo):
    med = estilo == 'medieval'
    rua = G + ('Medieval/MI_Piso_Paralelepipedo' if med else 'Cyberpunk/MI_Piso_Asfalto')
    calc = G + ('Medieval/MI_Piso_Lajes' if med else 'Cyberpunk/MI_Piso_Concreto')
    plat = G + ('Medieval/MI_Piso_Lajes' if med else 'Cyberpunk/MI_Piso_Painel')
    mf = malha('MeioFioPedra' if med else 'MeioFioTec')
    can = malha('CanaletaPedra' if med else 'CanaletaGrade')
    fim = malha('BueiroFerro' if med else 'TampaManutencao')
    esc = malha('DegrausPedra' if med else 'DegrausTec')
    pre = 'DemoPeca_%s_' % estilo
    # seção (y relativo): canaleta -194 | rua -173..173 | meio-fio 181 | calçada 189..389 (+13 cm)
    piso(ox, oy, 0.0, 1000.0, 346.0, rua, pre + 'Rua')
    bloco_colisao(ox - 150.0, oy + 50.0, -20.0, 1500.0, 700.0, 20.0, pre + 'RuaColisao')   # o Demo_Chao fica em -6 cm
    yaw_mf = 0.0
    if not med and mf:
        # a cantoneira de aço fica do lado +Y da peça (Blender): virar para a rua (-Y)
        yaw_mf = 180.0 if lado_y(mf, 10.0) > 0 else 0.0
    for k in range(5):
        x = ox - 400.0 + k * 200.0
        if mf:
            ator(mf, unreal.Vector(x, oy + 181.0, 0.0), yaw_mf, rotulo=pre + 'MeioFio_%d' % k)
            ator(mf, unreal.Vector(x, oy - 223.0, 0.0), yaw_mf + 180.0, rotulo=pre + 'MeioFioB_%d' % k)
        if can:
            ator(can, unreal.Vector(x, oy - 194.0, 0.0), 0.0, rotulo=pre + 'Canaleta_%d' % k)
    piso(ox, oy + 289.0, 13.0, 1000.0, 200.0, calc, pre + 'Calcada')
    bloco_colisao(ox, oy + 289.0, -6.0, 1000.0, 200.0, 19.0, pre + 'CalcadaColisao')
    if fim:
        ator(fim, unreal.Vector(ox + 500.0 + (35.0 if med else 50.0), oy - 194.0, 0.0), 0.0, rotulo=pre + 'Fim')
    # escada à esquerda da rua subindo para uma plataforma 2 × 2 m, 48 cm
    if esc:
        sobe = lado_y(esc, 40.0)
        ex, ey = ox - 760.0, oy
        ator(esc, unreal.Vector(ex, ey, 0.0), 0.0 if sobe > 0 else 180.0, rotulo=pre + 'Escada')
        prof = 96.0 if med else 90.0
        py = ey + prof + 100.0
        piso(ex, py, 48.0, 200.0, 200.0, plat, pre + 'Plataforma')
        bloco_colisao(ex, py, -6.0, 200.0, 200.0, 54.0, pre + 'PlataformaColisao')
        r['escada_' + estilo] = {'base_cm': [round(ex), round(ey - 60)], 'topo_cm': [round(ex), round(py)], 'sobe_y': sobe}
    luz = ATORES.spawn_actor_from_class(unreal.PointLight, unreal.Vector(ox + 200, oy + 300, 320))
    luz.set_actor_label(pre + 'Luz')
    luz.tags = [unreal.Name(TAG)]
    lc = luz.point_light_component
    lc.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
    lc.set_editor_property('intensity', 40.0 if med else 80.0)
    lc.set_editor_property('attenuation_radius', 1500.0)
    if med:
        lc.set_editor_property('use_temperature', True)
        lc.set_editor_property('temperature', 2700.0)
    else:
        lc.set_editor_property('light_color', unreal.Color(r=255, g=40, b=200, a=255))
    lc.set_editor_property('cast_shadows', False)
    r[estilo] = [round(ox), round(oy)]


trecho(2000.0, 1300.0, 'medieval')
trecho(2000.0, -2200.0, 'cyberpunk')
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('DEMO_PECAS ' + json.dumps(r, ensure_ascii=False))
