"""ÁREA DE DEMONSTRAÇÃO dos pisos (Docs/sistemas/PAVIMENTACAO_CIDADES.md, P5) num nível próprio, sem tocar nos mapas
do jogo: /Game/EclipseZero/Maps/L_Demo_Pisos (editor, PIE parado; abre o nível):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Pisos/criar_demo_pisos.py
- Céu completo (sol de atmosfera, SkyAtmosphere, SkyLight em tempo real, neblina, nuvens volumétricas, pós-processo):
  o UEZWeatherSubsystem e o relógio do mundo funcionam igual ao mapa principal.
- Grade de 8 m (SM_Piso_Grade_8m, Nanite ligado para a tessellation, colisão em caixa) importada de
  Data/Pisos/Malhas (Tools/Blender/gerar_grade_piso.py).
- Uma faixa 8 × 8 m por instância MI_Piso_* (Medieval na fileira de trás, Cyberpunk na da frente), placa com o nome,
  chão de terra em volta, PlayerStart olhando as faixas. Idempotente (atores com a tag EZ_DemoPisos são recriados).
Imprime DEMO_PISOS {json}."""
import json

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
NIVEL = '/Game/EclipseZero/Maps/L_Demo_Pisos'
MALHA = '/Game/EclipseZero/Environment/Ground/ModularMeshes/SM_Piso_Grade_8m'
TAG = 'EZ_DemoPisos'
r = {'erros': []}

# ---- nível
if EAL.does_asset_exist(NIVEL):
    unreal.EditorLoadingAndSavingUtils.load_map(NIVEL)
else:
    LES.new_level(NIVEL)
    r['nivel_criado'] = True

# ---- malha da grade (Nanite + colisão simples)
if not EAL.does_asset_exist(MALHA) and not EAL.does_directory_exist(MALHA):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', RAIZ + 'Data/Pisos/Malhas/SM_Piso_Grade_8m.glb')
    t.set_editor_property('destination_path', MALHA.rsplit('/', 1)[0])
    t.set_editor_property('destination_name', 'SM_Piso_Grade_8m')
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    AT.import_asset_tasks([t])
# o Interchange (glTF) põe a malha em <pasta>/<nome>/StaticMeshes/<nome>: procura recursivamente
achada = MALHA if EAL.does_asset_exist(MALHA) else next(
    (p.split('.')[0] for p in EAL.list_assets(MALHA.rsplit('/', 1)[0], recursive=True)
     if p.split('.')[0].endswith('/SM_Piso_Grade_8m') and isinstance(EAL.load_asset(p), unreal.StaticMesh)), None)
sm = EAL.load_asset(achada) if achada else None
r['malha'] = achada
if sm:
    ns = sm.get_editor_property('nanite_settings')
    ns.set_editor_property('enabled', True)
    sm.set_editor_property('nanite_settings', ns)
    unreal.EditorStaticMeshLibrary.remove_collisions(sm)
    unreal.EditorStaticMeshLibrary.add_simple_collisions(sm, unreal.ScriptingCollisionShapeType.BOX)
    EAL.save_loaded_asset(sm, False)
    b = sm.get_bounds()
    r['malha_cm'] = [round(b.box_extent.x * 2), round(b.box_extent.y * 2), round(b.box_extent.z * 2)]
else:
    r['erros'].append('grade não importada')

# ---- limpa o que este script criou antes
for a in ATORES.get_all_level_actors():
    if TAG in [str(x) for x in a.tags]:
        ATORES.destroy_actor(a)


def marcar(a, rotulo):
    a.set_actor_label(rotulo)
    a.tags = [unreal.Name(TAG)]
    return a


def spawn(classe, loc, rot=unreal.Rotator(0, 0, 0), rotulo=None):
    a = ATORES.spawn_actor_from_class(classe, loc, rot)
    return marcar(a, rotulo or classe.__name__)


