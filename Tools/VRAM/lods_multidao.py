"""LODs extras (LOD1-3) nas malhas de multidão (NPCs e lobos), com o LOD0 intacto. Rodar com o PIE PARADO:
    python -I Tools/UnrealRemote/ez_remote.py Tools/VRAM/lods_multidao.py criar          # cria SKLOD_Multidao
    python -I Tools/UnrealRemote/ez_remote.py Tools/VRAM/lods_multidao.py aplicar <n>    # n = índice em MALHAS (uma por vez)
    python -I Tools/UnrealRemote/ez_remote.py Tools/VRAM/lods_multidao.py medir
Motivo (memreport de 2026-12-05): 64 NPCs com malhas de 135 mil a 647 mil vértices e 252 lobos, todos com 1 LOD, somam
~28 milhões de vértices skinados por quadro; o GPU Skin Cache guarda 2 cópias por instância (2,3 GB de VRAM).
O que muda: a malha recebe SKLOD_Multidao (LOD1 50 %, LOD2 25 %, LOD3 10 % dos triângulos, gerados da LOD0) e
regenerate_lod(generate_base_lod=False): a LOD0 (geometria original) não é tocada. Backup do .uasset antes, em
Saved/VRAM/backup/<caminho>. Voltar: fechar o editor e copiar o backup por cima (ou remover os LODs 1-3 no editor).
Imprime EZ_LODS {json}.
"""
import json
import os
import shutil
import sys

import unreal

a = sys.argv[1:] or ['medir']
E = '/Game/EclipseZero/'
MALHAS = [
    E + 'NPCs/npc_comerciante/Rig/npc_comerciante_rig/SkeletalMeshes/npc_comerciante_rig',
    E + 'NPCs/npc_guarda/Rig/npc_guarda_rig/SkeletalMeshes/npc_guarda_rig',
    E + 'NPCs/npc_operario/Rig/npc_operario_rig/SkeletalMeshes/npc_operario_rig',
    E + 'NPCs/npc_ferreiro/Rig/npc_ferreiro_rig/SkeletalMeshes/npc_ferreiro_rig',
    E + 'NPCs/npc_hacker/Rig/npc_hacker_rig/SkeletalMeshes/npc_hacker_rig',
    E + 'NPCs/npc_camponesa/Rig/npc_camponesa_rig/SkeletalMeshes/npc_camponesa_rig',
    E + 'NPCs/Bardo/Rig/Bardo_rig/SkeletalMeshes/Bardo_rig',
    E + 'Characters/Enemies/LoboRaiz/lobo_raiz/SkeletalMeshes/corpo',
]
PASTA, NOME = E + 'Data/LOD', 'SKLOD_Multidao'
# (tela, % triângulos) por LOD; tela ~ raio/distância: humano (raio ~1 m) -> LOD1 a ~2 m, LOD2 a ~4 m, LOD3 a ~8 m
NIVEIS = [(1.0, 1.0), (0.5, 0.5), (0.25, 0.25), (0.12, 0.10)]
SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'VRAM/backup/'
CONTENT = unreal.Paths.convert_relative_path_to_full(unreal.SystemLibrary.get_project_content_directory())
ses = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
r = {'erros': []}


def salvar(obj):
    return unreal.EditorLoadingAndSavingUtils.save_packages([obj.get_outermost()], True)


def medir(m):
    return [ses.get_num_verts(m, i) for i in range(ses.get_lod_count(m))]


if 'criar' in a:
    s = unreal.load_asset(PASTA + '/' + NOME)
    if not s:
        f = unreal.DataAssetFactory()
        f.set_editor_property('data_asset_class', unreal.SkeletalMeshLODSettings)
        s = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NOME, PASTA, unreal.SkeletalMeshLODSettings, f)
    grupos = []
    for tela, pct in NIVEIS:
        g = unreal.SkeletalMeshLODGroupSettings()
        ss = g.get_editor_property('screen_size')
        ss.set_editor_property('default', tela)
        g.set_editor_property('screen_size', ss)
        o = g.get_editor_property('reduction_settings')
        o.set_editor_property('num_of_triangles_percentage', pct)
        o.set_editor_property('num_of_vert_percentage', pct)
        g.set_editor_property('reduction_settings', o)
        grupos.append(g)
    s.set_editor_property('lod_groups', grupos)
    r['criado'] = s.get_path_name() if s else None
    r['salvo'] = bool(s) and salvar(s)

if 'aplicar' in a:
    i = int(a[a.index('aplicar') + 1])
    p = MALHAS[i]
    s = unreal.load_asset(PASTA + '/' + NOME)
    m = unreal.load_asset(p)
    if not s or not m:
        r['erros'].append('ausente: ' + (p if not m else NOME))
    else:
        arq = CONTENT + p.replace(E, 'EclipseZero/') + '.uasset'
        dst = SAVED + p.replace(E, '') + '.uasset'
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst):
            shutil.copy2(arq, dst)
        r['backup'] = dst
        r['antes'] = medir(m)
        m.set_editor_property('lod_settings', s)
        r['regen'] = ses.regenerate_lod(m, len(NIVEIS), False, False)
        r['depois'] = medir(m)
        if r['depois'][0] != r['antes'][0]:
            r['erros'].append('LOD0 mudou: %d -> %d (NÃO salvo)' % (r['antes'][0], r['depois'][0]))
        else:
            r['salvo'] = salvar(m)
        r['malha'] = p.split('/')[-1]

if 'medir' in a:
    r['malhas'] = {p.split('/')[-1]: medir(unreal.load_asset(p)) for p in MALHAS}
print('EZ_LODS ' + json.dumps(r, ensure_ascii=False))
