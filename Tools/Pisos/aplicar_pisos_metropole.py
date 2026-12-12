"""Aplica os PISOS cyberpunk (M_EZ_Piso) na Metrópole Tecnológica subterrânea (construir_metropole.py), por distrito
(editor, PIE parado; abre o mapa se preciso):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Pisos/aplicar_pisos_metropole.py [desfazer] [mapa=8k]
Mapa padrão: L_Eclipse_Mundo (o que o jogo abre); 'mapa=8k' aplica no L_Eclipse_Mundo_8k.
Identidade por distrito (prompt 03 §11; Docs/sistemas/PAVIMENTACAO_CIDADES.md):
  ruas da caverna -> asfalto molhado | Praça Central, Núcleo Ômega -> painel tecnológico | Torres de Vidro -> concreto
  polido | Porto Aéreo -> concreto | Trilhos Suspensos -> chapa | Mercado Neon -> ladrilhos | Distrito Industrial ->
  placas industriais | Subníveis -> concreto rachado, sujo e com poças | Arcologia Verde -> concreto com musgo.
A caverna é abrigada (a MPC manda umidade 0 lá dentro): cada distrito tem uma instância própria
(/Game/EclipseZero/Environment/Ground/Cyberpunk/Metropole/MI_Piso_Metro_<distrito>, filha do MI_Piso_<material>) com
UmidadeBase/PocasBase (chão úmido de subsolo, para o neon refletir).
Caixas: calçada de cada zona e o chão da caverna viram SÓ COLISÃO (FEZCityBox::bCollisionOnly); as juntas antigas de
2 cm somem (o piso novo tem juntas próprias); meio-fio e contorno de neon continuam. Pisos = grade Nanite de 64 m
(áreas grandes) ou 16 m, sem colisão, tag EZ_Pisos_Metropole. 'desfazer' remove os pisos e volta as caixas.
Rodar de novo depois de reconstruir a Metrópole. Imprime PISOS_METROPOLE {json}."""
import json
import math
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
TAG = 'EZ_Pisos_Metropole'
PASTA_M = '/Game/EclipseZero/Environment/Ground/ModularMeshes'
PASTA_MI = '/Game/EclipseZero/Environment/Ground/Cyberpunk/Metropole'
args = sys.argv[1:]
desfazer = 'desfazer' in args
mapa8k = 'mapa=8k' in args
MAPA = '/Game/EclipseZero/Maps/L_Eclipse_Mundo_8k' if mapa8k else '/Game/EclipseZero/Maps/L_Eclipse_Mundo'
LISTA = RAIZ + 'Saved/bak_pisos/metropole_caixas%s.json' % ('_8k' if mapa8k else '')
# distrito -> (material base, parâmetros da instância do distrito)
DISTRITOS = {
    # Tom < 1: a caverna tem exposição própria (bias +0,6): concreto claro estourava em branco; chão escuro e úmido
    # é o que reflete o neon. Asfalto sem PocasBase (não tem junta: a "água da junta" virava manchas).
    'ruas': ('Asfalto', {'UmidadeBase': 0.6}),
    'metro_porto': ('Concreto', {'UmidadeBase': 0.45, 'PocasBase': 0.05, 'Tom': 0.45}),
    'metro_torres': ('Concreto', {'UmidadeBase': 0.4, 'AsperezaMult': 0.7, 'Tom': 0.4}),
    'metro_trilhos': ('Chapa', {'UmidadeBase': 0.3}),
    'metro_mercado': ('Subterraneo', {'UmidadeBase': 0.45, 'PocasBase': 0.1, 'Tom': 0.5}),
    'metro_centro': ('Painel', {'UmidadeBase': 0.25, 'PocasBase': 0.05}),
    'metro_industrial': ('Industrial', {'UmidadeBase': 0.3, 'PocasBase': 0.1, 'Sujeira': 0.5}),
    'metro_subnivel': ('ConcretoRachado', {'UmidadeBase': 0.6, 'PocasBase': 0.3, 'Sujeira': 0.6, 'Tom': 0.45}),
    'metro_arcologia': ('Concreto', {'UmidadeBase': 0.45, 'PocasBase': 0.1, 'Musgo': 0.3, 'Tom': 0.5}),
    'metro_nucleo': ('Painel', {'UmidadeBase': 0.2}),
}
INFO = {'Asfalto': 'asfalto', 'Concreto': 'concreto', 'Chapa': 'chapa', 'Subterraneo': 'subterraneo', 'Painel': 'painel',
        'Industrial': 'industrial', 'ConcretoRachado': 'concreto_rachado'}