# ---- céu (o clima acha estes atores pela classe)
sol = spawn(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(roll=0, pitch=-45, yaw=30), 'Demo_Sol')
lc = sol.light_component
# luz, neblina e pós-processo COPIADOS do L_Eclipse_Mundo (o jogo), para julgar as cores do jeito que o jogador vê
lc.set_editor_property('atmosphere_sun_light', True)
lc.set_editor_property('intensity', 6.0)
lc.set_editor_property('use_temperature', True)
lc.set_editor_property('temperature', 6500.0)
lc.set_editor_property('light_source_angle', 0.7357)
lc.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
spawn(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0), rotulo='Demo_Atmosfera')
ceu = spawn(unreal.SkyLight, unreal.Vector(0, 0, 500), rotulo='Demo_LuzCeu')
cc = ceu.get_component_by_class(unreal.SkyLightComponent)
cc.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
cc.set_editor_property('real_time_capture', True)
cc.set_editor_property('lower_hemisphere_is_black', True)
neb = spawn(unreal.ExponentialHeightFog, unreal.Vector(0, 0, -6850), rotulo='Demo_Neblina')
neb.component.set_editor_property('fog_density', 0.0436)
neb.component.set_editor_property('fog_height_falloff', 0.2)
neb.component.set_editor_property('fog_inscattering_luminance', unreal.LinearColor(0, 0, 0, 1))
spawn(unreal.VolumetricCloud, unreal.Vector(0, 0, 0), rotulo='Demo_Nuvens')
pp = spawn(unreal.PostProcessVolume, unreal.Vector(0, 0, 0), rotulo='Demo_PosProcesso')
pp.set_editor_property('unbound', True)
ps = pp.get_editor_property('settings')
for k, v in (('auto_exposure_bias', -0.4), ('color_contrast', unreal.Vector4(1.06, 1.06, 1.06, 1.0)),
             ('color_saturation', unreal.Vector4(1.05, 1.05, 1.05, 1.0)), ('motion_blur_amount', 0.15),
             ('motion_blur_max', 2.0), ('vignette_intensity', 0.25)):
    ps.set_editor_property('override_' + k, True)
    ps.set_editor_property(k, v)
pp.set_editor_property('settings', ps)

# ---- letreiros de neon (MI do M_EZ_Raio: unlit, emissivo) para a fileira cyberpunk
NEONS = []
for nome, cor in (('Ciano', (0.1, 0.85, 1.0)), ('Magenta', (1.0, 0.12, 0.8)), ('Vermelho', (1.0, 0.12, 0.08))):
    cam_ = '/Game/EclipseZero/Environment/Ground/Demo/MI_Neon_' + nome
    if not EAL.does_asset_exist(cam_):
        m_ = AT.create_asset('MI_Neon_' + nome, '/Game/EclipseZero/Environment/Ground/Demo', unreal.MaterialInstanceConstant,
                             unreal.MaterialInstanceConstantFactoryNew())
        unreal.MaterialEditingLibrary.set_material_instance_parent(m_, EAL.load_asset('/Game/EclipseZero/Clima/M_EZ_Raio'))
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(m_, 'Cor', unreal.LinearColor(cor[0], cor[1], cor[2], 1))
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(m_, 'Brilho', 25.0)
        EAL.save_loaded_asset(m_, False)
    NEONS.append(cam_)

