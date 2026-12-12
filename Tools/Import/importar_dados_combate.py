"""Fase 9 · Dados de combate e primeiro inimigo (roda DENTRO do editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Import/importar_dados_combate.py

1. DataTables em /Game/EclipseZero/Data/Combat a partir de Data/WebExport (extrair_dados_web.mjs):
   DT_Attacks (ATTACKS), DT_Combos (CHARACTER_COMBOS + TECH_UPGRADES + janela da esquiva), DT_Enemies
   (ENEMY_TYPES + ENEMY_VARIANTS + XP_ENEMY). Distâncias/velocidades convertidas: 34 unidades web = 1 m.
2. Lobo de Raiz (assets/Creatures/Enemies/lobo_raiz/lobo_raiz.glb, com esqueleto e 15 animações) →
   BP_Enemy_LoboRaiz, e 3 lobos no mapa L_Prototipo_Movimento.
Idempotente: rodar de novo atualiza tudo.
"""
import json

import unreal

PROJ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero'
EXP = PROJ + '/Data/WebExport'
ORIGEM = 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin'
DEST = '/Game/EclipseZero/Data/Combat'
LOBO_DIR = '/Game/EclipseZero/Characters/Enemies/LoboRaiz'
MAPA = '/Game/EclipseZero/Maps/L_Prototipo_Movimento'
U = 100.0 / 34.0

EAL = unreal.EditorAssetLibrary
FERRAMENTAS = unreal.AssetToolsHelpers.get_asset_tools()
relatorio = {'erros': []}


def carregar(nome):
    with open('%s/%s.json' % (EXP, nome), encoding='utf-8') as f:
        return json.load(f)['valor']