r = {'erros': [], 'desfazer': desfazer, 'mapa': MAPA.split('/')[-1]}

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0] != MAPA:
    unreal.EditorLoadingAndSavingUtils.load_map(MAPA)
guids = [d.get_editor_property('guid') for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
         if str(d.get_editor_property('label')).startswith(('Metropole_Caverna', 'Metropole_metro_', 'Piso_Metro_'))]
unreal.WorldPartitionBlueprintLibrary.load_actors(guids)
todos = ATORES.get_all_level_actors()
blocos = {a.get_actor_label(): a for a in todos if isinstance(a, unreal.EZCityBlock)}
n_rem = 0
for a in todos:
    if TAG in [str(t) for t in a.tags]:
        ATORES.destroy_actor(a)
        n_rem += 1
r['pisos_removidos'] = n_rem


def marcar_caixas(rotulo, indices, valor):
    bl = blocos.get(rotulo)
    if not bl:
        r['erros'].append('bloco não achado: ' + rotulo)
        return
    caixas = list(bl.get_editor_property('boxes'))
    mudou = False
    for i in indices:
        if caixas[i].get_editor_property('collision_only') != valor:
            caixas[i].set_editor_property('collision_only', valor)
            mudou = True
    if mudou:
        bl.modify()
        bl.set_editor_property('boxes', caixas)
        bl.rebuild()


if desfazer:
    lista = json.load(open(LISTA, encoding='utf-8')) if os.path.exists(LISTA) else []
    por_bloco = {}
    for rot, idx in lista:
        por_bloco.setdefault(rot, []).append(idx)
    for rot, idxs in por_bloco.items():
        marcar_caixas(rot, idxs, False)
    r['caixas_visiveis_de_novo'] = len(lista)