# ---- faixas
grupos = {'Medieval': 0.0, 'Cyberpunk': -1100.0}
faixas = 0
for fam, y in grupos.items():
    mis = sorted(p.split('.')[0] for p in EAL.list_assets('/Game/EclipseZero/Environment/Ground/' + fam, recursive=False)
                 if isinstance(EAL.load_asset(p), unreal.MaterialInstanceConstant))
    for i, mi in enumerate(mis):
        x = i * 900.0
        a = spawn(unreal.StaticMeshActor, unreal.Vector(x, y, 0), rotulo='Demo_' + mi.split('/')[-1])
        c = a.static_mesh_component
        c.set_editor_property('static_mesh', sm)
        c.set_material(0, EAL.load_asset(mi))
        tx = spawn(unreal.TextRenderActor, unreal.Vector(x, y - 470, 8), unreal.Rotator(roll=0, pitch=90, yaw=90),
                   'Demo_Placa_' + mi.split('/')[-1])
        trc = tx.text_render
        trc.set_editor_property('text', mi.split('/')[-1].replace('MI_Piso_', ''))
        trc.set_editor_property('world_size', 55.0)
        trc.set_editor_property('horizontal_alignment', unreal.HorizTextAligment.EHTA_CENTER)
        trc.set_editor_property('text_render_color', unreal.Color(r=255, g=230, b=190, a=255))
        # lampião (luz quente 2.700 K a 3 m) num canto de cada faixa: teste de noite e de reflexo no chão molhado
        # medieval: lampião num canto; cyberpunk: a luz fica junto do letreiro de neon (fundo da faixa), como se ele
        # iluminasse a rua — o reflexo no chão molhado aparece entre a câmera e a luz
        pos_luz = unreal.Vector(x - 330, y - 330, 300) if fam == 'Medieval' else unreal.Vector(x, y + 330, 210)
        lz = spawn(unreal.PointLight, pos_luz, rotulo='Demo_Lampiao_' + mi.split('/')[-1])
        lzc = lz.point_light_component
        lzc.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
        # o sol do mapa tem 6 lux (a exposição compensa): 900 cd (~100 lux no chão) estourava tudo de amarelo;
        # 40 cd é a escala das luzes de porta da Aurora (construir_cidade.py)
        lzc.set_editor_property('intensity', 40.0 if fam == 'Medieval' else 80.0)
        lzc.set_editor_property('attenuation_radius', 1600.0)
        if fam == 'Medieval':
            lzc.set_editor_property('use_temperature', True)
            lzc.set_editor_property('temperature', 2700.0)
        else:
            # neon: ciano / magenta / vermelho alternados (reflexo colorido no chão molhado)
            # unreal.Color(...) posicional é (B, G, R, A): usar nomes (o 'ciano' posicional saía amarelo)
            lzc.set_editor_property('light_color', [unreal.Color(r=40, g=220, b=255, a=255), unreal.Color(r=255, g=40, b=200, a=255),
                                                    unreal.Color(r=255, g=50, b=40, a=255)][i % 3])
            neon = spawn(unreal.StaticMeshActor, unreal.Vector(x, y + 380, 220), rotulo='Demo_Neon_' + mi.split('/')[-1])
            neon.static_mesh_component.set_editor_property('static_mesh', EAL.load_asset('/Engine/BasicShapes/Cube'))
            neon.set_actor_scale3d(unreal.Vector(3.0, 0.08, 0.35))
            neon.static_mesh_component.set_material(0, EAL.load_asset(NEONS[i % 3]))
            neon.static_mesh_component.set_editor_property('cast_shadow', False)
        lzc.set_editor_property('cast_shadows', False)
        faixas += 1
    r[fam] = len(mis)
# chão em volta (terra) e início
terra = EAL.load_asset('/Game/EclipseZero/Environment/Ground/Medieval/MI_Piso_Terra')
base = spawn(unreal.StaticMeshActor, unreal.Vector(3600, -500, -6), rotulo='Demo_Chao')
base.static_mesh_component.set_editor_property('static_mesh', sm)
base.set_actor_scale3d(unreal.Vector(12, 6, 1))
if terra:
    base.static_mesh_component.set_material(0, terra)
spawn(unreal.PlayerStart, unreal.Vector(0, -1900, 120), unreal.Rotator(roll=0, pitch=0, yaw=90), 'Demo_Inicio')
# câmera de teste (SceneCapture2D), a mesma que os roteiros de foto usam ('Teste_Camera'), escondida no jogo
cam = spawn(unreal.SceneCapture2D, unreal.Vector(0, -3000, 600), rotulo='Teste_Camera')
cap = cam.get_editor_property('capture_component2d')
cap.set_editor_property('capture_every_frame', False)
cap.set_editor_property('capture_on_movement', False)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
r.update({'nivel': NIVEL, 'faixas': faixas})
print('DEMO_PISOS ' + json.dumps(r, ensure_ascii=False))