def num(v, padrao=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return padrao


def cor(rgb):
    def lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    try:
        r, g, b = [int(x) for x in str(rgb).split(',')[:3]]
    except ValueError:
        r, g, b = 255, 255, 255
    return {'R': lin(r), 'G': lin(g), 'B': lin(b), 'A': 1.0}


def tabela(nome, struct, linhas):
    caminho = '%s/%s' % (DEST, nome)
    if EAL.does_asset_exist(caminho):
        dt = EAL.load_asset(caminho)
    else:
        fabrica = unreal.DataTableFactory()
        fabrica.set_editor_property('struct', struct.static_struct())
        dt = FERRAMENTAS.create_asset(nome, DEST, unreal.DataTable, fabrica)
    ok = unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(dt, json.dumps(linhas, ensure_ascii=False))
    EAL.save_loaded_asset(dt, False)
    n = len(unreal.DataTableFunctionLibrary.get_data_table_row_names(dt))
    relatorio[nome] = {'ok': bool(ok), 'linhas': n, 'esperadas': len(linhas)}
    return dt


FORMAS = {'arc': 'Arc', 'circle': 'Circle', 'capsule': 'Capsule'}


def linhas_golpes():
    linhas = []
    for gid, a in carregar('ATTACKS').items():
        s = a.get('shape') or {}
        linhas.append({
            'Name': gid, 'DisplayName': a.get('name') or '',
            'Windup': num(a.get('windup')), 'Active': num(a.get('active')), 'Recovery': num(a.get('recovery')),
            'ChainFrac': num(a.get('chainFrac')), 'Shape': FORMAS.get(s.get('type'), 'Arc'),
            'Range': num(s.get('range')) * U, 'ArcHalfAngle': num(s.get('arc')), 'Radius': num(s.get('radius')) * U,
            'Offset': num(s.get('offset')) * U, 'Length': num(s.get('length')) * U, 'Width': num(s.get('width')) * U,
            'Damage': num(a.get('dmg')), 'Knockback': num(a.get('kb')) * U, 'Launch': num(a.get('launch')) * U,
            'Stun': num(a.get('stun')), 'Lunge': num(a.get('lunge')) * U, 'Hitstop': num(a.get('hitstop')),
            'Shake': num(a.get('shake')), 'MultiHit': int(num(a.get('multiHit'), 1)) or 1, 'Rehit': num(a.get('rehit')),
            'Fury': num(a.get('fury')),
            'bHeavy': bool(a.get('heavy')), 'bHeavyType': bool(a.get('heavyType')), 'bLight': bool(a.get('light')),
            'bChargeable': bool(a.get('chargeable')), 'bThrust': bool(a.get('thrust')),
            'bRadialKnockback': bool(a.get('radialKb')), 'bNoHit': bool(a.get('noHit')), 'bAbility': bool(a.get('ability')),
            'bBreaksShield': bool(a.get('breaksShield')), 'bAlwaysCrit': bool(a.get('alwaysCrit')),
            'bCounter': bool(a.get('counter')),
            'Projectile': a.get('projectile') if isinstance(a.get('projectile'), str) else '',
            'Color': cor(a.get('rgb')), 'CoreColor': cor(a.get('core')), 'Sound': a.get('sound') or '',
        })
    return linhas


# Janela da esquiva (ComboSystem.resolve, ramos fixos por personagem)
DASH = {
    'kael': {'L': 'thrust', 'H': 'wave'}, 'lyra': {'L': 'lyra_backstep', 'H': 'lyra_pierce'},
    'orion': {'L': 'orion_lunge', 'H': 'orion_heavy'}, 'drakos': {'L': 'drakos_sweep', 'H': 'drakos_quake'},
    'sera': {'L': 'sera_burst', 'H': 'sera_lift'}, 'orion_pistol': {'L': 'orion_pistol_roll', 'H': 'orion_pistol_heavy'},
}


def linhas_combos():
    combos = carregar('CHARACTER_COMBOS')
    tecnicas = carregar('TECH_UPGRADES')
    skills_kael = carregar('COMBO_SKILLS')
    requisitos_kael = carregar('COMBO_REQUIRES')
    skills_aliados = carregar('ALLY_COMBO_SKILLS')

    def requisito(estilo, golpe):
        if estilo == 'kael':
            return skills_kael.get(golpe) or requisitos_kael.get(golpe) or ''
        return skills_aliados.get(golpe) or ''

    linhas = []
    for estilo, tabela_estilo in combos.items():
        for seq, golpe in tabela_estilo.items():
            linhas.append({'Name': '%s_%s' % (estilo, seq), 'Style': estilo, 'Sequence': seq, 'AttackId': golpe,
                           'RequiredUnlock': requisito(estilo, golpe), 'bTechUpgrade': False})
        for tipo, golpe in DASH.get(estilo, {}).items():
            linhas.append({'Name': '%s_D%s' % (estilo, tipo), 'Style': estilo, 'Sequence': 'D' + tipo, 'AttackId': golpe,
                           'RequiredUnlock': requisito(estilo, golpe), 'bTechUpgrade': False})
    for estilo, tabela_estilo in tecnicas.items():
        for seq, golpe in tabela_estilo.items():
            linhas.append({'Name': '%s_%s_tec' % (estilo, seq), 'Style': estilo, 'Sequence': seq, 'AttackId': golpe,
                           'RequiredUnlock': skills_aliados.get(golpe) or golpe, 'bTechUpgrade': True})
    return linhas


def linhas_inimigos():
    tipos = carregar('ENEMY_TYPES')
    xp = carregar('XP_ENEMY')
    linhas = []

    def linha(nome_id, t, base, nome, mult_vida=1.0, mult_dano=1.0, mult_vel=1.0, escala=1.0, tracos=(), brilho=None):
        souls = t.get('souls') or [1, 2]
        return {
            'Name': nome_id, 'DisplayName': nome, 'BaseType': base,
            'MaxHealth': round(num(t.get('hp')) * mult_vida), 'Radius': num(t.get('radius')) * escala * U,
            'Speed': num(t.get('speed')) * mult_vel * U, 'Mass': num(t.get('mass'), 1.0), 'Damage': num(t.get('dmg')) * mult_dano,
            'Score': int(num(t.get('score'))), 'SoulsMin': int(souls[0]), 'SoulsMax': int(souls[-1]),
            'OrbChance': num(t.get('orb')), 'Height': num(t.get('height')) * escala * U, 'StunMult': num(t.get('stunMult'), 1.0),
            'bMech': bool(t.get('mech')), 'XP': int(xp.get(base, 14)), 'Traits': list(tracos),
            'GlowColor': cor(brilho or t.get('glow')),
        }

    for tid, t in tipos.items():
        linhas.append(linha(tid, t, tid, t.get('name') or tid))
    for vid, v in carregar('ENEMY_VARIANTS').items():
        base = v.get('base')
        if base not in tipos:
            relatorio['erros'].append('variante %s sem base conhecida (%s)' % (vid, base))
            continue
        linhas.append(linha(vid, tipos[base], base, v.get('nome') or vid, num(v.get('vida'), 1), num(v.get('dano'), 1),
                            num(v.get('vel'), 1), num(v.get('escala'), 1), v.get('tracos') or [], v.get('glow')))
    return linhas


def importar_lobo():
    tarefa = unreal.AssetImportTask()
    tarefa.set_editor_property('filename', ORIGEM + '/assets/Creatures/Enemies/lobo_raiz/lobo_raiz.glb')
    tarefa.set_editor_property('destination_path', LOBO_DIR)
    tarefa.set_editor_property('automated', True)
    tarefa.set_editor_property('replace_existing', True)
    tarefa.set_editor_property('save', True)
    FERRAMENTAS.import_asset_tasks([tarefa])
    malha, anims = None, {}
    nomes = ['idle', 'andar', 'trotar', 'correr', 'atacar', 'saltar', 'dano', 'atordoado', 'morte',
             'sentar', 'dormir', 'comer', 'brincar', 'carinho', 'uivar']
    for p in EAL.list_assets(LOBO_DIR, recursive=True):
        obj = EAL.load_asset(p)
        if isinstance(obj, unreal.SkeletalMesh):
            # O GLB traz os níveis de detalhe como malhas separadas (corpo, corpo_LOD1..3): usar a completa
            if '_lod' not in obj.get_name().lower() or malha is None:
                if malha is None or '_lod' in malha.get_name().lower():
                    malha = obj
        elif isinstance(obj, unreal.AnimSequence):
            n = obj.get_name().lower()
            for chave in sorted(nomes, key=len, reverse=True):
                if n.endswith(chave) and chave not in anims:
                    anims[chave] = obj
                    break
    return malha, anims


def criar_bp_lobo(malha, anims, linha_lobo):
    caminho = LOBO_DIR + '/BP_Enemy_LoboRaiz'
    if EAL.does_asset_exist(caminho):
        bp = EAL.load_asset(caminho)
    else:
        fabrica = unreal.BlueprintFactory()
        fabrica.set_editor_property('parent_class', unreal.EZEnemyCharacter)
        bp = FERRAMENTAS.create_asset('BP_Enemy_LoboRaiz', LOBO_DIR, unreal.Blueprint, fabrica)
    classe = EAL.load_blueprint_class(bp.get_path_name())
    cdo = unreal.get_default_object(classe)
    cdo.set_editor_property('enemy_id', 'lobo_raiz')
    cdo.set_editor_property('animations', {unreal.Name(k): v for k, v in anims.items()})

    # Cápsula pelo raio e altura do original; malha girada -90° (GLB olha para +Z do glTF) e apoiada no chão
    raio = max(25.0, linha_lobo['Radius'])
    limites = malha.get_bounds()
    meia_altura = max(raio, limites.box_extent.z)
    cdo.capsule_component.set_capsule_size(raio, meia_altura, False)
    pe = limites.origin.z - limites.box_extent.z
    mesh = cdo.get_editor_property('mesh')
    mesh.set_editor_property('skeletal_mesh_asset', malha)
    mesh.set_editor_property('relative_location', unreal.Vector(0.0, 0.0, -meia_altura - pe))
    mesh.set_editor_property('relative_rotation', unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)   # depois de mudar o CDO (BUGS_E_SOLUCOES.md)
    EAL.save_loaded_asset(bp, False)
    relatorio['lobo'] = {'malha': malha.get_path_name(), 'animacoes': sorted(anims), 'raio_cm': round(raio),
                         'altura_cm': round(limites.box_extent.z * 2), 'comprimento_cm': round(limites.box_extent.y * 2)}
    return classe


def colocar_lobos(classe):
    nivel = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    atores = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0] != MAPA:
        nivel.load_level(MAPA)
    for a in atores.get_all_level_actors():
        if a.get_actor_label().startswith('Lobo_'):
            atores.destroy_actor(a)
    for i, (x, y) in enumerate([(1400, 450), (1550, -380), (1900, 60)]):
        lobo = atores.spawn_actor_from_class(classe, unreal.Vector(x, y, 120), unreal.Rotator(roll=0, pitch=0, yaw=180))
        lobo.set_actor_label('Lobo_%d' % (i + 1))
    nivel.save_current_level()
    relatorio['lobos_no_mapa'] = 3


def main():
    tabela('DT_Attacks', unreal.EZAttackDef, linhas_golpes())
    tabela('DT_Combos', unreal.EZComboRow, linhas_combos())
    inimigos = linhas_inimigos()
    tabela('DT_Enemies', unreal.EZEnemyDef, inimigos)
    malha, anims = importar_lobo()
    if not malha:
        relatorio['erros'].append('lobo_raiz.glb importou sem SkeletalMesh')
    else:
        linha_lobo = next(l for l in inimigos if l['Name'] == 'lobo_raiz')
        colocar_lobos(criar_bp_lobo(malha, anims, linha_lobo))
    print('RELATORIO_COMBATE ' + json.dumps(relatorio, ensure_ascii=False))


main()
