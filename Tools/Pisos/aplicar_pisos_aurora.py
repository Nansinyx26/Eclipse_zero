"""Aplica os PISOS medievais (M_EZ_Piso, relevo real por Nanite Tessellation) no Refúgio da Aurora, no mapa do jogo
L_Eclipse_Mundo (editor, PIE parado; abre o mapa se preciso):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Pisos/aplicar_pisos_aurora.py            (aplica / reaplica)
    python -I Tools/UnrealRemote/ez_remote.py Tools/Pisos/aplicar_pisos_aurora.py desfazer   (volta como era)
Escolha por área (Docs/sistemas/PAVIMENTACAO_CIDADES.md, prompt 02 §6):
  praça (51,4 m)            -> Lajes antigas (centro organizado e envelhecido); a caixa vira SÓ COLISÃO
  4 caminhos radiais (2,4 m) -> Espinha-de-peixe por cima da caixa (que continua visível: a borda de 3 cm)
  base do Bairro da Muralha  -> Paralelepípedo; base e as 2 ruas do bairro viram SÓ COLISÃO
  anéis do monumento da Chama, telhados e interiores: não mudam.
Como: peças da grade Nanite de 16 m (SM_Piso_Grade_16m) cobrindo cada área (giradas com ela), sem colisão (quem
segura o jogador continua sendo a caixa). A opção FEZCityBox::bCollisionOnly esconde a face da caixa sem tirar a
colisão. Nada é apagado: 'desfazer' remove os atores com a tag EZ_Pisos_Aurora e volta as caixas a visíveis (lista
em Saved/bak_pisos/aurora_caixas.json). Rodar de novo depois de reconstruir a Aurora (construir_cidade.py).
Imprime PISOS_AURORA {json}."""
import json
import math
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
TAG = 'EZ_Pisos_Aurora'
LISTA = RAIZ + 'Saved/bak_pisos/aurora_caixas.json'
PASTA_M = '/Game/EclipseZero/Environment/Ground/ModularMeshes'
GRADE_M = 1600.0
MI = '/Game/EclipseZero/Environment/Ground/Medieval/MI_Piso_'
# (bloco, caixas, material ou None, esconder a caixa, modo da altura, ajuste em cm)
#   'centro': o meio do relevo fica no topo da caixa (caixa escondida: juntas abaixo, pedras acima)
#   'juntas': o fundo das juntas fica no topo da caixa (caixa visível: nada afunda dentro dela)
AREAS = [
    ('aurora_praca', [0], 'Lajes', True, 'centro', -0.2),
    ('aurora_praca', [6, 7, 8, 9], 'Espinha', False, 'juntas', 0.05),
    ('aurora_bairro_base', [0], 'Paralelepipedo', True, 'centro', 0.0),
    ('aurora_bairro_base', [4, 5], None, True, None, 0.0),       # ruas do bairro: o paralelepípedo da base cobre
]
desfazer = sys.argv[1:2] == ['desfazer']
r = {'erros': [], 'desfazer': desfazer}

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_name() != 'L_Eclipse_Mundo':
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/EclipseZero/Maps/L_Eclipse_Mundo')
guids = [d.get_editor_property('guid') for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
         if str(d.get_editor_property('label')).startswith(('aurora_praca', 'aurora_bairro_base', 'Piso_Aurora_'))]
unreal.WorldPartitionBlueprintLibrary.load_actors(guids)
todos = ATORES.get_all_level_actors()
blocos = {a.get_actor_label(): a for a in todos if isinstance(a, unreal.EZCityBlock)}

# remove os pisos criados antes (idempotente; no 'desfazer' é o próprio pedido)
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
    for rot, idx in lista:
        marcar_caixas(rot, [idx], False)
    r['caixas_visiveis_de_novo'] = len(lista)