else:
    def achar_grade(nome):
        for p in EAL.list_assets(PASTA_M, recursive=True):
            if p.split('.')[0].endswith('/' + nome) and isinstance(EAL.load_asset(p), unreal.StaticMesh):
                return EAL.load_asset(p)
        return None
    grades = {}
    for nome, lado in (('SM_Piso_Grade_64m', 6400.0), ('SM_Piso_Grade_16m', 1600.0)):
        g = achar_grade(nome)
        if not g:
            t = unreal.AssetImportTask()
            t.set_editor_property('filename', RAIZ + 'Data/Pisos/Malhas/%s.glb' % nome)
            t.set_editor_property('destination_path', PASTA_M)
            t.set_editor_property('destination_name', nome)
            t.set_editor_property('automated', True)
            t.set_editor_property('replace_existing', True)
            AT.import_asset_tasks([t])
            g = achar_grade(nome)
        if g:
            ns = g.get_editor_property('nanite_settings')
            if not ns.get_editor_property('enabled'):
                ns.set_editor_property('enabled', True)
                g.set_editor_property('nanite_settings', ns)
            unreal.EditorStaticMeshLibrary.remove_collisions(g)
            EAL.save_loaded_asset(g, False)
            grades[lado] = g
        else:
            r['erros'].append('grade não importada: ' + nome)

    def instancia(distrito):
        mat, params = DISTRITOS[distrito]
        nome = 'MI_Piso_Metro_' + distrito.replace('metro_', '')
        cam = PASTA_MI + '/' + nome
        mi = EAL.load_asset(cam) if EAL.does_asset_exist(cam) else \
            AT.create_asset(nome, PASTA_MI, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, EAL.load_asset('/Game/EclipseZero/Environment/Ground/Cyberpunk/MI_Piso_' + mat))
        for k, v in params.items():
            if k == 'Tom':
                MEL.set_material_instance_vector_parameter_value(mi, 'Tom', unreal.LinearColor(v, v, v, 1.0))
            else:
                MEL.set_material_instance_scalar_parameter_value(mi, k, v)
        MEL.update_material_instance(mi)
        EAL.save_loaded_asset(mi, False)
        return mi, mat

    # áreas: (bloco, índice da caixa, distrito)
    areas = [('Metropole_Caverna', 0, 'ruas')]
    juntas = {}
    for rot, bl in blocos.items():
        if not rot.startswith('Metropole_metro_'):
            continue
        zid = rot[len('Metropole_'):]
        if zid not in DISTRITOS:
            r['erros'].append('distrito sem piso definido: ' + zid)
            continue
        areas.append((rot, 0, zid))
        for i, b in enumerate(bl.get_editor_property('boxes')):
            s = b.get_editor_property('size')
            if abs(s.z - 2) < 0.5 and abs(min(s.x, s.y) - 14) < 0.5 and not b.get_editor_property('collision'):
                juntas.setdefault(rot, []).append(i)
    lista, n_pisos, area_m2, por_distrito = [], 0, 0.0, {}
    for rot, idx, distrito in areas:
        bl = blocos.get(rot)
        if not bl:
            r['erros'].append('bloco não achado: ' + rot)
            continue
        marcar_caixas(rot, [idx] + juntas.get(rot, []), True)
        lista += [[rot, i] for i in [idx] + juntas.get(rot, [])]
        mi, mat = instancia(distrito)
        relevo = float(json.load(open(RAIZ + 'Data/Pisos/%s/info.json' % INFO[mat], encoding='utf-8')).get('relevo_cm', 1.0))
        tf = bl.get_actor_transform()
        b = bl.get_editor_property('boxes')[idx]
        s = b.get_editor_property('size')
        c = tf.transform_location(b.get_editor_property('center'))
        yaw = b.get_editor_property('yaw') + tf.rotation.rotator().yaw
        topo = c.z + s.z / 2
        lado = 6400.0 if max(s.x, s.y) >= 10000.0 and 6400.0 in grades else 1600.0
        g = grades.get(lado)
        if not g:
            continue
        nx, ny = max(1, math.ceil(s.x / lado)), max(1, math.ceil(s.y / lado))
        tx, ty = s.x / nx, s.y / ny
        cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for ix in range(nx):
            for iy in range(ny):
                lx, ly = -s.x / 2 + tx * (ix + 0.5), -s.y / 2 + ty * (iy + 0.5)
                pos = unreal.Vector(c.x + lx * cy_ - ly * sy_, c.y + lx * sy_ + ly * cy_, topo)
                a = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, pos, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
                a.set_actor_label('Piso_Metro_%s_%d_%d' % (distrito, ix, iy))
                a.tags = [unreal.Name(TAG), unreal.Name('EZC_metropole')]
                a.set_actor_scale3d(unreal.Vector(tx / lado, ty / lado, 1.0))
                smc = a.static_mesh_component
                smc.set_editor_property('static_mesh', g)
                smc.set_editor_property('override_materials', [mi])
                smc.set_collision_profile_name('NoCollision')
                n_pisos += 1
        area_m2 += s.x * s.y / 1e4
        por_distrito[distrito] = {'piso': mat, 'lado_m': round(s.x / 100), 'centro_m': [round(c.x / 100), round(c.y / 100), round(topo / 100, 2)],
                                  'relevo_cm': relevo}
    os.makedirs(os.path.dirname(LISTA), exist_ok=True)
    json.dump(lista, open(LISTA, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(por_distrito, open(RAIZ + 'Data/Mundo/metropole_pisos.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    r.update({'pecas_de_piso': n_pisos, 'area_m2': round(area_m2), 'caixas_so_colisao': len(lista), 'distritos': por_distrito})
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('PISOS_METROPOLE ' + json.dumps(r, ensure_ascii=False))