else:
    # grade Nanite de 16 m (Data/Pisos/Malhas, Tools/Blender/gerar_grade_piso.py) sem colisão
    def achar_grade():
        for p in EAL.list_assets(PASTA_M, recursive=True):
            if p.split('.')[0].endswith('/SM_Piso_Grade_16m') and isinstance(EAL.load_asset(p), unreal.StaticMesh):
                return EAL.load_asset(p)
        return None
    grade = achar_grade()
    if not grade:
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', RAIZ + 'Data/Pisos/Malhas/SM_Piso_Grade_16m.glb')
        t.set_editor_property('destination_path', PASTA_M)
        t.set_editor_property('destination_name', 'SM_Piso_Grade_16m')
        t.set_editor_property('automated', True)
        t.set_editor_property('replace_existing', True)
        AT.import_asset_tasks([t])
        grade = achar_grade()
    if not grade:
        r['erros'].append('grade de 16 m não importada')
    else:
        ns = grade.get_editor_property('nanite_settings')
        ns.set_editor_property('enabled', True)
        grade.set_editor_property('nanite_settings', ns)
        unreal.EditorStaticMeshLibrary.remove_collisions(grade)
        EAL.save_loaded_asset(grade, False)
    lista, n_pisos, area_m2 = [], 0, 0.0
    for rot, indices, mat, esconder, modo, ajuste in AREAS:
        bl = blocos.get(rot)
        if not bl:
            r['erros'].append('bloco não achado: ' + rot)
            continue
        if esconder:
            marcar_caixas(rot, indices, True)
            lista += [[rot, i] for i in indices]
        if not mat or not grade:
            continue
        mi = EAL.load_asset(MI + mat)
        info = json.load(open(RAIZ + 'Data/Pisos/%s/info.json' % {'Lajes': 'lajes', 'Espinha': 'espinha',
                                                                  'Paralelepipedo': 'paralelepipedo'}[mat], encoding='utf-8'))
        relevo = float(info.get('relevo_cm', 3.0))
        tf = bl.get_actor_transform()
        caixas = bl.get_editor_property('boxes')
        for i in indices:
            b = caixas[i]
            s = b.get_editor_property('size')
            c = tf.transform_location(b.get_editor_property('center'))
            yaw = b.get_editor_property('yaw') + tf.rotation.rotator().yaw
            topo = c.z + s.z / 2
            z = topo + (relevo / 2 if modo == 'juntas' else 0.0) + ajuste
            nx, ny = max(1, math.ceil(s.x / GRADE_M)), max(1, math.ceil(s.y / GRADE_M))
            tx, ty = s.x / nx, s.y / ny
            cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            for ix in range(nx):
                for iy in range(ny):
                    lx, ly = -s.x / 2 + tx * (ix + 0.5), -s.y / 2 + ty * (iy + 0.5)
                    pos = unreal.Vector(c.x + lx * cy_ - ly * sy_, c.y + lx * sy_ + ly * cy_, z)
                    a = ATORES.spawn_actor_from_class(unreal.StaticMeshActor, pos, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
                    a.set_actor_label('Piso_Aurora_%s_%d_%d_%d' % (mat, i, ix, iy))
                    a.tags = [unreal.Name(TAG), unreal.Name('EZC_aurora')]
                    a.set_actor_scale3d(unreal.Vector(tx / GRADE_M, ty / GRADE_M, 1.0))
                    smc = a.static_mesh_component
                    smc.set_editor_property('static_mesh', grade)
                    smc.set_editor_property('override_materials', [mi])
                    smc.set_collision_profile_name('NoCollision')
                    n_pisos += 1
            area_m2 += s.x * s.y / 1e4
    os.makedirs(os.path.dirname(LISTA), exist_ok=True)
    json.dump(lista, open(LISTA, 'w', encoding='utf-8'), ensure_ascii=False)
    r.update({'pecas_de_piso': n_pisos, 'area_m2': round(area_m2), 'caixas_so_colisao': len(lista)})
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('PISOS_AURORA ' + json.dumps(r, ensure_ascii=False))
